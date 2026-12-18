---
title: "Docker Compose Environment Variables, Interpolation Syntax and Precedence Guide"
date: "2026-12-17"
lane: "13"
slug: "docker-compose-env-variables-interpolation-precedence-guide"
author: "AllieCat Productions"
description: "Set, interpolate, and rank Docker Compose environment variables with official syntax, documented precedence order, copy-paste blocks, and fixes."
tags: ["docker", "docker-compose", "environment-variables", "interpolation", "devops", "containers"]
draft: false
categories: ["Linux & Docker"]
review_passes: 3
---

# Docker Compose Environment Variables, Interpolation Syntax and Precedence Guide

*Generic container and Linux configuration only - every example below is self-contained and uses RFC 2606 example domains where a domain is needed.*

Docker Compose gives you two distinct mechanisms that beginners constantly conflate: variables that **interpolate into the Compose file itself** (`${VAR}` substitution, driven by your shell, `--env-file`, and the project `.env` file) and variables that **land inside the running container** (the `environment:` attribute and the `env_file:` attribute). This guide covers both, the full interpolation syntax, and the documented precedence order that decides who wins when the same variable is declared more than once.

## Quick Copy-Paste Summary / Deliverable

Project layout:

```text
my-project/
|-- compose.yaml
|-- .env
`-- webapp.env
```

`.env` (project directory root - drives interpolation):

```text
COMPOSE_DEBUG=${DEV_MODE:-false}
TAG=v1.5
```

`webapp.env` (referenced by `env_file:` - lands in the container):

```text
DB_HOST=example.com
DB_PORT=5432
DB_USER=appuser
```

`compose.yaml`:

```yaml
services:
  webapp:
    image: "webapp:${TAG:-latest}"
    env_file: "webapp.env"
    environment:
      DEBUG: "true"
      LOG_LEVEL: "${LOG_LEVEL:-info}"
      SHELL_PATTERN: "$$HOME_DIR_PATTERN"
```

Check exactly what Compose resolved before you run anything:

```bash
docker compose config --environment
docker compose config
```

Override interpolation sources from the command line (shell wins over `--env-file`, which wins over the project `.env`):

```bash
DEV_MODE=true docker compose config
docker compose --env-file ./config/.env.dev config
docker compose run -e DEBUG=1 webapp sh
```

## Step-by-Step Walkthrough

### Step 1 - Set container environment variables with `environment:`

From the official guide: "A container's environment is not set until there's an explicit entry in the service configuration to make this happen." The `environment` attribute supports both mapping and list syntax, and the two forms are equivalent:

```yaml
services:
  webapp:
    environment:
      DEBUG: "true"
```

is equivalent to:

```yaml
services:
  webapp:
    environment:
      - DEBUG=true
```

You can also omit the value and pass a variable straight through from the shell, "in the same way as `docker run -e VARIABLE ...`":

```yaml
web:
  environment:
    - DEBUG
```

"The value of the `DEBUG` variable in the container is taken from the value for the same variable in the shell in which Compose is run. Note that in this case no warning is issued if the `DEBUG` variable in the shell environment is not set." If you want a warning when the variable is missing anywhere, use interpolation instead: `- DEBUG=${DEBUG}` makes Compose warn if the variable is not set in the shell environment or in an `.env` file in the project directory.

### Step 2 - Set container environment variables with `env_file:`

```yaml
services:
  webapp:
    env_file: "webapp.env"
```

Documented behavior worth knowing:

- "The paths to your `.env` file, specified in the `env_file` attribute, are relative to the location of your `compose.yaml` file."
- "If multiple files are specified, they are evaluated in order and can override values set in previous files."
- "As of Docker Compose version 2.24.0, you can set your `.env` file, defined by the `env_file` attribute, to be optional by using the `required` field. When `required` is set to `false` and the `.env` file is missing, Compose silently ignores the entry."
- "As of Docker Compose version 2.30.0, you can use an alternative file format for the `env_file` with the `format` attribute."
- "Interpolation in `.env` files is a Docker Compose CLI feature. It is not supported when running `docker run --env-file ...`."
- "Values in your `.env` file can be overridden from the command line by using `docker compose run -e`."

### Step 3 - Set variables temporarily with `docker compose run --env`

```bash
docker compose run -e DEBUG=1 webapp sh
```

"You can also pass a variable from the shell or your environment files by not giving it a value" - for example, `docker compose run -e DEBUG webapp sh` (adapted to the `webapp` service above) - then "The value of the `DEBUG` variable in the container is taken from the value for the same variable in the shell in which Compose is run or from the environment files."

### Step 4 - Learn the interpolation syntax

"Interpolation is applied for unquoted and double-quoted values. Both braced (`${VAR}`) and unbraced (`$VAR`) expressions are supported." The seven braced formats, documented verbatim:

| Form | Documented meaning |
|---|---|
| `${VAR}` | value of `VAR` |
| `${VAR:-default}` | value of `VAR` if set and non-empty, otherwise `default` |
| `${VAR-default}` | value of `VAR` if set, otherwise `default` |
| `${VAR:?error}` | value of `VAR` if set and non-empty, otherwise exit with error |
| `${VAR?error}` | value of `VAR` if set, otherwise exit with error |
| `${VAR:+replacement}` | `replacement` if `VAR` is set and non-empty, otherwise empty |
| `${VAR+replacement}` | `replacement` if `VAR` is set, otherwise empty |

The difference between `:-` and `-` matters: `${VAR:-default}` fires the default when the variable is unset **or empty**, while `${VAR-default}` fires it only when the variable is unset.

Interpolation can also be nested: `${VARIABLE:-${FOO}}`, `${VARIABLE?$FOO}`, `${VARIABLE:-${FOO:-default}}`. Extended shell-style features such as `${VARIABLE/foo/bar}` are not supported by Compose.

For a literal dollar sign, the Compose specification says: "You can use a `$$` (double-dollar sign) when your configuration needs a literal dollar sign. This also prevents Compose from interpolating a value, so a `$$` allows you to refer to environment variables that you don't want processed by Compose."

```yaml
web:
  build: .
  command: "$$VAR_NOT_INTERPOLATED_BY_COMPOSE"
```

And the failure behavior when nothing supplies a value: "If Compose can't resolve a substituted variable and no default value is defined, it displays a warning and substitutes the variable with an empty string."

### Step 5 - Know the interpolation source precedence

"Note that when the same variable is declared by multiple sources, precedence applies:

1. Variables from your shell environment
2. Variables from a file set by `--env-file`
3. If `--env-file` is not set, variables from an `.env` file in the project directory"

The project directory is `--project-directory` if set, otherwise the directory of the first Compose file specified with `-f`/`--file`, otherwise your shell's current directory (`PWD`). To inspect the resolved values, run `docker compose config --environment` - "You can check variables and values used by Compose to interpolate the Compose model by running `docker compose config --environment`."

Passing `--env-file` overrides the default file path: with `.env` containing `TAG=v1.5` and `./config/.env.dev` containing `TAG=v1.6`, plain `docker compose config` resolves `webapp:v1.5`, while `docker compose --env-file ./config/.env.dev config` resolves `webapp:v1.6`. An invalid path fails loudly (the official docs show `ERROR: Couldn't find env file: ...`; newer Compose releases may print lowercase `couldn't find env file: ...` without the `ERROR:` prefix). Multiple `--env-file` options are allowed and "Later files can override variables from earlier files."

### Step 6 - Master the `.env` file syntax rules

- Lines beginning with `#` are comments and ignored; blank lines are ignored.
- Unquoted and double-quoted values have interpolation applied; single-quoted values are used literally (`VAR='$OTHER'` stays `$OTHER`, `VAR='${OTHER}'` stays `${OTHER}`).
- The delimiter between key and value can be `=` or `:`; spaces before and after the value are ignored.
- Inline comments for unquoted values must be preceded with a space: `VAR=VAL # comment` yields `VAL`, but `VAR=VAL# not a comment` yields `VAL# not a comment`.
- Quotes can be escaped with `\`, and shell escape sequences `\n`, `\r`, `\t`, `\\` are supported in double-quoted values.
- Single-quoted values can span multiple lines.

### Step 7 - Resolve conflicts with the documented precedence table

The official precedence page builds a 15-row table. One baseline case first: when a variable appears in both an `env_file` file and the `environment` attribute, "The environment variable defined with the `environment` attribute takes precedence."

The full table uses `VALUE` as the example variable. Columns are the contexts where the value can be set; **Result** is the final value inside the container. `-` means not set.

| # | `docker compose run` | `environment` attribute | `env_file` attribute | Image `ENV` | Host OS environment | `.env` file | Result |
|:--:|:--:|:--:|:--:|:--:|:--:|:--:|:--:|
| 1 | - | - | - | - | `VALUE=1.4` | `VALUE=1.3` | - |
| 2 | - | - | `VALUE=1.6` | `VALUE=1.5` | `VALUE=1.4` | - | **`VALUE=1.6`** |
| 3 | - | `VALUE=1.7` | - | `VALUE=1.5` | `VALUE=1.4` | - | **`VALUE=1.7`** |
| 4 | - | - | - | `VALUE=1.5` | `VALUE=1.4` | `VALUE=1.3` | **`VALUE=1.5`** |
| 5 | `--env VALUE=1.8` | - | - | `VALUE=1.5` | `VALUE=1.4` | `VALUE=1.3` | **`VALUE=1.8`** |
| 6 | `--env VALUE` | - | - | `VALUE=1.5` | `VALUE=1.4` | `VALUE=1.3` | **`VALUE=1.4`** |
| 7 | `--env VALUE` | - | - | `VALUE=1.5` | - | `VALUE=1.3` | **`VALUE=1.3`** |
| 8 | - | - | `VALUE` | `VALUE=1.5` | `VALUE=1.4` | `VALUE=1.3` | **`VALUE=1.4`** |
| 9 | - | - | `VALUE` | `VALUE=1.5` | - | `VALUE=1.3` | **`VALUE=1.3`** |
| 10 | - | `VALUE` | - | `VALUE=1.5` | `VALUE=1.4` | `VALUE=1.3` | **`VALUE=1.4`** |
| 11 | - | `VALUE` | - | `VALUE=1.5` | - | `VALUE=1.3` | **`VALUE=1.3`** |
| 12 | `--env VALUE` | `VALUE=1.7` | - | `VALUE=1.5` | `VALUE=1.4` | `VALUE=1.3` | **`VALUE=1.4`** |
| 13 | `--env VALUE=1.8` | `VALUE=1.7` | - | `VALUE=1.5` | `VALUE=1.4` | `VALUE=1.3` | **`VALUE=1.8`** |
| 14 | `--env VALUE=1.8` | - | `VALUE=1.6` | `VALUE=1.5` | `VALUE=1.4` | `VALUE=1.3` | **`VALUE=1.8`** |
| 15 | `--env VALUE=1.8` | `VALUE=1.7` | `VALUE=1.6` | `VALUE=1.5` | `VALUE=1.4` | `VALUE=1.3` | **`VALUE=1.8`** |

The documented readings of the interesting rows:

- Result 1: "The local environment takes precedence, but the Compose file is not set to replicate this inside the container, so no such variable is set." Host OS values do not automatically enter the container - you must replicate them via `environment:` or `env_file:`.
- Result 2: `env_file` defines an explicit value, so the container gets `VALUE=1.6`.
- Result 3: `environment` defines an explicit value, so the container gets `VALUE=1.7`.
- Result 4: the image `ENV` directive declares the variable, and since the Compose file does not override it, the image value `VALUE=1.5` stands.
- Result 5: `docker compose run --env` with an explicit value "overrides the value set by the image."
- Result 6: `--env VALUE` without a value replicates from the environment, and "Host OS value takes precedence and is replicated into the container's environment."
- Result 7: with no host OS value, the `.env` file value is selected instead.
- Result 10: `environment: - VALUE` (no explicit value) replicates from the host OS, which takes precedence.
- Result 12: bare `--env VALUE` plus `environment: VALUE=1.7` resolves to the host OS value `VALUE=1.4` - the replicate-from-shell form wins over the explicit attribute value: "The `--env` flag has higher precedence than the `environment` and `env_file` attributes and is to set to replicate `VALUE` from the local environment. Host OS value takes precedence and is replicated into the container's environment."

Practical convention (not a documented rule - a summary of how the table plays out in real projects): an explicit `--env NAME=value` beats everything it competes with, so it is the cleanest one-off override; bare replicate forms (`-e NAME`, `- NAME`, `- NAME` in `env_file`) inherit the shell/host value first and fall back to `.env`.

## Common Failure Modes & Practical Fixes

| Failure mode | What happens | Fix |
|---|---|---|
| Missing `$$` around passwords or regexes containing `$` | Compose tries to interpolate `$...` and substitutes an empty string or warns | Write `$$` before the literal dollar sign, e.g. `command: "$$VAR_NOT_INTERPOLATED_BY_COMPOSE"` |
| Confusing `.env` with `env_file:` | `.env` feeds interpolation of the Compose file; `env_file:` feeds the container environment - they are different mechanisms | Use `.env` for `${VAR}` values and `env_file:` for variables that must exist inside the container |
| Shell environment silently overrides `.env` | Precedence puts shell env first, so `TAG=v9 docker compose config` ignores the `.env` value | Check the effective values with `docker compose config --environment` before deploying |
| No fail-fast guard on required variables | Unset variables substitute with an empty string plus a warning, and the stack starts misconfigured | Use `${VAR:?err}` to exit with an error when the variable is unset or empty |
| `env_file` path confusion | Paths resolve relative to the `compose.yaml` location, not your current working directory | Anchor paths to the Compose file, or pass an absolute path |
| Inline comment glues to the value | `VAR=VAL# not a comment` yields `VAL# not a comment` | Put a space before inline comments on unquoted values |
| Single quotes block interpolation | `VAR='${OTHER}'` stays literal `${OTHER}` | Use double quotes for values that need interpolation |
| Expecting interpolation under `docker run --env-file` | "Interpolation in `.env` files is a Docker Compose CLI feature. It is not supported when running `docker run --env-file ...`." | Resolve values before passing the file to plain `docker run`, or use Compose commands |
| Multiple env files ordered backwards | With multiple `env_file` entries or multiple `--env-file` flags, later files override earlier ones | Order the list so the most specific file comes last |

## Sources

- Set environment variables (official Docker docs): https://raw.githubusercontent.com/docker/docs/main/content/manuals/compose/how-tos/environment-variables/set-environment-variables.md (accessed 2026-12-17)
- Variable interpolation (official Docker docs): https://raw.githubusercontent.com/docker/docs/main/content/manuals/compose/how-tos/environment-variables/variable-interpolation.md (accessed 2026-12-17)
- Environment variable precedence (official Docker docs): https://raw.githubusercontent.com/docker/docs/main/content/manuals/compose/how-tos/environment-variables/envvars-precedence.md (accessed 2026-12-17)
- Interpolation reference (Compose Specification): https://raw.githubusercontent.com/docker/docs/main/content/reference/compose-file/interpolation.md (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
