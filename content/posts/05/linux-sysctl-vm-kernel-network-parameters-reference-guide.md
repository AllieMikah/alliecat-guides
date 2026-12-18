---
title: "Linux sysctl: Kernel, VM & Network Parameters Reference"
date: "2026-12-17"
lane: "05"
slug: "linux-sysctl-vm-kernel-network-parameters-reference-guide"
author: "AllieCat Productions"
description: "Tune Linux /proc/sys the right way: vm writeback and overcommit knobs, kernel panic and sysrq safety toggles, and core network socket buffers."
tags: ["linux", "sysctl", "kernel", "virtual-memory", "networking"]
draft: false
categories: ["PC Build Physics"]
review_passes: 3
---

# Linux sysctl: Kernel, VM & Network Parameters Reference

Linux exposes most kernel tunables under `/proc/sys`, and the `sysctl` command reads and writes them at runtime. Per the procps man page, "sysctl is used to modify kernel parameters at runtime. The parameters available are those listed under /proc/sys/." A dotted key like `vm.dirty_ratio` maps to `/proc/sys/vm/dirty_ratio`, and the man page notes that "The '/' separator is also accepted in place of a '.'."

This guide covers the virtual memory writeback and overcommit knobs, the kernel limit and crash/safety toggles, and the core network socket buffer and backlog knobs, plus the temporary versus persistent workflow that keeps changes alive across reboots.

## Virtual memory writeback and allocation

`vm.dirty_ratio` -- "Contains, as a percentage of total available memory that contains free pages and reclaimable pages, the number of pages at which a process which is generating disk writes will itself start writing out dirty data. The total available memory is not equal to total system memory."

`vm.dirty_background_ratio` -- "Contains, as a percentage of total available memory that contains free pages and reclaimable pages, the number of pages at which the background kernel flusher threads will start writing out dirty data. The total available memory is not equal to total system memory."

`vm.dirty_bytes` -- "Contains the amount of dirty memory at which a process generating disk writes will itself start writeback. Note: dirty_bytes is the counterpart of dirty_ratio. Only one of them may be specified at a time. When one sysctl is written it is immediately taken into account to evaluate the dirty memory limits and the other appears as 0 when read. Note: the minimum value allowed for dirty_bytes is two pages (in bytes); any value lower than this limit will be ignored and the old configuration will be retained."

`vm.dirty_background_bytes` -- "Contains the amount of dirty memory at which the background kernel flusher threads will start writeback. Note: dirty_background_bytes is the counterpart of dirty_background_ratio. Only one of them may be specified at a time. When one sysctl is written it is immediately taken into account to evaluate the dirty memory limits and the other appears as 0 when read."

`vm.dirty_writeback_centisecs` -- "The kernel flusher threads will periodically wake up and write old data out to disk. This tunable expresses the interval between those wakeups, in 100'ths of a second. Setting this to zero disables periodic writeback altogether."

`vm.dirty_expire_centisecs` -- "This tunable is used to define when dirty data is old enough to be eligible for writeout by the kernel flusher threads. It is expressed in 100'ths of a second. Data which has been dirty in-memory for longer than this interval will be written out next time a flusher thread wakes up."

`vm.vfs_cache_pressure` -- "This percentage value controls the tendency of the kernel to reclaim the memory which is used for caching of directory and inode objects." At the default value of vfs_cache_pressure=vfs_cache_pressure_denom the kernel will attempt to reclaim dentries and inodes at a "fair" rate with respect to pagecache and swapcache reclaim. Older kernels and docs spelled that default as the literal 100; current master expresses it as vfs_cache_pressure_denom, which the same document notes defaults to 100. "When vfs_cache_pressure=0, the kernel will never reclaim dentries and inodes due to memory pressure and this can easily lead to out-of-memory conditions." "Increasing vfs_cache_pressure significantly beyond vfs_cache_pressure_denom may have negative performance impact."

`vm.overcommit_memory` -- "This value contains a flag that enables memory overcommitment." The three modes:

- "When this flag is 0, the kernel compares the userspace memory request size against total memory plus swap and rejects obvious overcommits."
- "When this flag is 1, the kernel pretends there is always enough memory until it actually runs out."
- "When this flag is 2, the kernel uses a "never overcommit" policy that attempts to prevent any overcommit of memory."

"Note that user_reserve_kbytes affects this policy." "The default value is 0."

`vm.overcommit_ratio` -- "When overcommit_memory is set to 2, the committed address space is not permitted to exceed swap plus this percentage of physical RAM."

## Kernel limits and crash/safety knobs

`kernel.pid_max` -- "PID allocation wrap value. When the kernel's next PID value reaches this value, it wraps back to a minimum PID value. PIDs of value pid_max or larger are not allocated."

`kernel.panic` -- "The value in this file determines the behaviour of the kernel on a panic:"

- "if zero, the kernel will loop forever;"
- "if negative, the kernel will reboot immediately;"
- "if positive, the kernel will reboot after the corresponding number of seconds."

"When you use the software watchdog, the recommended setting is 60."

`kernel.sysrq` -- the documented section reads in full: "See Documentation/admin-guide/sysrq.rst." The complete SysRq key reference lives in that kernel document.

`kernel.dmesg_restrict` -- "When dmesg_restrict is set to 0 there are no restrictions. When dmesg_restrict is set to 1, users must have CAP_SYSLOG to use dmesg(8). The kernel config option CONFIG_SECURITY_DMESG_RESTRICT sets the default value of dmesg_restrict."

`kernel.kptr_restrict` -- "When kptr_restrict is set to 0 (the default) the address is hashed before printing. (This is the equivalent to %p.) When kptr_restrict is set to 1, kernel pointers printed using the %pK format specifier will be replaced with 0s unless the user has CAP_SYSLOG and effective user and group ids are equal to the real ids." When kptr_restrict is set to 2, kernel pointers printed using %pK will be replaced with 0s regardless of privileges. That is the strictest hardening mode: no capability requirements at all.

`kernel.perf_event_paranoid` -- "Controls use of the performance events system by unprivileged users (without CAP_PERFMON). The default value is 2." The documented levels:

- `-1`: "Allow use of (almost) all events by all users. Ignore mlock limit after perf_event_mlock_kb without CAP_IPC_LOCK."
- `>=0`: "Disallow ftrace function tracepoint by users without CAP_PERFMON. Disallow raw tracepoint access by users without CAP_PERFMON."
- `>=1`: "Disallow CPU event access by users without CAP_PERFMON."
- `>=2`: "Disallow kernel profiling by users without CAP_PERFMON."

## Network socket buffers and backlog

Seven knobs, quoted from the kernel docs:

| Knob | Documented description | Documented default |
| --- | --- | --- |
| `net.core.rmem_max` | "The maximum receive socket buffer size in bytes." | 4194304 |
| `net.core.wmem_max` | "The maximum send socket buffer size in bytes." | 4194304 |
| `net.core.rmem_default` | "The default setting of the socket receive buffer in bytes." | not stated in net.rst |
| `net.core.wmem_default` | "The default setting (in bytes) of the socket send buffer." | not stated in net.rst |
| `net.core.somaxconn` | "Limit of socket listen() backlog, known in userspace as SOMAXCONN." | 4096 (was 128 before linux-5.4) |
| `net.core.netdev_max_backlog` | "Maximum number of packets, queued on the INPUT side, when the interface receives packets faster than kernel can process them." | not stated in net.rst |
| `net.core.default_qdisc` | "The default queuing discipline to use for network devices." | pfifo_fast |

Notes on the table entries:

- `net.core.somaxconn` is documented in the kernel IP sysctl reference rather than in the current net.rst: "Defaults to 4096. (Was 128 before linux-5.4)" and "See also tcp_max_syn_backlog for additional tuning for TCP sockets."
- `net.core.default_qdisc`: "This allows overriding the default of pfifo_fast with an alternative." "Note that physical multiqueue interfaces still use mq as root qdisc, which in turn uses this default for its leaves. Virtual devices (like e.g. lo or veth) ignore this setting and instead default to noqueue."

## Temporary versus persistent settings

`sysctl -w` writes a value immediately: "Force all arguments to be write arguments and print an error if they cannot be parsed this way." In practice, values set this way do not survive a reboot -- that is practical convention, not a documented rule in sysctl(8).

```bash
sysctl -w vm.dirty_ratio=40
sysctl -w net.core.somaxconn=4096
```

`sysctl -p FILE` -- "Load in sysctl settings from the file specified or /etc/sysctl.conf if none given." Specifying `-` as the filename means reading data from standard input, and file arguments are read in the order they are specified.

`sysctl --system` -- "Load settings from all system configuration files." The documented precedence, read in order from top to bottom:

```text
/etc/sysctl.d/*.conf
/run/sysctl.d/*.conf
/usr/local/lib/sysctl.d/*.conf
/usr/lib/sysctl.d/*.conf
/lib/sysctl.d/*.conf
```

"Once a file of a given filename is loaded, any file of the same name in subsequent directories is ignored." "All configuration files are sorted in lexicographic order, regardless of the directory they reside in." "The file /etc/sysctl.conf is read last which means it can replace/override any parameters previously set in files in the listed directories." On systemd systems, systemd-sysctl does not use /etc/sysctl.conf, so keep settings under /etc/sysctl.d/.

Configuration file format, per sysctl.conf(5): each line describes a kernel parameter as token = value. "There is no need to use quotation marks for value, even if the value is a list of items." "Blank lines and lines that start with # or ; are ignored." "If a line begins with a single -, a failing attempt to set the value is ignored."

A working persistent example, `/etc/sysctl.d/99-custom.conf`:

```ini
# Writeback thresholds and listen backlog.
vm.dirty_background_ratio = 10
vm.dirty_ratio = 40
net.core.somaxconn = 4096
net.core.default_qdisc = fq_codel
```

Apply and confirm:

```bash
sysctl --system
sysctl vm.dirty_ratio net.core.somaxconn
```

## Common failure modes

Six failure modes that bite in practice:

| # | Failure mode | What happens | Fix |
| --- | --- | --- | --- |
| 1 | dirty_bytes written after dirty_ratio | "When one sysctl is written it is immediately taken into account to evaluate the dirty memory limits and the other appears as 0 when read." | Set only one of the pair. |
| 2 | dirty_bytes below two pages | "any value lower than this limit will be ignored and the old configuration will be retained" | Use a value of at least two pages in bytes. |
| 3 | -w value lost after reboot | Values written with sysctl -w do not survive a reboot (practical convention). | Persist in /etc/sysctl.d/*.conf and re-apply with sysctl --system. |
| 4 | Duplicate filenames across directories | "Once a file of a given filename is loaded, any file of the same name in subsequent directories is ignored." | Use distinct filenames; earlier directories win. |
| 5 | Expecting /etc/sysctl.conf on systemd | systemd-sysctl does not use /etc/sysctl.conf. | Keep settings under /etc/sysctl.d/*.conf. |
| 6 | Config line starting with - | "a failing attempt to set the value is ignored" | Drop the leading - or fix the key name. |

## Sources

- [Documentation for /proc/sys/vm/ (vm.rst)](https://raw.githubusercontent.com/torvalds/linux/master/Documentation/admin-guide/sysctl/vm.rst) (accessed 2026-12-17)
- [Documentation for /proc/sys/ (kernel.rst)](https://raw.githubusercontent.com/torvalds/linux/master/Documentation/admin-guide/sysctl/kernel.rst) (accessed 2026-12-17)
- [Documentation for /proc/sys/net/ (net.rst)](https://raw.githubusercontent.com/torvalds/linux/master/Documentation/admin-guide/sysctl/net.rst) (accessed 2026-12-17)
- [IP networking sysctl parameters (ip-sysctl.rst)](https://raw.githubusercontent.com/torvalds/linux/master/Documentation/networking/ip-sysctl.rst) (accessed 2026-12-17)
- [sysctl(8) man page (procps-ng)](https://raw.githubusercontent.com/procps-ng/procps/master/man/sysctl.8) (accessed 2026-12-17)
- [sysctl.conf(5) man page (procps-ng)](https://raw.githubusercontent.com/procps-ng/procps/master/man/sysctl.conf.5) (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
