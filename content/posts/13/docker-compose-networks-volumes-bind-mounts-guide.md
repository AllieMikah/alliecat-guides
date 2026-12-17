---
title: "Docker Compose Networking, Named Volumes & Bind Mounts Guide: Clean Service DNS & Safe Persistence"
date: "2026-12-17"
lane: "13"
slug: "docker-compose-networks-volumes-bind-mounts-guide"
author: "AllieCat Productions"
description: "Docker Compose networking, named volumes, and bind mounts explained: service DNS, port publishing, down vs down -v, and read-only :ro mounts."
tags: ["docker", "docker-compose", "networking", "volumes", "bind-mounts"]
draft: false
categories: ["Linux & Docker"]
review_passes: 3
---

# Docker Compose Networking, Named Volumes & Bind Mounts Guide: Clean Service DNS & Safe Persistence

## Quick Copy-Paste Summary / Deliverable

A production-style `compose.yaml` with an `app` service, a `db` service on an isolated backend network, a named data volume for the database, and a read-only bind-mounted config file:

```yaml
services:
  app:
    image: myapp:latest
    ports:
      - "8080:80"
    volumes:
      - ./config:/etc/myapp:ro
    depends_on:
      - db
    networks:
      - backend

  db:
    image: postgres:16
    environment:
      POSTGRES_PASSWORD: "${POSTGRES_PASSWORD}"
    volumes:
      - db-data:/var/lib/postgresql/data
    networks:
      - backend

volumes:
  db-data:

networks:
  backend:
```

The `app` container reaches the database at hostname `db` (the Compose service name), never at `localhost`. Port `8080` on the host is published by `ports:`; container-to-container traffic on the `backend` network uses the internal container port (`5432` for Postgres), not the published one.

Before running `docker compose up`, set `POSTGRES_PASSWORD` in your shell environment or in a sibling `.env` file (for example, `POSTGRES_PASSWORD=replace-with-strong-password`). This step is mandatory: if `POSTGRES_PASSWORD` is unset, Compose substitutes an empty string and the official Postgres image refuses to start.

## Exact Configuration / Step-by-Step Walkthrough

### 1. Default network and service-name DNS (documented behavior)

Docker Compose creates a default network and attaches all services to it, and that network uses the bridge driver. Each service registers its name with an internal DNS server, so containers can reach each other using the service name directly -- no IP addresses or manual configuration needed. In the example above both `app` and `db` join `backend`, so the app connects with a standard connection string like `host=db`. This is documented Docker Compose behavior, not a convention.

### 2. `ports:` host publishing vs internal container ports (documented behavior)

`ports: - "8080:80"` publishes container port 80 to host port 8080 for outside clients; the networking how-to page shows the same host:container shape (for example `8001:5432` for a Postgres service). Other containers talk to `db:5432` directly over the network using the internal container port; the published host port is not used between containers.

### 3. Custom networks and `internal: true` (documented behavior)

You can define multiple networks. A common split is a `frontend` network for the proxy and a `backend` network for app plus database, so the database is unreachable from anything not on `backend`. Setting `internal: true` on a network creates it without a connection to the host's network interfaces -- it has no default gateway for external connectivity. Both are documented compose-file options.

Example proxy variant, same project:

```yaml
services:
  proxy:
    image: nginx:latest
    ports:
      - "80:80"
    volumes:
      - ./config/nginx.conf:/etc/nginx/nginx.conf:ro
    networks:
      - frontend

  app:
    image: myapp:latest
    networks:
      - frontend
      - backend

  db:
    image: postgres:16
    environment:
      POSTGRES_PASSWORD: "${POSTGRES_PASSWORD}"
    volumes:
      - db-data:/var/lib/postgresql/data
    networks:
      - backend

volumes:
  db-data:

networks:
  frontend:
  backend:
    internal: true
```

Note on `internal: true`: because `backend` has no external gateway, `db` cannot reach external networks, and `app` reaches external networks only through `frontend` -- removing `frontend` air-gaps `app` as well.

### 4. Named volumes vs host bind mounts (documented behavior)

Named volumes (`db-data:`) are persistent data stores created and managed by Docker; when you create a volume, it is stored within Docker's storage directory on the host. Bind mounts (`./config:/etc/myapp:ro`) mount a file or directory on the host machine directly into the container. Running `docker compose up` for the first time creates the volume, and if the container has files or directories in the directory to be mounted, Docker copies the directory's contents into the volume. A bind mount shows the host directory as it exists on the host, even if it covers files the image had at that path. The `ro` option causes the mount to be mounted into the container as read-only. Documented on the storage volumes and bind mounts pages.

### 5. `docker compose down` vs `docker compose down -v` (documented behavior)

`docker compose down` stops containers and removes containers, networks, volumes, and images created by `up`; by default the only things removed are the containers for services defined in the Compose file, the networks defined in the `networks` section, and the default network if one is used -- named volumes declared in the `volumes` section are preserved. `docker compose down -v` (`--volumes`) also removes named volumes declared in the `volumes` section and anonymous volumes attached to containers, so your database data goes with them. If you want a clean restart without wiping data, use plain `down`.

### 6. Practical conventions (practical Docker Compose convention, not a Docker requirement)

- Keep host config under a `./config` directory and mount it read-only; this keeps the host tree tidy and prevents write surprises.
- Put secrets in an env file rather than inline `environment:` values.
- Split frontend/backend networks as shown above so the database is never accidentally exposed.
- These are conventions from this guide's author, not Docker rules -- Docker itself only requires the mechanics above.

## Named Volume vs Bind Mount Comparison Table

| Aspect | Named Volume | Bind Mount |
| --- | --- | --- |
| Managed by | Docker | The host filesystem |
| Location | Docker's storage area on the host | Any host path you choose |
| First-use behavior | Initialized from image content at that path | Shows host directory exactly as-is |
| Portability | Easy to move between hosts with Docker tooling | Tied to host directory layout |
| Typical use | Database data, app state | Config files, live-editing source directories |

## Common Failure Modes & Practical Fixes

| Failure Mode | Practical Fix | Source |
| --- | --- | --- |
| Containers calling `localhost` instead of the service name and getting connection refused | Use the Compose service name (`db`, not `localhost`) between containers; `localhost` inside a container means that container itself | Docker Compose networking docs |
| Running `docker compose down -v` and wiping the database volume | Use plain `docker compose down` to preserve named volumes; reserve `-v` for when you truly want a reset | Compose down CLI reference |
| Host bind-mount UID/GID permission errors inside the container | Match the container user's UID/GID on the host directory, or adjust ownership before `up` | This guide |
| Bind-mounting over the app directory masks container-built files | Mount onto a subdirectory (e.g. `./config`) instead of the app root, so image content is not shadowed | This guide |

## Sources

- Docker Compose networking how-to: https://docs.docker.com/compose/how-tos/networking/ (accessed 2026-12-17)
- Docker storage volumes: https://docs.docker.com/engine/storage/volumes/ (accessed 2026-12-17)
- Docker bind mounts: https://docs.docker.com/engine/storage/bind-mounts/ (accessed 2026-12-17)
- Compose file volumes reference: https://docs.docker.com/reference/compose-file/volumes/ (accessed 2026-12-17)
- Compose down CLI reference: https://docs.docker.com/reference/cli/docker/compose/down/ (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
