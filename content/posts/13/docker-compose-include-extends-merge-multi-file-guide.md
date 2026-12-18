---
title: "Docker Compose Multi-File Guide: include, extends & Merge Rules"
date: "2026-12-18"
lane: "13"
slug: "docker-compose-include-extends-merge-multi-file-guide"
author: "AllieCat Productions"
description: "Docker Compose multi-file guide: include syntax, extends rules, and merge behavior with -f order, !override and !reset tags, plus copy-paste configs."
tags: ["docker", "docker-compose", "compose-include", "extends", "merge", "devops"]
draft: false
categories: ["Linux & Docker"]
review_passes: 3
---

# Docker Compose Multi-File Guide: include, extends & Merge Rules

One stack can live across a dozen files, and Docker Compose gives you three
distinct mechanisms to glue them together: `include` pulls other Compose files
into your model, `extends` reuses a single service definition, and the merge
rules decide what happens when two files define the same thing. Everything
below is quoted from the official docker/docs pages (accessed 2026-12-18),
plus a live run on Docker 29.8.2 with Compose v5.6.0.

## Quick Copy-Paste Config Cookbook

```bash
# merge two files by hand: later files override earlier ones
docker compose -f compose.yaml -f compose.admin.yaml config

# the default pair: compose.yaml + optional compose.override.yaml
docker compose up -d

# inspect the final merged model (including resolved extends paths)
docker compose config
```

```yaml
# compose.yaml -- short-syntax include
include:
  - ../commons/compose.yaml
services:
  webapp:
    depends_on:
      - included-service   # defined in ../commons/compose.yaml
```

```yaml
# compose.yaml -- long-syntax include + extends + tags
include:
  - path: ../commons/compose.yaml
    project_directory: ..
    env_file: ../another/.env
services:
  web:
    extends:
      file: common-services.yml
      service: webapp
    ports: !override
      - "8443:443"
```

## The -f Merge Order

By default Compose reads two files: "By default, Compose reads two files, a
`compose.yaml` and an optional `compose.override.yaml` file. By convention,
the `compose.yaml` contains your base configuration." The override file
"can contain configuration overrides for existing services or entirely new
services."

For anything beyond the default pair, use the `-f` flag or the
`COMPOSE_FILE` environment variable. The order rule reads:

> "Compose merges files in the order they're specified on the command line.
> Subsequent files may merge, override, or add to their predecessors."

Any matching fields override the previous file; new values add to the service
configuration.

## Mapping vs Sequence

> "A YAML `mapping` gets merged by adding missing entries and merging the
> conflicting ones."

Two services defining `foo` with `key1`/`key2` in the first file and
`key2: VALUE`/`key3` in the second produce one service with all three keys,
the second file's value winning on the conflict.

> "A YAML `sequence` is merged by appending values from the overriding Compose
> file to the previous one."

So `dns: [1.1.1.1]` plus `dns: [8.8.8.8]` yields both addresses in order.

Two exception classes:

1. Shell-command attributes. "When merging Compose files that use the services
   attributes `command`, `entrypoint` and `healthcheck: test`, the value is
   overridden by the latest Compose file, and not appended."
2. Unique resources. `ports`, `volumes`, `secrets` and `configs` are modeled
   as sequences but carry uniqueness constraints: the unique key is `target`
   for volumes, secrets and configs, and `{ip, target, published, protocol}`
   for ports. "When merging Compose files, Compose appends new entries that do
   not violate a uniqueness constraint and merge entries that share a unique
   key." Two files both mounting `/work` collapse to the second one's entry.

## !reset and !override

> "An override Compose file can also be used to remove elements from your
> application model. For this purpose, the custom YAML tag `!reset` can be set
> to override a value set by the overridden Compose file. A valid value for
> attribute must be provided, but will be ignored and target attribute will be
> set with type's default value or `null`."

For readability, set the value explicitly to `null` or `[]`:

```yaml
services:
  app:
    image: myapp
    ports: !reset []
    environment:
      FOO: !reset null
```

> "While `!reset` can be used to remove a declaration from a Compose file
> using an override file, `!override` allows you to fully replace an
> attribute, bypassing the standard merge rules."

Without `!override`, a base `ports: ["8080:80"]` plus an override
`ports: ["8443:443"]` would expose both; with the tag, only `8443:443`
survives.

## include: Short and Long Syntax

"Each path listed in the `include` section is loaded as an individual Compose
application model, with its own project directory, in order to resolve
relative paths." Once loaded, "all resource definitions are copied into the
current Compose application model." Conflicts: "Compose displays a warning if
resource names conflict and doesn't try to merge them." Because of this,
`include` is evaluated only after the selected files are parsed and merged.
`include` also applies recursively -- an included file with its own `include`
section pulls in those files too.

Short syntax defines plain paths. "The short syntax only defines paths to
other Compose files. The file is loaded with the parent folder as the project
directory, and an optional `.env` file that is loaded to define any variables'
default values by interpolation." Relative paths inside the included file are
resolved relative to that file's own path, not the local project.

Long syntax gives per-entry control:

```yaml
include:
  - path: ../commons/compose.yaml      # required; string or list of strings
    project_directory: ..              # base path for relative paths; defaults to the included file's directory
    env_file: ../another/.env          # string or list; defaults to .env in project_directory
```

`path` may be a list when multiple files need to be merged to define the local
model. "The local project's environment has precedence over the values set by
the Compose file, so that the local project can override values for
customization." Interpolation works too, and mandatory variables can be
enforced: `- ${INCLUDE_PATH:?FOO}/compose.yaml`.

## extends: Reuse One Service Definition

> "`extends` lets you share a common configuration among different files or
> projects. Define a set of options once, then reference it from a service or
> job and override the attributes you need."

The value is a mapping with a required `service` key and an optional `file`
key:

```yaml
services:
  web:
    extends:
      file: common-services.yml
      service: webapp
```

Cross-file extends reuses only properties: "This instructs Compose to reuse
only the properties of the `webapp` service defined in the `common-services.yml`
file. The `webapp` service itself is not part of the final project." To get
both services in the final project, declare `webapp` explicitly alongside
`web`, or use `include`. Same-file extends (`extends: webapp` with no `file`)
works too, and local keys re-defined under the extending service win.

Relative paths are rewritten like this: "relative paths declared by the service
being extended are converted so they still point to the same file when used by
the extending service" -- confirmable with `docker compose config`.

The restrictions are explicit: a pulled-in service can reference other resources via
`volumes`, `networks`, `configs`, `secrets`, `links`, `volumes_from`, or
`depends_on`, or via `service:{name}` references in `ipc`, `pid`, or
`network_mode`. "Compose does not automatically import these referenced
resources into the extended Compose file. It is your responsibility to ensure
all required resources are explicitly declared in the Compose file that relies
on extends."

Two hard limits: `extends` is not supported when deploying with
`docker stack deploy` -- running `docker stack config` on such a file
returns `Configuration contains forbidden properties` -- and a service can
only extend another service, a job only another job.

## Field Note: Live Test

Ran on Docker 29.8.2 / Compose v5.6.0 with a base file, an override file, and
a `commons.yaml` holding a `base` service. All results below come from a single run on Compose
v5.6.0; readers on older Compose v2.x or newer v5.7+ releases may see different behavior. Four
behaviors confirmed exactly as
documented: the long-syntax `include` copied `base` into the model as its own
service (final services: `app`, `base`, `web`); `!reset []` cleared `app`'s
ports and `!reset null` cleared its environment; cross-file `extends` inherited
`SHARED=yes` into `web`; and `!override` replaced the inherited port list
entirely -- base still exposed `9000:90`, while `web` ended up with only
`8443:443`, confirming replacement rather than append. The short-syntax
include and `COMPOSE_FILE` sections above were not part of this live run;
they stay docs-grounded.

## Sources

- [Use include to modularize Compose files](https://raw.githubusercontent.com/docker/docs/main/content/reference/compose-file/include.md) (accessed 2026-12-18)
- [Merge Compose files](https://raw.githubusercontent.com/docker/docs/main/content/reference/compose-file/merge.md) (accessed 2026-12-18)
- [Extend your Compose file](https://raw.githubusercontent.com/docker/docs/main/content/manuals/compose/how-tos/multiple-compose-files/extends.md) (accessed 2026-12-18)
- [Merge Compose files (how-to manual)](https://raw.githubusercontent.com/docker/docs/main/content/manuals/compose/how-tos/multiple-compose-files/merge.md) (accessed 2026-12-18)

*Published by AllieCat Productions (online digital publishing & tools).*
