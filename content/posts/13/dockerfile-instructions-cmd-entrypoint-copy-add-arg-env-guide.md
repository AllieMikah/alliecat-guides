---
title: "Dockerfile Core Instructions: CMD vs ENTRYPOINT, COPY vs ADD, ARG vs ENV, and Layer Caching"
date: "2026-12-17"
lane: "13"
slug: "dockerfile-instructions-cmd-entrypoint-copy-add-arg-env-guide"
author: "AllieCat Productions"
description: "Master the Dockerfile instructions that trip up real builds: CMD vs ENTRYPOINT, COPY vs ADD, ARG vs ENV, WORKDIR, USER, and layer caching done right."
tags: ["docker", "dockerfile", "containers", "devops", "build-cache"]
draft: false
categories: ["Linux & Docker"]
review_passes: 3
---

# Dockerfile Core Instructions: CMD vs ENTRYPOINT, COPY vs ADD, ARG vs ENV, and Layer Caching

Most Dockerfile tutorials stop at `FROM`, `RUN`, and `COPY`. The instructions that actually bite in production are the ones around them: how `CMD` and `ENTRYPOINT` interact, when `ADD` does something `COPY` cannot, why an `ARG` vanishes the moment the build ends, and how layer ordering decides whether your next build takes ten seconds or ten minutes. This guide works through each of them against the official Docker and BuildKit documentation, then confirms the runtime behavior with a real build on Docker 29.8.2.

## CMD vs ENTRYPOINT: exec form vs shell form

The `CMD` instruction sets the command that runs when a container starts from the image. The BuildKit Dockerfile reference spells out the three shapes it can take:

> You can specify `CMD` instructions using shell or exec forms:
> - `CMD ["executable","param1","param2"]` (exec form)
> - `CMD ["param1","param2"]` (exec form, as default parameters to `ENTRYPOINT`)
> - `CMD command param1 param2` (shell form)
> -- Dockerfile reference, CMD

Two rules come straight from the same section. There can only be one `CMD` instruction in a Dockerfile; if you list more than one, only the last one takes effect. And the purpose of `CMD` is to provide defaults for an executing container -- it executes nothing at build time.

The docker docs best-practices page pushes hard on the exec form:

> The `CMD` instruction should be used to run the software contained in your image, along with any arguments. `CMD` should almost always be used in the form of `CMD ["executable", "param1", "param2"]`.
> -- Docker build best practices, CMD

The difference between the forms matters at runtime. The exec form is parsed as a JSON array and runs the executable directly, with no shell in between. The shell form wraps your command in `/bin/sh -c`. The ENTRYPOINT section of the reference makes the consequence concrete:

> It also starts your `ENTRYPOINT` as a subcommand of `/bin/sh -c`, which does not pass signals. This means that the executable will not be the container's `PID 1`, and will not receive Unix signals. In this case, your executable doesn't receive a `SIGTERM` from `docker stop <container>`.
> -- Dockerfile reference, ENTRYPOINT

That is the whole signal-handling story, and it is the reference's documented behavior rather than something the local Docker 29.8.2 test re-verified: with the exec form, your process is PID 1 and gets `SIGTERM`/`SIGINT` natively; with the shell form, `sh` sits in the middle and your actual process does not receive them from `docker stop`. The local build in the `CMD` and `ENTRYPOINT` pairing section confirmed the `PID=1` and `CMD`-override half; signal delivery itself is the documented contract.

### CMD supplies default arguments to an exec-form ENTRYPOINT

The pairing works like this: `ENTRYPOINT` names the executable, `CMD` supplies its default arguments, and anything you pass to `docker run` overrides the `CMD` defaults while keeping the `ENTRYPOINT`. From the reference:

> Command line arguments to `docker run <image>` will be appended after all elements in an exec form `ENTRYPOINT`, and will override all elements specified using `CMD`.
> -- Dockerfile reference, ENTRYPOINT

A real build confirms it. With this Dockerfile:

```dockerfile
FROM alpine
COPY entry.sh /entry.sh
RUN chmod +x /entry.sh
ENTRYPOINT ["/entry.sh"]
CMD ["cmd-default"]
```

and this `entry.sh`:

```bash
#!/bin/sh
echo PID=$$ ARGS=$@
```

the two runs behave exactly as documented:

```text
$ docker run --rm myimage
PID=1 ARGS=cmd-default
$ docker run --rm myimage extra-arg
PID=1 ARGS=extra-arg
```

The entrypoint runs as PID 1, `CMD` supplied `cmd-default` when no arguments were given, and the explicit `extra-arg` replaced the `CMD` default. `docker inspect` on that image shows `EP=[/entry.sh] CMD=[cmd-default]`.

The shell form shows up the same way in inspection. An image built with `CMD echo shell-form-wraps-in-sh` reports:

```text
CMD=[/bin/sh -c echo shell-form-wraps-in-sh]
```

The reference adds the pairing advice: when combining an exec-form `ENTRYPOINT` with `CMD`, use the exec form of `CMD` as well, because shell-form `CMD` gets wrapped in `/bin/sh -c`, so the `ENTRYPOINT` receives a shell invocation as its argument rather than the bare command and parameters.

## COPY vs ADD

`COPY` copies new files or directories from the build context into the image. `ADD` does the same but adds two behaviors. From the best-practices page:

> `ADD` supports features for fetching files from remote HTTPS and Git URLs, and extracting tar files automatically when adding files from the build context.
> -- Docker build best practices, ADD or COPY

The tar extraction is the one that surprises people. The reference documents it plainly:

> When using a local tar archive as the source for `ADD`, and the archive is in a recognized compression format (`gzip`, `bzip2`, `xz` or `zstd`, or uncompressed), the archive is decompressed and extracted into the specified destination.
> -- Dockerfile reference, ADD

A note on detection: whether a file counts as a recognized compression format is decided solely by the file's contents, not its name. An empty file ending in `.tar.gz` is not recognized as compressed.

A build confirms the extraction. Given `payload.tar.gz` in the build context:

```dockerfile
FROM alpine
WORKDIR /app
ADD payload.tar.gz /app/payload/
```

the image ends up with `/app/payload/hello.txt` extracted, ready for the next `RUN` to consume.

The docs' default recommendation is `COPY`:

> You'll mostly want to use `COPY` for copying files from one stage to another in a multi-stage build.
> -- Docker build best practices, ADD or COPY

`ADD` earns its place when you need to download a remote artifact as part of the build -- the best-practices page notes it is better than manually using `wget` and `tar` because it ensures a more precise build cache, and that it has built-in checksum validation of remote resources.

Both instructions take ownership and permission flags. `COPY --chown` sets ownership of the copied files:

> Sets ownership of copied files. Without this flag, files are created with UID and GID of 0.
> -- Dockerfile reference, COPY --chown

`COPY --chmod` supports octal notation (`755`, `644`) and symbolic notation (`+x`, `g=u`). In the test build, `COPY --chown=1000:1000 hello.txt /app/hello.txt` produced:

```text
-rwxr-xr-x    1 1000     1000            25 Dec 18 02:47 /app/hello.txt
```

UID and GID 1000, exactly as asked.

## ARG vs ENV: build-time vs runtime

`ARG` defines a variable that users pass at build time with `docker build --build-arg <varname>=<value>`. `ENV` sets an environment variable. The distinction that matters:

> Unlike `ENV`, an `ARG` variable is not embedded in the image and is not available in the final container.
> -- Dockerfile reference, ARG

And the persistence side:

> The environment variables set using `ENV` will persist when a container is run from the resulting image.
> -- Dockerfile reference, ENV

The test build declared both and showed the split. With:

```dockerfile
FROM alpine
ARG BUILD_VER=v1
ENV APP_ENV=runtime-visible
RUN echo "ARG_BUILD_VER=$BUILD_VER ENV_APP=$APP_ENV"
```

the `RUN` step sees both at build time (`ARG_BUILD_VER=v1`, `ENV_APP=runtime-visible`), but at runtime only the `ENV` survives. `docker inspect` reports `ENV=[PATH=... APP_ENV=runtime-visible]` -- no `BUILD_VER`. Meanwhile `docker history` still shows the `ARG BUILD_VER=v1` line, which is exactly why the docs warn:

> It isn't recommended to use build arguments for passing secrets such as user credentials, API tokens, etc. Build arguments are visible in the `docker history` command.
> -- Dockerfile reference, ARG

For secrets that must not linger in image metadata, the documented path is `RUN --mount=type=secret`, which keeps the secret out of the image layers.

One scoping detail worth knowing: an `ARG` variable comes into effect from the line on which it is declared, and environment variables defined with `ENV` always override an `ARG` of the same name. So if you set `ENV CONT_IMG_VER=v1.0.0` after `ARG CONT_IMG_VER`, the `RUN` instructions use `v1.0.0` even when `--build-arg CONT_IMG_VER=v2.0.1` was passed.

For multi-stage builds the reference adds one more wrinkle, quoted verbatim:

> `FROM` instructions support variables that are declared by any `ARG` instructions that occur before the first `FROM`.
> -- Dockerfile reference, FROM

Those pre-`FROM` arguments do not automatically carry into later build stages. Further down the same section, the reference adds:

> An `ARG` declared before a `FROM` is outside of a build stage, so it can't be used in any instruction after a `FROM`. To use the default value of an `ARG` declared before the first `FROM` use an `ARG` instruction without a value inside of a build stage:
> -- Dockerfile reference, FROM

In practice that means a global `ARG CODE_VERSION=latest` before the first `FROM` can parameterize `FROM base:${CODE_VERSION}`, but each stage that needs the value must re-declare it with a value-less `ARG CODE_VERSION`.

## WORKDIR and USER

`WORKDIR` sets the working directory for every `RUN`, `CMD`, `ENTRYPOINT`, `COPY`, and `ADD` instruction that follows it. Two behaviors from the reference:

> The `WORKDIR` instruction sets the working directory for any `RUN`, `CMD`, `ENTRYPOINT`, `COPY` and `ADD` instructions that follow it in the Dockerfile. If the `WORKDIR` doesn't exist, it will be created even if it's not used in any subsequent Dockerfile instruction.
> -- Dockerfile reference, WORKDIR

It can be used multiple times, and a relative path resolves against the previous `WORKDIR` -- `WORKDIR /a`, then `WORKDIR b`, then `WORKDIR c` lands you in `/a/b/c`.

`USER` sets the identity for the rest of the stage:

> The `USER` instruction sets the user name (or UID) and optionally the user group (or GID) to use as the default user and group for the remainder of the current stage.
> -- Dockerfile reference, USER

The specified user is used for `RUN` instructions, and at runtime for the `ENTRYPOINT` and `CMD`. One gotcha the docs flag: when you specify a group, the user ends up with only that group membership; any other configured group memberships are ignored.

## Layer caching: order your layers

The cache rule, from the docs' cache-optimization page:

> When building with Docker, a layer is reused from the build cache if the instruction and the files it depends on hasn't changed since it was previously built.
> -- Docker build cache, optimize

And the ordering rule that follows from it:

> Because a change causes a rebuild for steps that follow, try to make expensive steps appear near the beginning of the Dockerfile. Steps that change often should appear near the end of the Dockerfile, to avoid triggering rebuilds of layers that haven't changed.
> -- Docker build cache, optimize

The classic example is dependency installation. Copying everything first, then installing, means any source change reinstalls all dependencies. Splitting the `COPY` fixes it:

```dockerfile
FROM node
WORKDIR /app
COPY package.json yarn.lock .
RUN npm install
COPY . .
RUN npm build
```

Package files change rarely, so the `npm install` layer stays cached across everyday source edits. The docs' summary of the technique: by installing dependencies in earlier layers, there is no need to rebuild those layers when a project file has changed.

## Practical checklist

A short ordering convention used in practice (this is a working convention, not a documented rule, though it follows directly from the documented cache behavior):

1. Put `FROM`, base-image pins, and rarely-changing config near the top.
2. Copy dependency manifests next, install dependencies, then copy the full source last.
3. Use exec form for `ENTRYPOINT` and `CMD` so signals reach your process.
4. Use `COPY` by default; reach for `ADD` only for remote URLs or tar auto-extraction.
5. Keep secrets out of both `ENV` and `ARG`; use `RUN --mount=type=secret` for build-time secrets so they never land in image layers or `docker history`.
6. Set `WORKDIR` early and `USER` before the instructions that need the lower-privilege identity.

## Sources

- [Docker build best practices](https://raw.githubusercontent.com/docker/docs/main/content/manuals/build/building/best-practices.md) (accessed 2026-12-17)
- [Docker build cache optimization](https://raw.githubusercontent.com/docker/docs/main/content/manuals/build/cache/optimize.md) (accessed 2026-12-17)
- [BuildKit Dockerfile reference](https://raw.githubusercontent.com/moby/buildkit/master/frontend/dockerfile/docs/reference.md) (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
