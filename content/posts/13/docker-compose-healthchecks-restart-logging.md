---
title: "Docker Compose Reliability Basics: Copy-Paste Healthchecks, Startup Ordering, Restart Policies & Log Caps"
date: "2026-12-16"
lane: "13"
slug: "docker-compose-healthchecks-restart-logging"
author: "AllieCat Productions"
description: "Docker Compose reliability basics: copy-paste healthchecks, startup ordering with service_healthy, restart policies, and capped json-file logs."
tags: ["docker", "compose", "devops", "reliability"]
draft: false
categories: ["Linux & Docker"]
review_passes: 3
---

# Docker Compose Reliability Basics: Copy-Paste Healthchecks, Startup Ordering, Restart Policies & Log Caps

Most Compose "it worked on my machine" failures come down to four things: the app starts before its database is ready, nothing restarts after a crash, healthchecks are missing or tuned badly, and json-file logs grow forever. Docker's own docs give you purpose-built fields for each of these. This guide wires all four into one copy-paste `compose.yaml`, then breaks down every field, the restart policy differences, and the failure modes that bite people who skip steps.

## Quick Copy-Paste Summary / Deliverable

Paste this as `compose.yaml`, adjust images and ports for your app, and run `docker compose up -d`. It uses a generic web app, PostgreSQL 16, and Redis 7 -- no host-specific names anywhere.

```yaml
services:
  app:
    image: example.com/webapp:1.0
    restart: unless-stopped
    depends_on:
      db:
        condition: service_healthy
      redis:
        condition: service_healthy
    healthcheck:
      test: ["CMD", "curl", "--fail", "http://localhost:8080/healthz"]
      interval: 30s
      timeout: 5s
      retries: 3
      start_period: 10s
    logging:
      driver: json-file
      options:
        max-size: "10m"
        max-file: "3"

  db:
    image: postgres:16-alpine
    restart: unless-stopped
    environment:
      POSTGRES_PASSWORD: changeme
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 5s
      retries: 5
      start_period: 10s
    logging:
      driver: json-file
      options:
        max-size: "10m"
        max-file: "3"

  redis:
    image: redis:7-alpine
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 3s
      retries: 3
      start_period: 5s
    logging:
      driver: json-file
      options:
        max-size: "10m"
        max-file: "3"
```

What each block buys you:

- `healthcheck` -- Docker runs the command periodically; the container gains a health status (`starting`, then `healthy`, or `unhealthy` after consecutive failures). The probe runs inside the container, so the app image must ship `curl` (or use `wget`/a built-in probe) for the HTTP check below.
- `depends_on` with `condition: service_healthy` -- `app` waits until `db` (and `redis`) actually report healthy, not just until the containers start.
- `restart: unless-stopped` -- the container comes back after crashes and daemon restarts, unless you explicitly stopped it.
- `logging` with `max-size` / `max-file` -- json-file logs rotate automatically instead of filling the disk.

## Exact Configuration / Step-by-Step Walkthrough

### 1. Healthcheck fields

The Compose `healthcheck` attribute works the same way, with the same default values, as the Dockerfile `HEALTHCHECK` instruction, and a Compose file can override what the image set. Defaults below are corroborated against the Dockerfile `HEALTHCHECK` reference (inherited by Compose) and the Compose workload-spec: `interval` `30s`, `timeout` `30s`, `retries` `3`, `start_period` `0s`, `start_interval` `5s`. Full field set:

| Field | Meaning | Default |
|---|---|---|
| `test` | Command that checks health; `CMD` runs it as an array, `CMD-SHELL` runs it through a shell | none (required for a useful check) |
| `interval` | Seconds between checks; the first run happens `interval` seconds after start | `30s` |
| `timeout` | If a single check takes longer, it counts as failed | `30s` |
| `retries` | Consecutive failures before the container is marked `unhealthy` | `3` |
| `start_period` | Grace window while the app boots; checks run at `start-interval` frequency instead | `0s` |
| `start_interval` | Check frequency during the start period only | `5s` |
| `disable` | Set `disable: true` to disable any default healthcheck baked into the image | `false` (implied when omitted; spec states `disable: true` disables an image healthcheck) |

Good generic checks: `pg_isready -U postgres` for PostgreSQL, `redis-cli ping` for Redis, `curl --fail http://localhost:8080/healthz` for an HTTP service (the probe runs inside the container, so point it at the container-local loopback endpoint, substitute your app's actual container listen port for `8080`, and make sure the image ships `curl` -- or use `wget`/a built-in probe instead).

### 2. depends_on long syntax

The short form (`depends_on: [db]`) only orders startup. The long form adds fields that can't be expressed in the short form:

| Field | Meaning |
|---|---|
| `condition` | `service_started` (short-form equivalent), `service_healthy` (dependency must be healthy before the dependent service starts), or `service_completed_successfully` (dependency must run to successful completion) |
| `restart` | When `true`, Compose restarts this service after it updates the dependency service (explicit Compose operation restarts only, not runtime restarts after a crash) |
| `required` | When `false`, Compose only warns if the dependency isn't started or available; default is `true` |

Compose creates services in dependency order, so `db` and `redis` come up before `app`.

### 3. Restart policies (exact comparison)

`restart` defines the policy the platform applies on container termination:

| Policy | Behavior |
|---|---|
| `no` | The default policy. Does not restart the container under any circumstances. |
| `always` | Always restarts the container until its removal. |
| `on-failure[:max-retries]` | Restarts the container if the exit code indicates an error. Optionally limit the number of restart retries the Docker daemon attempts. |
| `unless-stopped` | Restarts the container irrespective of the exit code, but stops restarting when the service is stopped or removed. |

YAML accepts `restart: "no"` and `restart: no` spellings -- prefer quoting it as `restart: "no"`, because YAML 1.1 parsers coerce bare `no` into boolean `false` -- plus `restart: on-failure:3` for a capped retry count. Match the policy to the workload: long-running dev and prod services usually want `unless-stopped`, which survives crashes and daemon restarts but respects an explicit `docker compose stop`; one-shot/batch/migration containers want `"no"` or `on-failure[:max-retries]` so a finished job doesn't restart forever.

### 4. json-file log caps

Set the log driver and rotation options per service:

```yaml
logging:
  driver: json-file
  options:
    max-size: "10m"
    max-file: "3"
```

The json-file driver writes JSON log files, and `max-size` / `max-file` enable automatic log rotation: each file is capped at `max-size` (with a unit suffix like `m`), and up to `max-file` same-sized files are kept before the oldest is replaced. The same options can also be set as daemon defaults so every container inherits them.

## Common Failure Modes & Practical Fixes

| Failure mode | What happens | Fix | Source |
|---|---|---|---|
| App starts before the database is ready | Connection refused errors on boot even though Compose started `db` first | Use long-form `depends_on` with `condition: service_healthy` instead of the short form | This guide |
| Healthcheck marks a slow-booting service unhealthy | `retries` exhausted during startup, container flips to `unhealthy` | Raise `start_period` (grace window) or `retries` for slow starters | This guide |
| Logs fill the disk | json-file grows unbounded without rotation caps | Set `max-size` and `max-file` per service, or as daemon defaults | This guide |
| Restart loop burns CPU after max retries | `on-failure:3` gives up and the container stays exited | Read the exit code and fix the underlying error instead of raising retries blindly | This guide |
| Service comes back after you meant it to stay down | `always` restarts even after an explicit stop | Use `unless-stopped` so explicit stops are respected | This guide |
| Healthcheck passes but the app is broken | Check command only checks that the process answers, not that the app works | Point `test` at a real endpoint (e.g. `http://localhost:8080/healthz`) that exercises the app | This guide |
| `depends_on` short form surprises you | Dependent service starts when the dependency container starts, not when it is ready | Switch to the long form with `condition` | This guide |

## Sources

- Define services in Docker Compose: https://docs.docker.com/reference/compose-file/services/ (accessed 2026-12-16)
- Workload specification (healthcheck, depends_on long syntax, restart): https://docs.docker.com/reference/compose-file/workload-spec/ (accessed 2026-12-16)
- Dockerfile reference (`HEALTHCHECK` options and defaults): https://docs.docker.com/reference/dockerfile/ (accessed 2026-12-16)
- json-file logging driver: https://docs.docker.com/engine/logging/drivers/json-file/ (accessed 2026-12-16)

*Published by AllieCat Productions (online digital publishing & tools).*
