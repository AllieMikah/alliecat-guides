---
title: "Linux systemd Service Sandboxing: systemd.exec Hardening and systemd-analyze Security Scoring"
date: "2026-12-18"
lane: "14"
slug: "systemd-service-sandboxing-hardening-systemd-analyze-security-checklist"
author: "AllieCat Productions"
description: "Harden Linux systemd services: DynamicUser, ProtectSystem, ProtectHome, PrivateTmp, capability bounds, syscall filters, plus exposure scoring."
tags: ["systemd", "linux-hardening", "sandboxing", "dynamic-user", "protect-system", "syscall-filters"]
draft: false
categories: ["Small-Team Security"]
review_passes: 3
---

# Linux systemd Service Sandboxing: systemd.exec Hardening and systemd-analyze Security Scoring

> *Educational guide with generic configuration examples -- not legal or compliance advice.*

systemd gives every service unit a sandbox it can switch on directive by
directive. The execution-parameters page (`systemd.exec`) defines the knobs;
`systemd-analyze security` scores how tightly a unit is actually wrapped.
Everything below is grounded in the official freedesktop.org documentation
(accessed 2026-12-18), so the semantics, defaults, and caveats are the
documented ones. Your distribution may ship different systemd versions --
the documented behavior is what the man pages carry.

## Quick Copy-Paste Summary

A hardened baseline drop-in for a self-hosted app:

```ini
[Service]
DynamicUser=yes
NoNewPrivileges=yes
ProtectSystem=strict
ProtectHome=yes
PrivateTmp=yes
ReadWritePaths=/var/lib/myapp
CapabilityBoundingSet=CAP_NET_BIND_SERVICE
RestrictAddressFamilies=AF_INET AF_INET6
SystemCallFilter=@system-service
```

Then score it:

```bash
systemd-analyze security myapp.service
systemd-analyze security                # terse table of all loaded long-running units
systemd-analyze security --threshold=50 myapp.service
```

## The Directives, One by One

### DynamicUser=

The user/group name specified is dynamically allocated at the time the
service is started, and released at the time the service is stopped.
Services using `DynamicUser=yes` also implicitly enable `NoNewPrivileges=`
and `RestrictSUIDSGID=` -- and those cannot be disabled -- so invoked
processes cannot take benefit of or create SUID/SGID files or directories.

### ProtectSystem=

Takes a boolean argument or the special values `full` or `strict`. If
true, `/usr/` and the boot loader directories (`/boot` and `/efi`) are
mounted read-only for the unit's processes. If set to `full`, the `/etc/`
directory is mounted read-only, too. If set to `strict`, the entire file
system hierarchy is mounted read-only, except for the API file system
subtrees `/dev/`, `/proc/` and `/sys/`. If the service needs a writable
`/run/` (or a subdirectory of it), request it explicitly via
`ReadWritePaths=` or `RuntimeDirectory=`. Caveat from the page:
`ProtectSystem=` has no effect if the kernel is built without file system
namespacing, or if the service manager runs inside a container manager that
makes file system namespacing unavailable.

### ProtectHome=

Takes a boolean argument or the special values `read-only` or `tmpfs`. If
true, the directories `/home/`, `/root`, and `/run/user` are made
inaccessible and empty for the unit's processes. This setting is implied
if `DynamicUser=` is set. Note that it provides no protection if home
directories are placed at a non-standard location, i.e. outside of the
hierarchies listed above.

### PrivateTmp=

With `PrivateTmp=yes` the unit automatically gains dependencies of type
`Wants=` and `After=` on all mounts required to access `/tmp/` and
`/var/tmp/`, plus an automatic `After=` dependency on
`systemd-tmpfiles-setup`. Combined with dynamic user/group allocation, a
unit cannot leave files around after the service stops.

### NoNewPrivileges=

Blocks the privilege-escalation path: processes invoked by the unit cannot
take benefit of SUID/SGID binaries. It is implicitly enabled (and cannot be
disabled) for `DynamicUser=yes` services.

### CapabilityBoundingSet=

Controls which capabilities to include in the capability bounding set for
the executed process (see `capabilities(7)`). Takes a whitespace-separated
list. Anything not listed is simply not in the bounding set, so a dropped
capability cannot be regained by the process.

### RestrictAddressFamilies=

Restricts the set of socket address families accessible to the processes of
this unit. Takes `none`, or a comma- or space-separated list of address
families such as `AF_INET AF_INET6`. This is the knob for cutting exotic
socket families a service never uses.

### SystemCallFilter=

Filters which system calls the unit's processes may issue -- for example
`SystemCallFilter=@system-service` allows only a limited subset of system
calls. The `SystemCallFilter=`, `RestrictAddressFamilies=`, and
`RestrictSUIDSGID=` settings apply to the equivalent io_uring operations as
well, so filtering is not bypassed by the io_uring path -- but note this
enforcement requires kernels supporting io_uring BPF filters (Linux 7.0
and newer). On those kernels, `SystemCallFilter=~io_uring_setup` denies
io_uring entirely.

### ReadWritePaths=

Pokes explicit writable holes in an otherwise read-only hierarchy. Each
setting takes a space-separated list of paths relative to the host's root
directory. Paths listed here stay writable even under
`ProtectSystem=strict` -- this is how you allow-list specific paths for
write access -- and they are accessible from within the namespace with the
same access modes as from outside of it. Note that `ReadWritePaths=` cannot
be used to gain write access to a file system whose superblock is mounted
read-only; it only controls the mount point, not the superblock. Pair it
with `RuntimeDirectory=` for `/run/` needs. This is how a strict service
keeps its state directory (`/var/lib/myapp` in the example above) writable
while everything else is read-only. With `DynamicUser=yes`,
`StateDirectory=myapp` creates the directory under `/var/lib/private/`
(a host directory made inaccessible to unprivileged users, which shields
it from dynamic-user ID recycling), whereas `ReadWritePaths=` keeps the
existing host permissions on the paths you list.

## Scoring: systemd-analyze security

`systemd-analyze security` analyzes the security and sandboxing settings of
one or more specified service units. If at least one unit name is
specified, a detailed analysis is shown. If no unit name is specified, all
currently loaded, long-running service units are inspected and a terse
table with results is shown.

The command checks for various security-related service settings, assigning
each a numeric "exposure level" value, depending on how important the
setting is. It then calculates an overall exposure level for the whole unit,
which is an estimation in the range 0.0 to 10.0 indicating how exposed a
service is security-wise. High exposure levels indicate very little applied
sandboxing; low exposure levels indicate tight sandboxing and strongest
security restrictions.

Two honest caveats from the same page: a high exposure level neither means
that there is no effective sandboxing applied by the service code itself,
nor that the service is actually vulnerable to remote attack -- it is an
estimation. And the analysis only covers the per-service security features
systemd itself implements; anything layered on by other mechanisms is not
counted.

Useful flags: `--threshold=NUMBER` compares the overall exposure level
against a custom value and defaults to 100 -- the 0-100 integer scale maps
onto the 0.0-10.0 exposure score -- and `--security-policy=PATH` defines a
custom set of requirements in a JSON file against which the unit file(s)
are compared.

## Rollout Checklist

1. Pick a baseline: `DynamicUser=yes`, `NoNewPrivileges=yes`,
   `PrivateTmp=yes`, `ProtectHome=yes`.
2. Go strict: `ProtectSystem=strict`, then add `ReadWritePaths=` /
   `RuntimeDirectory=` only for the paths the service truly writes.
3. Bound the kernel surface: `CapabilityBoundingSet=`,
   `RestrictAddressFamilies=`, `SystemCallFilter=@system-service`.
4. Score before and after: run `systemd-analyze security <unit>` on the
   unhardened unit, apply the drop-in, re-run, and confirm the exposure
   level dropped.
5. Test in staging first -- a filter that is too tight breaks the service at
   runtime, and the exposure score will not tell you that.

## Sources (accessed 2026-12-18)

- [systemd.exec -- service unit execution parameters](https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html)
- [systemd.analyze -- analysis and tuning tools](https://www.freedesktop.org/software/systemd/man/latest/systemd-analyze.html)

*Published by AllieCat Productions (online digital publishing & tools).*
