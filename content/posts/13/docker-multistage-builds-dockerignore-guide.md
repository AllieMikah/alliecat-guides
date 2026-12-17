---
title: "Docker Multi-Stage Builds, .dockerignore & Layer Cache Guide: Smaller Images & Faster Builds"
date: "2026-12-17"
lane: "13"
slug: "docker-multistage-builds-dockerignore-guide"
author: "AllieCat Productions"
description: "Cut Docker image size and rebuild time with multi-stage builds, .dockerignore rules, layer ordering, and BuildKit cache mounts (copy-paste recipes)."
tags: ["docker", "dockerfile", "multi-stage-builds", "dockerignore", "buildkit", "containers"]
draft: false
categories: ["Linux & Docker"]
review_passes: 3
---

# Docker Multi-Stage Builds, .dockerignore & Layer Cache Guide: Smaller Images & Faster Builds

Single-stage Dockerfiles ship compilers, package caches, `.git` history, and test fixtures into your final image -- bloating pulls and slowing every rebuild when a single source file changes. Every Dockerfile instruction, flag, and `.dockerignore` rule below is checked directly against the official Docker Build documentation (`docs.docker.com`, HTTP 200 on 2026-12-17); practical container hygiene choices are labeled as practical container conventions, not Docker requirements.

## Quick Copy-Paste Summary / Deliverable

### 1. Copy-paste 2-stage Dockerfile (`builder` + slim `runtime`)

```dockerfile
# syntax=docker/dockerfile:1

FROM python:3.12-slim AS builder
WORKDIR /build

# 1. Copy dependency manifest first so code edits reuse the dependency layer
COPY requirements.txt .
RUN python -m venv /opt/venv
RUN --mount=type=cache,target=/root/.cache/pip \
    /opt/venv/bin/pip install -r requirements.txt

# 2. Copy application source last (changes most often)
COPY src/ ./src/

FROM python:3.12-slim AS runtime
WORKDIR /app

# Create a non-root user (practical container convention, not a Docker requirement).
# useradd ships with Debian-slim images; Alpine-based images use adduser instead.
RUN useradd --create-home --shell /usr/sbin/nologin appuser

# Put the builder's virtualenv on PATH so python and pip resolve to it
ENV PATH="/opt/venv/bin:$PATH"

# Copy only installed dependencies and app code from the builder stage
COPY --from=builder --chown=appuser:appuser /opt/venv /opt/venv
COPY --from=builder --chown=appuser:appuser /build/src ./src

USER appuser
EXPOSE 8080
CMD ["python", "-m", "src.myapp"]
```

The `builder` stage creates a self-contained virtualenv at `/opt/venv` and installs dependencies into it; the `runtime` stage copies that venv to the same path and puts it on `PATH`, so console-script shebangs and `python`/`pip` resolution stay valid across stages without a system-wide `--prefix` install.

To build only the `builder` stage for debugging or CI tests without building `runtime`:

```bash
docker build --target builder -t myapp:builder .
```

### 2. Copy-paste `.dockerignore` starter

```gitignore
# Version control and local secrets (practical container convention)
.git
.gitignore
.env
.env.*

# Editor, OS, and test artifacts
.vscode
.idea
.DS_Store
__pycache__
**/*.pyc
.pytest_cache
node_modules
dist
build

# Ignore markdown docs except the top-level README
*.md
!README.md
```

## Exact Configuration / Step-by-Step Walkthrough

### 1. Multi-stage builds (`FROM ... AS`, `COPY --from`, `--target`)

Documented Docker Build behavior (`docs.docker.com/build/building/multi-stage/`):

- **Named stages (`FROM <image> AS <NAME>`):** By default, stages are unnamed and referenced by zero-based integer (`COPY --from=0`). Adding `AS <NAME>` (for example `FROM python:3.12-slim AS builder`) lets `COPY --from=builder` reference the stage by name so reordering earlier stages does not break the copy.
- **Selective artifact copy (`COPY --from=<stage>`):** Each `FROM` instruction starts a fresh build stage with a clean base image. Copying only the compiled binary or installed package tree leaves build toolchains, headers, and intermediate files out of the final image. You can also copy directly from an external image (for example `COPY --from=nginx:latest ...`) or use an earlier stage as the base for another stage (`FROM base AS test`).
- **Stopping at a target stage (`docker build --target <stage>`):** Build up to a named stage (such as `builder` or `test`) without building later stages.
- **BuildKit vs legacy builder:** The legacy Docker Engine builder executes every preceding stage up to `--target` even if the target does not depend on it. BuildKit builds only the stages that the selected target stage depends on.

### 2. `.dockerignore` matching rules and precedence

Documented build-context rules (`docs.docker.com/build/concepts/context/`):

- **Context size matters:** Before build steps run, the CLI sends the build context (filtered by `.dockerignore`) to the builder. Keeping the context small reduces data transfer and lowers the chance of unnecessary cache invalidation.
- **Pattern engine:** Matching follows Go's `filepath.Match` rules after a `filepath.Clean` pass that trims whitespace and resolves `.` and `..`. Lines starting with `#` are comments.
- **Recursive wildcard (`**`):** Docker extends `filepath.Match` with `**` to match any number of directories, including zero (for example `**/*.pyc` excludes `.pyc` files at any depth).
- **Negation (`!`) and last-line precedence:** Prefixing a line with `!` creates an exception to an earlier exclusion. **The last matching line in `.dockerignore` wins** -- so `*.md` followed by `!README*.md` followed by `README-secret.md` includes `README.md` while still excluding `README-secret.md`.
- **Per-Dockerfile ignore files:** When a repo holds multiple Dockerfiles, Docker supports `<name>.Dockerfile.dockerignore` (for example `build.Dockerfile.dockerignore`) scoped to that specific Dockerfile.

### 3. Layer ordering and BuildKit cache mounts

Documented cache optimization rules (`docs.docker.com/build/cache/optimize/` and `docs.docker.com/reference/dockerfile/`):

| Technique | Documented mechanism | Why it speeds up builds |
|---|---|---|
| Order layers least-changing to most-changing | A change to an instruction or its input files invalidates that layer and every step after it | Copy dependency manifests (`requirements.txt`, `package.json`) and install dependencies BEFORE `COPY src/ ./src/` so source edits reuse the dependency layer |
| Keep build context small (`.dockerignore`) | Builder reads only non-ignored files from context | Prevents edits to logs, `.git/`, or local artifacts from transferring data or busting `COPY . .` |
| `RUN --mount=type=cache,target=<dir>` | Mounts a persistent cache directory for compilers/package managers across builds; **not committed to the image layer** | Even when a dependency layer rebuilds, unchanged packages are reused from the cache mount without bloating the image |
| Cache mount options (`id`, `sharing`, `readonly`) | `id` defaults to `target`; `sharing` accepts `shared` (default), `private`, or `locked` | Use `sharing=locked` for package managers like `apt` that cannot safely share a cache directory concurrently across parallel builds |
| `COPY --chown=<user>[:<group>]` | Sets ownership on copied files in the same layer; omitting group uses primary GID (from `/etc/passwd` for usernames, or numeric UID for numeric IDs) | Avoids a follow-up `RUN chown -R` layer that duplicates every copied file in image storage (practical container convention, not a Docker requirement) |

For Debian/Ubuntu `apt` installs, Docker's own Dockerfile reference documents pairing `sharing=locked` on `/var/cache/apt` and `/var/lib/apt` after removing `/etc/apt/apt.conf.d/docker-clean` so `apt` keeps cached packages inside the cache mount instead of deleting them immediately.

Practical container conventions (not Docker requirements): keep runtime stages minimal (slim or distroless/scratch where appropriate), run as a dedicated non-root `USER`, pin base-image major/minor tags rather than floating `:latest`, and never bake `.env` files or credentials into `COPY` layers.

## Common Failure Modes & Practical Fixes

| Failure mode | Practical fix | Source |
|---|---|---|
| Every code edit re-downloads all dependencies | Move `COPY requirements.txt .` (or lockfile) and the install `RUN` step ABOVE `COPY src/ ./src/`; add `RUN --mount=type=cache` for the package manager cache | docs.docker.com/build/cache/optimize/ |
| `.git` history or `.env` secrets leak into the image or bust cache | Add `.git`, `.env`, `.env.*`, `node_modules`, and build outputs to `.dockerignore`; remember that `.dockerignore` is evaluated top-to-bottom with the last matching line winning | docs.docker.com/build/concepts/context/ |
| `COPY --from=builder` fails with unknown stage or missing file | Confirm the upstream `FROM ... AS builder` stage name matches exactly and check the path inside the builder stage (for example `/opt/venv` vs `/build/src`) | docs.docker.com/build/building/multi-stage/ |
| Non-root `USER` gets `Permission denied` on copied app files | Pass `--chown=appuser:appuser` directly on `COPY --from=builder` instead of adding a second `RUN chown -R` layer that doubles file size | docs.docker.com/reference/dockerfile/ |
| Parallel builds corrupt `apt` cache mount | Set `sharing=locked` on `--mount=type=cache,target=/var/cache/apt,sharing=locked` and `/var/lib/apt` | docs.docker.com/reference/dockerfile/ |
| A `!README.md` negation rule still excludes the file | Check later lines in `.dockerignore` (last match wins) and make sure the parent directory itself was not excluded earlier in the file | This guide; docs.docker.com/build/concepts/context/ |

## Sources (accessed 2026-12-17, all HTTP 200)

- https://docs.docker.com/build/building/multi-stage/ -- multi-stage `FROM ... AS`, `COPY --from`, `--target`, BuildKit vs legacy stage execution
- https://docs.docker.com/build/concepts/context/ -- build context, `.dockerignore`, Go `filepath.Match` / `filepath.Clean`, `**`, `!` negation, last-line precedence, per-Dockerfile `.dockerignore`
- https://docs.docker.com/build/cache/optimize/ -- layer ordering, context minimization, cache invalidation, persistent cache mounts
- https://docs.docker.com/reference/dockerfile/ -- `RUN --mount=type=cache` (`id`, `target`, `sharing`, `readonly`), `apt` `sharing=locked` example, `COPY --chown`

*Published by AllieCat Productions (online digital publishing & tools).*
