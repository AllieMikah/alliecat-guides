---
title: "Linux cgroup v2 Resource Limits: CPU, Memory, IO and Magic SysRq Recovery Guide"
date: "2026-12-18"
lane: "05"
slug: "linux-cgroups-v2-memory-cpu-io-limits-sysrq-recovery-guide"
author: "AllieCat Productions"
description: "Copy-paste cgroup v2 control files for CPU, memory, IO and pids limits, plus the Magic SysRq bitmask and recovery keys for hung Linux systems."
tags: ["linux", "cgroups", "resource-limits", "cpu", "memory", "io", "sysrq", "recovery"]
draft: false
categories: ["PC Build Physics"]
review_passes: 3
---

# Linux cgroup v2 Resource Limits: CPU, Memory, IO and Magic SysRq Recovery Guide

This guide walks the cgroup v2 unified hierarchy control files that cap CPU
bandwidth, protect or throttle memory, limit block IO, and cap process counts,
then covers the Magic SysRq escape hatch for machines that are too hung for
normal tooling. Everything quoted here comes straight from the two kernel.org
admin-guide pages linked at the bottom; anything flagged as practical
convention is tuning advice, not a documented rule.

## The unified hierarchy in one breath

In cgroup v2 there is one hierarchy. A cgroup directory exposes a
`cgroup.controllers` file "which lists all controllers available for the
cgroup to enable", and for the example root the documented output is simply
`cpu io memory`. Note the documented starting state: "No controller is
enabled by default."

You hand controllers down to children by writing to `cgroup.subtree_control`:

```bash
echo "+cpu +memory -io" > cgroup.subtree_control
```

The docs add the governing rule: "Only controllers which are listed in
'cgroup.controllers' can be enabled."

## Quick-pick table

| Goal | File to write | Example value |
| --- | --- | --- |
| Cap CPU bandwidth | `cpu.max` | `echo "200000 100000" > cpu.max` |
| Share CPU fairly | `cpu.weight` | `echo "200" > cpu.weight` |
| Protect memory from reclaim | `memory.min` | `echo "1G" > memory.min` |
| Emergency recovery on a hung box | `/proc/sysrq-trigger` | `echo _reisub > /proc/sysrq-trigger` |

The specific numbers above are practical convention -- pick values that match
your workload; the kernel documents the formats, not your choices.

## CPU: cpu.max and cpu.weight

`cpu.max` is "A read-write two value file which exists on non-root cgroups.
The default is 'max 100000'." The format is "`$MAX $PERIOD` which indicates
that the group may consume up to $MAX in each $PERIOD duration. 'max' for
$MAX indicates no limit." One documented subtlety: "If only one number is
written, $MAX is updated." So `echo 200000 > cpu.max` changes the cap but
leaves the period untouched.

```bash
# 200 ms (200,000 us) per 100 ms (100,000 us) period -- 2 full cores of CPU bandwidth (practical interpretation)
echo "200000 100000" > cpu.max
```

`cpu.weight` is "A read-write single value file which exists on non-root
cgroups. The default is '100'. For non idle groups (cpu.idle = 0), the weight
is in the range [1, 10000]." If a cgroup is set to SCHED_IDLE (`cpu.idle = 1`)
the weight reads as 0. Weight "proportionally distributes CPU cycles to active
children" -- it is a share knob, not a cap. Use `cpu.max` for ceilings and
`cpu.weight` for relative priority; that split is practical convention.

## Memory: min, low, high, max and swap

The memory controller gives you four independent knobs plus a swap limit:

| File | Default | Documented behavior |
| --- | --- | --- |
| `memory.min` | `"0"` | "Hard memory protection." Usage within the effective min boundary "won't be reclaimed under any conditions"; if no unprotected reclaimable memory is available, "OOM killer is invoked." |
| `memory.low` | `"0"` | "Best-effort memory protection." |
| `memory.high` | `"max"` | "Memory usage throttle limit." Over the high boundary, processes "are throttled and put under heavy reclaim pressure"; going over the high limit "never invokes the OOM killer." |
| `memory.max` | `"max"` | "Memory usage hard limit. This is the main mechanism to limit memory usage of a cgroup." At the limit with usage that cannot be reduced, "the OOM killer is invoked in the cgroup." |
| `memory.swap.max` | `"max"` | "Swap usage hard limit." At the limit, "anonymous memory of the cgroup will not be swapped out." |

A documented practical pattern: `memory.high` is the throttle you want before
anything dies, because crossing it never triggers the OOM killer, while
`memory.max` is where the OOM killer lives. Layering `memory.low` under
`memory.max` gives best-effort protection to important subtrees. That layering
recipe is practical convention; each file's semantics are quoted above.

```bash
# Protect 1G hard, throttle at 4G, hard-cap at 6G, cap swap at 512M
echo "1G" > memory.min
echo "4G" > memory.high
echo "6G" > memory.max
echo "512M" > memory.swap.max
```

## IO and pids: io.max and pids.max

`io.max` is "A read-write nested-keyed file which exists on non-root cgroups.
BPS and IOPS based IO limit. Lines are keyed by $MAJ:$MIN device numbers and
not ordered." The nested keys are `rbps` (max read bytes per second), `wbps`
(max write bytes per second), `riops` (max read IO operations per second) and
`wiops` (max write IO operations per second). The documented example writes
`echo "8:16 rbps=2097152 wiops=120" > io.max` and reads back
`8:16 rbps=2097152 wbps=max riops=max wiops=120`, and shows that a limit can
be removed individually, e.g. `echo "8:16 wiops=max" > io.max`.

```bash
# Find the device numbers first (practical convention)
lsblk -o NAME,MAJ:MIN,MOUNTPOINT
echo "8:16 rbps=2097152 wiops=120" > io.max
```

`pids.max` is "A read-write single value file which exists on non-root
cgroups. The default is 'max'. Hard limit of number of processes." The
companion readout, `pids.current`, reports "The number of processes currently
in the cgroup". Fork-bomb protection means setting `pids.max` above your
service's peak legitimate process/thread count (with headroom), while still
low enough to stop a fork bomb -- how much headroom is practical convention.

## Magic SysRq: the bitmask and the keys

SysRq is enabled at kernel build time via `CONFIG_MAGIC_SYSRQ`, and at runtime
`/proc/sys/kernel/sysrq` "controls the functions allowed to be invoked via the
SysRq key. The default value in this file is set by the
CONFIG_MAGIC_SYSRQ_DEFAULT_ENABLE config symbol, which itself defaults to 1."
The documented value space is:

- `0` - disable sysrq completely
- `1` - enable all functions of sysrq
- `>1` - bitmask of allowed sysrq functions

The bitmask bits, as documented: `0x2` enables control of console logging
level, `0x4` control of keyboard, `0x8` debugging dumps of processes,
`0x10` the sync command, `0x20` remount read-only, `0x40` signalling of
processes (term, kill, oom-kill), `0x80` allow reboot/poweroff, and `0x100` nicing of
all RT tasks. "The number may be written here either as decimal or as
hexadecimal with the 0x prefix."

```bash
# Allow everything, then verify
echo 1 > /proc/sys/kernel/sysrq
cat /proc/sys/kernel/sysrq
```

On x86 "You press the key combo ALT-SysRq-<command key>", and "The <command
key> is case sensitive." When the keyboard is gone, write to
`/proc/sysrq-trigger` instead: "Invocation of any operation via
/proc/sysrq-trigger is always allowed (by a user with admin privileges)."
Multiple keys can be chained by prepending a single underscore -- the
documented example is `echo _reisub > /proc/sysrq-trigger`, which processes
every character.

The documented command keys:

| Key | Documented action |
| --- | --- |
| `b` | "Will immediately reboot the system without syncing or unmounting your disks." |
| `c` | "Will perform a system crash and a crashdump will be taken if configured." |
| `d` | "Shows all locks that are held." |
| `e` | "Send a SIGTERM to all processes, except for init." |
| `f` | "Will call the oom killer to kill a memory hog process, but do not panic if nothing can be killed." |
| `i` | "Send a SIGKILL to all processes, except for init." |
| `j` | Forcibly "Just thaw it" -- filesystems frozen by the FIFREEZE ioctl. |
| `m` | "Will dump current memory info to your console." |
| `p` | "Will dump the current registers and flags to your console." |
| `r` | "Turns off keyboard raw mode and sets it to XLATE." |
| `s` | "Will attempt to sync all mounted filesystems." |
| `t` | "Will dump a list of current tasks and their information to your console." |
| `u` | "Will attempt to remount all mounted filesystems read-only." |
| `w` | "Dumps tasks that are in uninterruptible (blocked) state." |
| `R` | "Replay the kernel log messages on consoles." |

The classic REISUB sequence (`r`, `e`, `i`, `s`, `u`, `b`) is practical
convention, not a documented rule: unraw the keyboard, terminate everything
but init, force-kill the rest, sync, remount read-only, reboot. The docs note
that `b` is "good when you're unable to shut down" and that `s` is "handy
before yanking removable medium", and that waiting for "OK" and "Done" on
screen matters -- the remount is not complete until you see them.

## Failure modes and fixes

| Symptom | Cause | Fix |
| --- | --- | --- |
| Writing `+cpu` fails in a child | Controller not in parent's `cgroup.controllers` | Enable it upward first; only listed controllers can be enabled |
| `cpu.max` accepts but nothing is capped | `$MAX` still set to `max` (default `max 100000`); writing a single number updates `$MAX` but leaves the period untouched | Write both values: `echo "MAX PERIOD" > cpu.max` |
| Processes throttled to a crawl | `memory.high` crossed | Raise `memory.high`; throttle before OOM is by design |
| OOM killer fires unexpectedly | `memory.max` reached with unreducible usage | Raise `memory.max` or reduce workload; check `memory.swap.max` |
| SysRq keys do nothing | `kernel.sysrq` is 0 or bitmask lacks the bit | `echo 1 > /proc/sys/kernel/sysrq`, or set the specific bit |
| `echo reisub > /proc/sysrq-trigger` seems ignored | Only the first character is processed; the rest of the string is ignored | Prepend a single underscore: `echo _reisub > /proc/sysrq-trigger` |

## Sources

- [cgroup v2 -- Linux Kernel Admin Guide](https://docs.kernel.org/admin-guide/cgroup-v2.html) (accessed 2026-12-18)
- [Linux Magic System Request Key Hacks -- Linux Kernel Admin Guide](https://docs.kernel.org/admin-guide/sysrq.html) (accessed 2026-12-18)

*Published by AllieCat Productions (online digital publishing & tools).*
