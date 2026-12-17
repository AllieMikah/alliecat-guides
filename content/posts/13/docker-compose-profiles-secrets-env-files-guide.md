---
title: "Docker Compose Profiles & Secrets Guide: Optional Dev/Debug Services & Safe File-Based Credentials"
date: "2026-12-17"
lane: "13"
slug: "docker-compose-profiles-secrets-env-files-guide"
author: "AllieCat Productions"
description: "Learn how Docker Compose profiles activate optional dev services on demand, and how file-based secrets mount safely into containers at /run/secrets."
tags: ["docker", "docker-compose", "profiles", "secrets", "devops"]
draft: false
categories: ["Linux & Docker"]
review_passes: 3
---

# Docker Compose Profiles & Secrets Guide: Optional Dev/Debug Services & Safe File-Based Credentials

One compose.yaml, optional debug services that only start when you ask for them, and credentials that arrive as files instead of environment variables.

## Quick Copy-Paste Summary

```yaml
services:
  backend:
    image: backend:latest
    depends_on:
      - db
    environment:
      DB_HOST: db
      DB_USER: wordpress
    secrets:
      - db_password

  phpmyadmin:
    image: phpmyadmin:latest
    depends_on:
      - db
    profiles:
      - debug

  db:
    image: mysql:latest
    environment:
      MYSQL_ROOT_PASSWORD_FILE: /run/secrets/db_root_password
      MYSQL_DATABASE: wordpress
      MYSQL_USER: wordpress
      MYSQL_PASSWORD_FILE: /run/secrets/db_password
    secrets:
      - db_root_password
      - db_password

secrets:
  db_root_password:
    file: ./secrets/db_root_password.txt
  db_password:
    file: ./secrets/db_password.txt
```

`backend` and `db` always start. `phpmyadmin` only starts when the `debug` profile is active. Note the split: `db` receives both secret files, while `backend` receives only `db_password` -- Compose grants access to secrets on a per-service basis, so the root credential stays out of the app container.

Practical convention (before your first `docker compose up`, create the two local secret files so Compose finds them on disk -- replace the placeholders and keep `./secrets/` in `.gitignore`):

```bash
mkdir -p ./secrets
printf '%s' 'replace-with-strong-root-password' > ./secrets/db_root_password.txt
printf '%s' 'replace-with-strong-app-password' > ./secrets/db_password.txt
```

Both commands below start the services with the debug profile enabled:

```bash
docker compose --profile debug up
```

```bash
COMPOSE_PROFILES=debug docker compose up
```

Inside the container, each secret is a file: `/run/secrets/db_root_password`, `/run/secrets/db_password`.

## Step-by-Step Walkthrough

### Step 1: Assign profiles to the optional services

The `profiles` attribute takes an array of profile names. Per the documentation: services can be assigned to one or more profiles; unassigned services start/stop by default, while assigned ones only start/stop when their profile is active.

```yaml
services:
  frontend:
    image: frontend:latest
    profiles:
      - frontend
  phpmyadmin:
    image: phpmyadmin:latest
    depends_on:
      - db
    profiles:
      - debug
  backend:
    image: backend:latest
  db:
    image: mysql:latest
```

The documentation's own example: the services frontend and phpmyadmin are assigned to the profiles frontend and debug respectively and as such are only started when their respective profiles are enabled. This setup means specific services, like those for debugging or development, can be included in a single compose.yml file and activated only as needed.

### Step 2: Activate profiles on demand

To start a specific profile, supply the `--profile` command-line option or use the `COMPOSE_PROFILES` environment variable:

```bash
docker compose --profile debug up
```

```bash
COMPOSE_PROFILES=debug docker compose up
```

Both commands start the services with the debug profile enabled. Use the flag for one-off commands, the environment variable when your CI job or shell already exports it.

### Step 3: Make depends_on behave with profiles

`docker compose run` targets one service, and only the targeted service (and any of its declared dependencies via depends_on) is started. Other services that share the same profile will not be started unless they are also explicitly targeted, or the profile is explicitly enabled using `--profile` or `COMPOSE_PROFILES`.

In the documentation's migration example, `db-migrations` is assigned to the `tools` profile but still starts when explicitly targeted, and the db service is also started automatically because it is listed in depends_on. If the targeted service has dependencies that are also gated behind a profile, you must ensure those dependencies are either:

- in the same profile,
- started separately, or
- not assigned to any profile so they are always enabled.

### Step 4: Declare file-based secrets

Getting a secret into a container is a two-step process. First, define the secret using the top-level `secrets` element in your Compose file. Next, update your service definitions to reference the secrets they require with the `secrets` attribute.

```yaml
services:
  myapp:
    image: myapp:latest
    secrets:
      - my_secret

secrets:
  my_secret:
    file: ./my_secret.txt
```

Secrets are mounted as a file in `/run/secrets/<secret_name>` inside the container. In the container, `/run/secrets/my_secret` is set to the contents of the file `./my_secret.txt`.

Platform note from the documentation: secrets are supported on Linux containers only. Compose delivers each secret by bind-mounting a single file into the container, and Windows containers support bind-mounting directories only.

Compose grants access to secrets on a per-service basis. Unlike the other methods, this permits granular access control within a service container via standard filesystem permissions.

Convention: add `./secrets/` (and any local `.env` files holding non-secret config) to `.gitignore` so secret files are never committed.

### Step 5: Feed services from the mounted files

The documentation's multi-service example wires MySQL and WordPress to their secret files like this:

```yaml
services:
  db:
    image: mysql:latest
    environment:
      MYSQL_ROOT_PASSWORD_FILE: /run/secrets/db_root_password
      MYSQL_DATABASE: wordpress
      MYSQL_USER: wordpress
      MYSQL_PASSWORD_FILE: /run/secrets/db_password
    secrets:
      - db_root_password
      - db_password
```

The `db` service above pairs with the top-level `secrets:` block from Step 4 / the Quick Copy-Paste Summary, which defines `db_root_password` and `db_password` as files under `./secrets/`.

The documentation notes that the `_FILE` environment variables shown above are a convention used by some images, including Docker Official Images like mysql and postgres. The mysql image's entrypoint fills `MYSQL_ROOT_PASSWORD` from `MYSQL_ROOT_PASSWORD_FILE` (and the other `MYSQL_*` variables from their `_FILE` variants) at container start. Apps that read a single value directly can instead read the file at `/run/secrets/<secret_name>` at startup rather than pulling it from the process environment.

Why files beat environment variables for credentials, per the documentation: environment variables are often available to all processes, and it can be difficult to track access. They can also be printed in logs when debugging errors without your knowledge. Using secrets mitigates these risks.

Practical convention (not documented on the Docker secrets page): environment values also show up in `docker inspect` output for the container, so a secret kept as a file stays out of inspect dumps that get shared with teammates or pasted into issue trackers.

## Comparison Tables

### Profile activation methods

| Method | Syntax | What starts |
|---|---|---|
| CLI flag | docker compose --profile debug up | Services in the debug profile, plus unassigned services |
| Environment variable | COMPOSE_PROFILES=debug docker compose up | Same result, no flag needed in the command |
| No profiles assigned | (default behavior) | Service starts/stops by default, always available |

### File secrets vs environment variables

| Aspect | File-based secret | Environment variable |
|---|---|---|
| Where the value lands | File at /run/secrets/<secret_name> | Process environment |
| Who can see it | Only services granted the secret | Often available to all processes |
| Access control | Per-service, standard filesystem permissions | Difficult to track access |
| Debug exposure | Not printed in logs unless you read it | Can be printed in logs when debugging errors |
| Platform | Linux containers only, per documentation note | Works everywhere |

## Common Failure Modes & Practical Fixes

| Failure | Symptom | Fix |
|---|---|---|
| Profile never activated | phpmyadmin never appears after docker compose up | Pass --profile debug or export COMPOSE_PROFILES=debug |
| Dependency gated behind a profile | docker compose run target fails to bring up its dependency | Put the dependency in the same profile, start it separately, or leave it unassigned |
| Secret declared but not referenced | /run/secrets/my_secret missing inside the container | Declare the top-level secrets element AND reference it in the service secrets attribute |
| Credential printed in logs | Debug output dumps the password | Use a *_FILE style variable pointing at /run/secrets and read the file |
| Windows container | Secrets bind-mount note applies | Documentation note: secrets are supported on Linux containers only |
| Unquoted special character in YAML | YAML parse error, value treated as an alias | Practical convention: quote values that start with special characters, for example "***" |
| Secret file missing on host | `docker compose up` fails trying to mount `./secrets/*.txt` | Practical convention: create the secret files under `./secrets/` before running `docker compose up` |

## Sources

Accessed 2026-12-17:

- https://docs.docker.com/compose/how-tos/profiles/
- https://docs.docker.com/compose/how-tos/use-secrets/

*Published by AllieCat Productions (online digital publishing & tools).*
