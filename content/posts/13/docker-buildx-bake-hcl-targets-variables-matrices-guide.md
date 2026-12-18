---
title: "Docker Buildx Bake: HCL Targets, Variables, Inheritance & Matrix Builds Guide"
date: "2026-12-18"
lane: "13"
slug: "docker-buildx-bake-hcl-targets-variables-matrices-guide"
author: "AllieCat Productions"
description: "Configure Docker Buildx Bake with HCL targets, groups, variables, matrix builds, and Compose x-bake fields using copy-paste examples from live docs."
tags: ["docker", "buildx", "bake", "hcl", "docker-compose"]
draft: false
categories: ["Linux & Docker"]
review_passes: 3
---

# Docker Buildx Bake: HCL Targets, Variables, Inheritance & Matrix Builds Guide

Bake is an abstraction for the `docker build` command that lets you manage your build configuration (CLI flags, environment variables, etc.) in a consistent way for everyone on your team (introduction.md, accessed 2026-12-18). Bake is a command built into the Buildx CLI, so as long as you have Buildx installed, you also have access to bake, via the `docker buildx bake` command. This guide walks the official documentation page by page: file formats, targets, groups, inheritance, variables, matrix builds, the `--print` dry run, and building straight from a `compose.yaml`.

## Quick Copy-Paste Summary

```hcl
variable "TAG" {
  default = "latest"
}

target "base" {
  context = "."
  dockerfile = "Dockerfile"
  tags = ["myapp:${TAG}"]
}

target "app" {
  inherits = ["base"]
  name = "app-${mode}"
  matrix = {
    mode = ["release", "debug"]
  }
}

group "default" {
  targets = ["app"]
}
```

```console
# Inspect the fully resolved configuration without building
docker buildx bake --print

# Build the default group: expands to app-release and app-debug
docker buildx bake

# Override the variable for one invocation only
docker buildx bake --var TAG=v1.2.3 app-release
```

## Step-by-Step Walkthrough

### Step 1: What Bake reads

You can write Bake files in HCL or JSON. Bake can also read Docker Compose files and translate each service to a build target (introduction.md, accessed 2026-12-18). On format choice, the introduction doc says: HCL is "the most expressive and flexible format, which is why you'll see it used in most of the examples in this documentation, and in projects that use Bake."

Every example in the docs uses `docker-bake.hcl` as the file name, and the `-f` flag pulls in additional files (`docker buildx bake -f vars.hcl -f docker-bake.hcl --print app`). When a `compose.yaml` sits next to a `docker-bake.hcl`, Bake automatically loads and merges both files (compose-file.md, accessed 2026-12-18).

Default file lookup order: Docker's overrides reference (`overrides.md`, accessed 2026-12-18) lists the lookup order as `compose.yaml`, `compose.yml`, `docker-compose.yml`, `docker-compose.yaml`, `docker-bake.json`, `docker-bake.hcl`, `docker-bake.override.json`, `docker-bake.override.hcl`. If more than one Bake file is found, all files are loaded and merged into a single definition according to that lookup order.

### Step 2: Targets mirror your docker build flags

A target in a Bake file represents a build invocation. It holds all the information you would normally pass to a `docker build` command using flags (targets.md, accessed 2026-12-18). The properties that can be set for a target closely resemble the CLI flags for `docker build` (introduction.md, accessed 2026-12-18):

```hcl
target "myapp" {
  context = "."
  dockerfile = "Dockerfile"
  tags = ["myapp:latest"]
  args = {
    foo = "bar"
  }
  no-cache = true
  platforms = ["linux/amd64", "linux/arm64"]
}
```

If you also set a `context`, the `dockerfile` path resolves relative to that context (targets.md, accessed 2026-12-18) -- a target with `context = "app"` and `dockerfile = "src/www/Dockerfile"` resolves to `app/src/www/Dockerfile`.

To build a target, pass its name to the command; you can build multiple targets at once:

```console
docker buildx bake webapp api tests
```

If you don't specify a target when running `docker buildx bake`, Bake will build the target named `default` (targets.md, accessed 2026-12-18).

### Step 3: Groups, inherits, and wildcard patterns

You can group targets together using the `group` block. This is useful when you want to build multiple targets at once (targets.md, accessed 2026-12-18):

```hcl
group "all" {
  targets = ["webapp", "api", "tests"]
}
```

Inheritance lets one target copy another's settings and then override just what differs:

```hcl
target "bin" {
  target = "export"
  platforms = ["local"]
  output = ["type=local,dest=build/bin"]
}

target "bin-cross" {
  inherits = ["bin"]
  platforms = ["linux/amd64", "linux/arm64"]
}
```

The `bin` target builds for the client's platform and writes `build/bin/app`. The `bin-cross` target writes separate `build/bin/linux_amd64/app` and `build/bin/linux_arm64/app` files (targets.md, accessed 2026-12-18).

Bake supports shell-style wildcard patterns when specifying target or grouped targets (targets.md, accessed 2026-12-18): `*` matches any sequence of characters, `?` matches any single character, and `[abc]` matches any character in brackets. Always wrap wildcard patterns in quotes -- without quotes, your shell will expand the wildcard to match files in the current directory, causing errors.

```console
docker buildx bake "foo-*"
docker buildx bake "*"
docker buildx bake "[fb]oo-bar"
docker buildx bake "foo*" "tests"
```

Checks without images: map targets to Dockerfile stages and set `output = ["type=cacheonly"]`. Both checks run concurrently. A failing check causes the command to fail. The `cacheonly` output keeps the build cache without exporting an image (targets.md, accessed 2026-12-18).

### Step 4: Variables, overrides, interpolation, and validation

You can define and use variables in a Bake file to set attribute values, interpolate them into other values, and perform arithmetic operations. Variables can be defined with default values, and can be overridden with the `--var` flag or environment variables (variables.md, accessed 2026-12-18):

```hcl
variable "TAG" {
  default = "docker.io/username/webapp:latest"
}

target "webapp" {
  context = "."
  dockerfile = "Dockerfile"
  tags = [ TAG ]
}
```

Use `--var NAME=value` to override a declared variable for one Bake invocation without changing your shell's environment (variables.md, accessed 2026-12-18):

```console
docker buildx bake --var TAG=docker.io/username/webapp:dev webapp
```

Repeat the flag to set multiple variables. If you repeat a name, the last value wins. Explicit `--var` values take precedence over environment variables with the same name and over defaults in the Bake file. Values are converted to the declared variable type (variables.md, accessed 2026-12-18). The flag also works when environment-based variable lookups are disabled with `BUILDX_BAKE_DISABLE_VARS_ENV_LOOKUP=1`. Use `--var` to set a variable used in expressions throughout the definition; use `--set` to override a specific target attribute.

Bake supports string interpolation of variables into values. You can use the `${}` syntax to interpolate a variable into a value (variables.md, accessed 2026-12-18):

```hcl
variable "TAG" {
  default = "latest"
}

target "webapp" {
  context = "."
  dockerfile = "Dockerfile"
  tags = ["docker.io/username/webapp:${TAG}"]
}
```

Printing the Bake file with the `--print` flag shows the interpolated value in the resolved build configuration.

Validation keeps bad values from reaching the build. To verify that the value of a variable conforms to an expected type, value range, or other condition, you can define custom validation rules using the `validation` block (variables.md, accessed 2026-12-18):

```hcl
variable "PORT" {
  default = 3000

  validation {
    condition = PORT >= 1024
    error_message = "The variable 'PORT' must be 1024 or greater."
  }
}
```

If the `condition` expression evaluates to `false`, the variable value is considered invalid, whereby the build invocation fails and `error_message` is emitted. Values are coerced into the expected type before the validation is set. This ensures that any overrides set with environment variables work as expected (variables.md, accessed 2026-12-18).

To evaluate more than one condition, define multiple `validation` blocks for the variable. All conditions must be `true`. You can reference other Bake variables in your condition expression, enabling validations that enforce dependencies between variables (variables.md, accessed 2026-12-18).

If you want to bypass variable interpolation when parsing the Bake definition, use double dollar signs (`$${VARIABLE}`) -- useful inside `dockerfile-inline` blocks where the Dockerfile itself expects `${...}` syntax.

When multiple files are specified, one file can use variables defined in another file (variables.md, accessed 2026-12-18): a `vars.hcl` defining `BASE_IMAGE` with default `docker.io/library/alpine` feeds a `BASE_LATEST` variable defined as `${BASE_IMAGE}:latest`, and `docker buildx bake -f vars.hcl -f docker-bake.hcl --print app` resolves it to `docker.io/library/alpine:latest`.

### Step 5: Matrix builds

A matrix strategy lets you fork a single target into multiple different variants, based on parameters that you specify (matrices.md, accessed 2026-12-18). The matrix attribute is a map of parameter names to lists of values. Bake builds each possible combination of values as a separate target. Each generated target must have a unique name. To specify how target names should resolve, use the name attribute.

```hcl
target "app" {
  name = "app-${tgt}"
  matrix = {
    tgt = ["foo", "bar"]
  }
  target = tgt
}
```

`docker buildx bake --print app` expands this to targets `app-foo` and `app-bar`, each with its own resolved configuration.

Use a matrix value in build arguments and tags to produce distinct image variants (matrices.md, accessed 2026-12-18):

```hcl
target "app" {
  name = "app-${mode}"
  matrix = {
    mode = ["release", "debug"]
  }
  args = {
    BUILD_MODE = mode
  }
  tags = ["docker.io/username/app:${mode}"]
}
```

You can specify multiple keys in your matrix to fork a target on multiple axes. When using multiple matrix keys, Bake builds every possible variant (matrices.md, accessed 2026-12-18) -- two keys of two values each produce four targets. For file exports, also give each variant a separate output directory to avoid overwriting files from another variant (matrices.md, accessed 2026-12-18).

If you want to differentiate the matrix on more than just a single value, you can use maps as matrix values. Bake creates a target for each map, and you can access the nested values using dot notation (matrices.md, accessed 2026-12-18):

```hcl
target "app" {
  name = "app-${item.tgt}-${replace(item.version, ".", "-")}"
  matrix = {
    item = [
      {
        tgt = "foo"
        version = "1.0"
      },
      {
        tgt = "bar"
        version = "2.0"
      }
    ]
  }
  target = item.tgt
  args = {
    VERSION = item.version
  }
}
```

### Step 6: Building from a compose.yaml

Bake supports the Compose file format to parse a Compose file and translate each service to a target (compose-file.md, accessed 2026-12-18). YAML anchors let services share build settings:

```yaml
# compose.yaml
services:
  webapp-dev:
    build: &build-dev
      dockerfile: Dockerfile.webapp
      tags:
        - docker.io/username/webapp:latest
      cache_from:
        - docker.io/username/webapp:cache
      cache_to:
        - docker.io/username/webapp:cache

  webapp-release:
    build:
      <<: *build-dev
      x-bake:
        platforms:
          - linux/amd64
          - linux/arm64
```

The compose format has some limitations compared to the HCL format (compose-file.md, accessed 2026-12-18):

- Specifying variables or global scope attributes is not supported
- The `inherits` service field is not supported, but you can use YAML anchors to reference other services

You can keep development settings in Compose and layer release build settings in `docker-bake.hcl` (compose-file.md, accessed 2026-12-18):

```hcl
group "default" {
  targets = ["app"]
}

target "_release" {
  platforms = ["linux/amd64", "linux/arm64"]
  attest = ["type=provenance,mode=max", "type=sbom"]
  annotations = ["org.opencontainers.image.authors=username"]
}

target "app" {
  inherits = ["_release"]
  target = "release"
}
```

Bake automatically loads and merges both files. The HCL file replaces the `default` group's target list, so `docker buildx bake` builds only `app`. The `seed` target remains available with `docker buildx bake seed` (compose-file.md, accessed 2026-12-18). Inspect the merged configuration with `docker buildx bake --print` or `docker buildx bake --print app`, and check the `group.default.targets` list to see what runs by default.

You can declare default environment variables in an environment file named `.env`. This file will be loaded from the current working directory, where the command is executed and applied to compose definitions passed with `-f` (compose-file.md, accessed 2026-12-18). System environment variables take precedence over environment variables in `.env` file.

Where some fields are not available in the compose specification, you can use the special extension field `x-bake` in your compose file to evaluate extra fields (compose-file.md, accessed 2026-12-18). The complete list of valid fields for `x-bake` is: `cache-from`, `cache-to`, `contexts`, `no-cache`, `no-cache-filter`, `output`, `platforms`, `pull`, `secret`, `ssh`, `tags`.

## Common Failure Modes & Practical Fixes

1. Wildcards get eaten by the shell. Unquoted `foo-*` expands against files in the current directory instead of target names. Fix: always wrap wildcard patterns in quotes (targets.md).
2. Dockerfile paths surprise you. With `context = "app"`, `dockerfile = "src/www/Dockerfile"` resolves relative to the context, not the repo root. Fix: reason about paths relative to the context, or use an absolute-in-context path (targets.md).
3. Overrides do not land where you expect. Explicit `--var` values take precedence over environment variables, which take precedence over defaults; repeating `--var NAME=v` means the last value wins. Fix: audit which layer you are actually overriding (variables.md).
4. `.env` values silently lose. System environment variables take precedence over `.env` file values. Fix: check the ambient shell environment before blaming the file (compose-file.md).
5. Matrix variants collide. Each generated target must have a unique name. Fix: use the `name` attribute with the matrix values so every fork gets a distinct name (matrices.md).
6. File exports overwrite each other. Variants writing to the same output directory clobber one another. Fix: give each variant a separate output directory, e.g. `type=local,dest=build/bin/${mode}` (matrices.md).
7. Compose services reject variables. Specifying variables or global scope attributes is not supported in the compose format. Fix: move variables into a `docker-bake.hcl` layered next to `compose.yaml` (compose-file.md).
8. Compose has no `inherits`. The `inherits` service field is not supported. Fix: use YAML anchors (`&name` / `<<: *name`) to share build settings between services (compose-file.md).
9. Validation errors are confusing. If a condition evaluates to false the build invocation fails and emits the custom `error_message`. Fix: write `error_message` strings that name the variable and the constraint; remember values are coerced to the declared type before validation runs (variables.md).

## Related Docker Guides

Keep this guide beside the other Docker guides in the AllieCat library: container resource limits, Compose environment-variable interpolation precedence, healthchecks and restart logging, networks and volumes, profiles and secrets, and multi-stage builds with `.dockerignore`. The pattern across all of them is the same: put shared settings in one place (variables, groups, inheritance), inspect the resolved result with `--print` before building, and let matrix expansion carry the variants instead of copy-pasted blocks.

## Sources

- [Docker Bake documentation: Introduction](https://raw.githubusercontent.com/docker/docs/main/content/manuals/build/bake/introduction.md) (accessed 2026-12-18)
- [Docker Bake documentation: Targets](https://raw.githubusercontent.com/docker/docs/main/content/manuals/build/bake/targets.md) (accessed 2026-12-18)
- [Docker Bake documentation: Variables](https://raw.githubusercontent.com/docker/docs/main/content/manuals/build/bake/variables.md) (accessed 2026-12-18)
- [Docker Bake documentation: Matrices](https://raw.githubusercontent.com/docker/docs/main/content/manuals/build/bake/matrices.md) (accessed 2026-12-18)
- [Docker Bake documentation: Building with Bake from a Compose file](https://raw.githubusercontent.com/docker/docs/main/content/manuals/build/bake/compose-file.md) (accessed 2026-12-18)
- [Docker Bake documentation: Overriding configurations](https://raw.githubusercontent.com/docker/docs/main/content/manuals/build/bake/overrides.md) (accessed 2026-12-18)

Quote note: quoted passages come from the live docker/docs pages (accessed 2026-12-18), with typographic quotes and dashes normalized to plain ASCII and select upstream bullet lists summarized inline.

*Published by AllieCat Productions (online digital publishing & tools).*
