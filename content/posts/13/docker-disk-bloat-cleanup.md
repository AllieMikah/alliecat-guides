---
title: "Docker Disk Space Cleanup & Volume Hygiene: Exact df, prune, and Builder Commands (Without Deleting Live Data)"
date: "2026-12-16"
lane: "13"
slug: "docker-disk-bloat-cleanup"
author: "AllieCat Productions"
description: "Docker disk cleanup without losing live data: exact df, prune, builder, and volume commands plus json-file log rotation recipes, step by step."
tags: ["docker", "disk-space", "cli"]
draft: false
categories: ["Linux & Docker"]
review_passes: 3
---

# Docker Disk Space Cleanup & Volume Hygiene: Exact df, prune, and Builder Commands (Without Deleting Live Data)

Docker dev hosts fill up quietly. Every rebuild leaves build cache behind, every `docker run` that exits leaves a stopped container, and every chatty service writes JSON log files that never rotate unless you tell them to. The good news: Docker's CLI ships purpose-built commands for each of these, and they are safe to run in a known order -- audit first, then reclaim, then cap. This guide gives you the exact commands, what each one actually removes by default, and the failure modes that bite people who skip the audit step.

## Quick Copy-Paste Summary / Deliverable

Run these top to bottom. The audit step is read-only; everything after it removes things, so the order matters.

| Order | Command | What it removes (per Docker docs) | Danger level |
|---|---|---|---|
| 1. Audit | `docker system df -v` | Nothing -- read-only report of disk usage | Safe |
| 2. Build cache | `docker builder prune` | Unused build cache (add `-a` for ALL unused cache, not just dangling) | Low |
| 3. General sweep | `docker system prune` | Stopped containers, networks not used by at least one container, dangling images, unused build cache | Medium |
| 4. Add volumes | `docker system prune --volumes` | Also prunes anonymous volumes -- their data is gone after prune | High |
| 5. Aggressive | `docker system prune -a --volumes` | All unused images (not just dangling) + anonymous volumes | High |
| 6. Time-scoped | `docker system prune --filter "until=24h"` | Only containers, images, and networks created more than 24h ago | Medium |
| 7. Cap logs | daemon.json recipe below | Prevents future log bloat; removes nothing today | Safe |

Log-cap recipe for daemon.json (see Step 5 for the full version):

```json
{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}
```

## Exact Configuration / Step-by-Step Walkthrough

### Step 1: Audit with `docker system df`

`docker system df` displays information regarding the amount of disk space used by the Docker daemon. The default output is a summary table with `TYPE`, `TOTAL`, `ACTIVE`, `SIZE`, and `RECLAIMABLE` columns, with rows for images, containers, and local volumes -- for example:

```
TYPE           TOTAL    ACTIVE    SIZE       RECLAIMABLE
Images         5        2         16.43 MB   11.63 MB (70%)
Containers     2        0         212 B      212 B (100%)
Local Volumes  2        1         36 B       0 B (0%)
```

Add `-v` / `--verbose` for per-object detail: image-by-image usage (including untagged images), container-by-container usage with STATUS and NAMES (so you can see which stopped container holds what), and volume-by-volume usage with LINKS and SIZE (a volume with `LINKS 0` is referenced by no container). Read this table before pruning anything: the RECLAIMABLE column tells you where the space actually is.

### Step 2: Reclaim build cache with `docker builder prune`

`docker builder prune` removes build cache. Use it when you only want to reclaim build cache without removing containers, networks, or images.

- Default: prunes dangling build cache.
- `-a` / `--all`: removes ALL unused build cache, not just dangling ones.
- `--keep-storage <amount>`: keep that amount of disk space for cache instead of pruning everything.
- `--filter until=24h`: prune cache older than the given window. The documented example on this page is exactly `--filter until=24h`.
- `-f` / `--force`: skip the confirmation prompt.

Related: `docker buildx prune` -- the docs describe it as clearing "the build cache of the selected builder" -- is the buildx-side sibling if you manage builders with `docker buildx` directly; it adds `--max-used-space`, `--min-free-space`, and `--reserved-space` options for cache budgeting. Rule of thumb: use `docker builder prune` for the default Engine builder, and `docker buildx prune` when managing custom buildx builder instances.

Build cache accumulates with every image rebuild, so on an active dev machine this is usually the first and biggest reclaim.

### Step 3: The general sweep with `docker system prune`

Per the docs, `docker system prune` removes all unused containers, networks, unused build cache, and optionally volumes. The docs phrase the image scope as "both dangling and unused"; in practice that means dangling images by default (or ALL unused images with `-a`), and anonymous volumes are only touched when you pass `--volumes`. Build cache is always eligible for pruning with this command, including BuildKit cache mounts created with `RUN --mount=type=cache`.

What the default run removes (from the docs' own confirmation warning):

- all stopped containers
- all networks not used by at least one container
- all dangling images
- unused build cache

Flags:

- `--volumes`: prunes anonymous volumes. This is the dangerous one -- anonymous volume data is not recoverable after prune. Use it only after `docker system df -v` shows you which volumes have `LINKS 0`.
- `-a` / `--all`: removes ALL unused images, not just dangling ones. This reclaims far more space but also drops tagged images you may still want; Docker will ask them to be pulled again on next use.
- `-f` / `--force`: no confirmation prompt.

Filters (`--filter`, API 1.28+):

- `until=<timestamp>`: only remove containers, images, and networks created before the given timestamp. The `until` filter accepts Unix timestamps, date-formatted timestamps, or Go duration strings supported by `ParseDuration` (e.g. `10m`, `1h30m`) computed relative to the daemon machine's time.
- `label=<key>`, `label=<key>=<value>`, `label!=<key>`, `label!=<key>=<value>`: remove (or exclude, with `label!=`) containers, images, networks, and volumes with or without the specified labels.
- Multiple filters with the same key combine using OR logic: an item is pruned if it matches any value for that key. The docs' example: `--filter "label=foo" --filter "until=24h"` prunes items that have the foo label and were created more than 24 hours ago.

### Step 4: `docker volume prune` for volume hygiene

`docker volume prune` removes all unused local volumes. "Unused" means not referenced by any container -- that is the entire definition, so a volume belonging to a stopped container is still "used" and survives. By default it only removes anonymous volumes.

- `-a` / `--all` (API 1.42+): removes ALL unused volumes, not just anonymous ones -- named volumes included. This is where named-volume data loss happens, so check `docker system df -v` first (volumes with `LINKS 0`).
- `--filter label=<label>`: filter by label.
- `-f` / `--force`: skip confirmation.

The docs' confirmation warning reads: "This will remove anonymous local volumes not used by at least one container."

### Step 5: Cap container logs with the json-file logging driver

Container logs are a classic silent disk eater. The json-file logging driver stores each container's logs in file-based storage. Its defaults, per the docs' options table:

- `max-size`: maximum size of the log before it is rolled. A positive integer plus a unit modifier (`k`, `m`, or `g`; case-insensitive). Defaults to `-1` (unlimited).
- `max-file`: maximum number of log files that can be present. If rolling the logs creates excess files, the oldest file is removed. Only effective when `max-size` is also set. A positive integer. Defaults to `1`.

So by default, json-file logs are unlimited -- set both options to get automatic rotation. To use json-file as the default logging driver with rotation, set the `log-driver` and `log-opts` keys in the `daemon.json` file:

```json
{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}
```

Important details from the docs:

- `log-opts` values must be provided as strings -- boolean and numeric values (like `max-file`) must be enclosed in quotes.
- Restart Docker for the changes to take effect for newly created containers. Existing containers do NOT use the new logging configuration automatically -- recreate them.
- Docker Desktop users edit the daemon configuration through the Docker Desktop Dashboard: Settings, then Docker Engine.
- Per-container instead of daemon-wide: `docker run --log-driver json-file --log-opt max-size=10m <image> ...`.
- Warning from the docs: the json-file driver's files are designed to be exclusively accessed by the Docker daemon; interacting with them via external tools may interfere with Docker's logging system and should be avoided.

## Common Failure Modes & Practical Fixes

| Symptom | Likely cause | Fix | Source |
|---|---|---|---|
| Disk fills up after repeated image rebuilds | Build cache accumulates with each rebuild | Run `docker builder prune`; add `-a` for all unused cache; use `--keep-storage` if you want to retain a cache budget | docs.docker.com/reference/cli/docker/builder/prune/ |
| `docker system prune` reclaims almost nothing | Most images and containers are still referenced by live containers | Audit with `docker system df -v` first; consider `-a` to drop all unused images, not just dangling ones | docs.docker.com/reference/cli/docker/system/prune/ |
| Named volume data vanished after cleanup | `docker volume prune -a` removes named volumes, not just anonymous ones | Check `docker system df -v` (LINKS column) before pruning; remember "unused" only means "not referenced by any container" | docs.docker.com/reference/cli/docker/volume/prune/ |
| Container logs eat the whole disk | json-file `max-size` defaults to -1 (unlimited) and `max-file` only takes effect when max-size is set | Set `max-size` and `max-file` in daemon.json, restart Docker, recreate existing containers | docs.docker.com/config/containers/logging/json-file/ |
| Log rotation not applied to running containers | Existing containers do not inherit new logging config automatically | Recreate the containers after the daemon.json change | docs.docker.com/config/containers/logging/json-file/ |
| daemon.json values rejected | `log-opts` values must be strings | Quote numbers: `"max-file": "3"`, not `"max-file": 3` | docs.docker.com/config/containers/logging/json-file/ |
| Filter prunes unexpected items | Multiple filters with the same key combine with OR logic | Re-read the filter semantics; use different keys deliberately (e.g. `label=foo` plus `until=24h`) | docs.docker.com/reference/cli/docker/system/prune/ |

## Sources

All accessed 2026-12-16:

1. Docker CLI reference -- `docker system df`: https://docs.docker.com/reference/cli/docker/system/df/
2. Docker CLI reference -- `docker system prune`: https://docs.docker.com/reference/cli/docker/system/prune/
3. Docker CLI reference -- `docker builder prune`: https://docs.docker.com/reference/cli/docker/builder/prune/
4. Docker CLI reference -- `docker volume prune`: https://docs.docker.com/reference/cli/docker/volume/prune/
5. Docker Engine -- json-file logging driver: https://docs.docker.com/config/containers/logging/json-file/
6. Docker CLI reference -- `docker buildx prune`: https://docs.docker.com/reference/cli/docker/buildx/prune/

*Published by AllieCat Productions (online digital publishing & tools).*
