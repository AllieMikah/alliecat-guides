---
title: "Docker BuildKit Cache Mounts, Bind Mounts & Secret Mounts Guide: Faster, Cleaner Container Builds"
date: "2026-12-17"
lane: "13"
slug: "docker-buildx-cache-mounts-multiplatform-builds-guide"
author: "AllieCat Productions"
description: "Speed up Docker BuildKit builds with cache mounts, bind mounts, and secret mounts, plus layer ordering, failure modes, and a copy-paste Dockerfile."
tags: ["docker", "buildkit", "cache-mounts", "bind-mounts", "secret-mounts", "dockerfile", "docker-buildx"]
draft: false
categories: ["Linux & Docker"]
review_passes: 3
---

# Docker BuildKit Cache Mounts, Bind Mounts & Secret Mounts Guide: Faster, Cleaner Container Builds

BuildKit's `RUN --mount` flags let you cache package downloads, read files straight from the build context, and inject secrets -- without baking any of it into image layers. This guide gives you a working Dockerfile, the full mount-type comparison, and the failure modes that quietly wreck build caches.

## Quick Copy-Paste Summary / Deliverable

```dockerfile
# syntax=docker/dockerfile:1
FROM python:3.12-slim

# Bind-mount the requirements file so pip reads it straight from the build
# context -- it never becomes a copied layer of its own. Cache the pip
# download directory so package files survive rebuilds.
RUN --mount=type=bind,source=requirements.txt,target=/requirements.txt \
    --mount=type=cache,target=/root/.cache/pip \
    pip install --requirement /requirements.txt

COPY . .
CMD ["python", "app.py"]
```

Build it with:

```bash
docker build -t myapp:latest .
```

## Exact Configuration / Step-by-Step Walkthrough

**Step 1 -- Pin the syntax directive.** Start the Dockerfile with `# syntax=docker/dockerfile:1` so the builder resolves the current Dockerfile features, including every `RUN --mount` type.

**Step 2 -- Order layers: manifests first, source second.** The docs say: "Order your layers: Putting the commands in your Dockerfile into a logical order can help you avoid unnecessary cache invalidation." The standard application is to copy dependency manifests first, install dependencies, then copy the rest of the source:

```dockerfile
COPY package.json package-lock.json ./
RUN --mount=type=cache,target=/root/.npm \
    npm ci
COPY . .
```

**Step 3 -- Cache the package manager's download directory.** Documented behavior: the `type=cache` mount "allows the build container to cache directories for compilers and package managers", and "Contents of the cache directories persists between builder invocations without invalidating the instruction cache."

```dockerfile
RUN rm -f /etc/apt/apt.conf.d/docker-clean; echo 'Binary::apt::APT::Keep-Downloaded-Packages "true";' > /etc/apt/apt.conf.d/keep-cache
RUN --mount=type=cache,target=/var/cache/apt,sharing=locked \
    --mount=type=cache,target=/var/lib/apt,sharing=locked \
    apt-get update && apt-get install -y --no-install-recommends curl
```

The docs' own apt example removes the `docker-clean` hook and writes `Keep-Downloaded-Packages "true"` in a separate instruction before the `apt-get` run, then mounts both `/var/cache/apt` and `/var/lib/apt` with `sharing=locked`.

**Step 4 -- Bind-mount files you do not want inside a layer.** Documented behavior: `type=bind` "allows binding files or directories to the build container. A bind mount is read-only by default." The `from` option defaults to the build context; `rw` will "Allow writes on the mount. Written data will be discarded after the RUN instruction completes and will not be committed to the image layer."

**Step 5 -- Inject secrets with type=secret.** Documented behavior: "This mount type allows the build container to access secret values, such as tokens or private keys, without baking them into the image. By default, the secret is mounted as a file." The `env` option mounts the secret as an environment variable instead (Dockerfile v1.10.0+), `required` makes the instruction error out when the secret is unavailable, and the default file mode is `0400`:

```bash
mkdir -p .secrets && printf '%s' "$MY_NPM_TOKEN" > .secrets/npm_token
docker build --secret id=npm_token,src=.secrets/npm_token -t myapp:latest .
```

```dockerfile
# The .npmrc references the token through the NPM_TOKEN environment variable,
# so the secret itself only exists in memory for the duration of this RUN.
RUN --mount=type=secret,id=npm_token,target=/run/secrets/npm_token \
    echo "//registry.npmjs.org/:_authToken=\${NPM_TOKEN}" > /root/.npmrc && \
    NPM_TOKEN="$(cat /run/secrets/npm_token)" npm ci
```

Why not `npm config set`? It writes the token into `/root/.npmrc` on disk inside the build container, and that file is committed into the image layer -- the exact leak `--mount=type=secret` exists to prevent. The pattern above keeps the secret out of every layer: the `.npmrc` holds only the `${NPM_TOKEN}` placeholder (per npm's `npmrc` docs, environment variables are replaced using `${VARIABLE_NAME}`), and the real token lives in the environment of that single `RUN` instruction.

One hygiene note: with `src=.secrets/npm_token` the secret file sits inside the build context, so a `COPY . .` instruction would copy `.secrets/` into the image. Keep `.secrets/` outside the build context, or list it in `.dockerignore`, so `COPY . .` never copies it into a layer.

On Windows containers, the docs note: "the secret is delivered as a single-file, read-only bind mount (there is no tmpfs). An explicit target is required because there is no default /run/secrets/ location."

**Step 6 -- Share cache across builds and CI.** Documented behavior: "An external cache lets you store build cache at a remote location. The external cache image can be shared between multiple builds, and across different environments." You wire it up with buildx flags: "--cache-to exports the build cache to the specified location. --cache-from specifies remote caches for the build to use." The docs' example is a GitHub Actions job that pushes cache layers to an OCI registry image.

One gotcha worth knowing: cache mounts are stored in the builder's local storage -- "They are not included in exported build cache (--cache-to), and are not restored by --cache-from." On CI runners that provision a fresh machine per job, "cache mounts start empty on every build." Pair them with an external registry cache when you need reuse across machines.

## BuildKit RUN --mount Type Comparison

| Mount type | Documented purpose | Key options | Persistence and storage |
| --- | --- | --- | --- |
| `type=cache` | "allows the build container to cache directories for compilers and package managers" | `id` (defaults to the value of `target`), `target`, `ro`/`readonly`, `sharing` (`shared`, `private`, `locked`; default `shared`), `from`, `source`, `mode` (default `0755`), `uid`, `gid` | "Contents of the cache directories persists between builder invocations without invalidating the instruction cache"; stored in the builder's local storage; excluded from `--cache-to` export and `--cache-from` restore |
| `type=bind` | "allows binding files or directories to the build container" | `target`, `source` (defaults to the root of `from`), `from` (build stage, context, or image name; defaults to the build context), `rw`/`readwrite` | Read-only by default; with `rw`, "Written data will be discarded after the RUN instruction completes and will not be committed to the image layer" |
| `type=secret` | "allows the build container to access secret values, such as tokens or private keys, without baking them into the image" | `id` (defaults to the basename of the target path), `target` (defaults to `/run/secrets/` + `id` when unset), `env`, `required`, `mode` (default `0400`), `uid`, `gid` | Mounted as a file by default; `env` mounts it as an environment variable (Dockerfile v1.10.0+) |
| `type=tmpfs` | "allows mounting tmpfs in the build container" | `target`, `size` (upper limit on the filesystem size) | In-memory filesystem inside the build container |

Sharing semantics, verbatim from the docs: "A shared cache mount can be used concurrently by multiple writers. private creates a new mount if there are multiple writers. locked pauses the second writer until the first one releases the mount."

Also documented: "Cache mounts should only be used for better performance. Your build should work with any contents of the cache directory as another build may overwrite the files or GC may clean it if more storage space is needed."

## Common Failure Modes & Practical Fixes

| Failure mode | What happens | Fix | Basis |
| --- | --- | --- | --- |
| Secret passed via ARG or ENV | ARG and ENV values are baked into image layers and stay readable in later layers and history | Mount with `RUN --mount=type=secret,id=...,target=...` and read the file inside the same RUN instruction | Practical convention applied to the documented secret-mount behavior |
| Cached apt downloads get evicted | Debian and Ubuntu base images ship `/etc/apt/apt.conf.d/docker-clean`, which runs `apt-get clean` at the end of the RUN and wipes `.deb` files from the cache mount | Remove the hook before apt-get (`RUN rm -f /etc/apt/apt.conf.d/docker-clean`) so `/var/cache/apt` keeps its downloads | Practical convention |
| `COPY . .` before installing dependencies | Every source change invalidates the dependency layer and forces a full reinstall | Copy dependency manifests first, install dependencies, then copy the rest of the source | Practical application of documented layer-ordering guidance |
| Concurrent builds collide on one cache mount | The default `sharing=shared` lets multiple writers use the same cache concurrently, with no isolation between them | Use `sharing=private` to give each writer its own mount, or `sharing=locked` to serialize writers | Documented sharing semantics |
| Cache mounts empty on every CI run | Cache mounts live in the builder's local storage, so fresh CI machines start with empty cache mounts every build | Pair cache mounts with an external registry cache via `--cache-to` and `--cache-from` | Documented builder-storage note |

## Sources

- Docker Docs -- Dockerfile reference (RUN --mount types): https://docs.docker.com/reference/dockerfile/ (accessed 2026-12-17)
- Docker Docs -- Optimize cache usage in builds: https://docs.docker.com/build/cache/optimize/ (accessed 2026-12-17)
- npm Docs -- npmrc configuration (environment variable replacement): https://raw.githubusercontent.com/npm/cli/latest/docs/lib/content/configuring-npm/npmrc.md (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
