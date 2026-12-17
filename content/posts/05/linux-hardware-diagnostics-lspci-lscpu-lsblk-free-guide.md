---
title: "Linux Hardware Diagnostics Cookbook: Inspect PCIe Lanes, CPU Topology, Block Devices & RAM with lspci, lscpu, lsblk & free"
date: "2026-12-17"
lane: "05"
slug: "linux-hardware-diagnostics-lspci-lscpu-lsblk-free-guide"
author: "AllieCat Productions"
description: "A copy-paste Linux hardware triage cookbook: PCIe lanes with lspci, CPU topology with lscpu, block devices with lsblk, and RAM with free - instant triage."
tags: ["linux", "hardware", "diagnostics", "lspci", "lscpu", "lsblk", "free", "sysadmin"]
draft: false
categories: ["PC Build Physics"]
review_passes: 3
---

# Linux Hardware Diagnostics Cookbook: Inspect PCIe Lanes, CPU Topology, Block Devices & RAM with lspci, lscpu, lsblk & free

When a Linux box behaves strangely, the fastest path is to look at the four
things that actually break: PCIe devices, CPU topology, block devices, and
RAM. This cookbook walks through `lspci`, `lscpu`, `lsblk`, and `free` with
the exact flags the official manual pages document, plus a copy-paste triage
block you can run first and a failure-mode table for the classic mistakes.

## Quick Copy-Paste Summary

```bash
sudo lspci -nnk                                        # PCIe devices, numeric+name IDs, kernel driver binding
lscpu -e                                               # per-CPU topology table (core, socket, node columns)
lsblk -o NAME,SIZE,ROTA,TRAN,MODEL,MOUNTPOINTS         # block devices with rotation + transport
free -h                                                # human-readable RAM; read 'available', not 'free'
```

Run those four first. Then use the walkthrough below to dig into whichever
subsystem looks wrong.

One build-dependence note on the `lsblk` line: the man page documents both a
singular `MOUNTPOINT` column and a plural `MOUNTPOINTS` column (the plural
one arrived with util-linux 2.37), and `MODEL` is a practical column name
that does not appear anywhere on the man page itself. If a column errors on
your distro, run `lsblk --list-columns` to see exactly what your build
offers.

## Exact Configuration / Step-by-Step Walkthrough

### Step 1: lspci -- PCIe devices, drivers, and link fields

By default, `lspci` "shows a brief list of devices", and the manual page
says: "-v Be verbose and display detailed information about all devices."
"-vv Be very verbose and display more details. This level includes
everything deemed useful." "-vvv Be even more verbose and display everything
we are able to parse, even if it doesn't look interesting at all (e.g.,
undefined memory regions)."

Driver binding: "-k Show kernel drivers handling each device and also kernel
modules capable of handling it. Turned on by default when -v is given in the
normal mode of output." That is the flag you want when a device shows up but
the kernel never claimed a driver for it.

IDs: "-nn Show PCI vendor and device codes as both numbers and names." Use
it when you are pasting results into vendor ID lookups or bug reports.

Slot filtering: "-s [[[[<domain>]:]<bus>]:][<device>][.[<func>]] Show only
devices in the specified domain". As a practical convention, once you know
the bus address of the card you care about, `sudo lspci -s <bus>:<dev>.<func> -vv`
is the tightest view of that one device.

Root and extended config space: "Access to some parts of the PCI
configuration space is restricted to root on many operating systems, so the
features of lspci available to normal users are limited." And "-xxx Show
hexadecimal dump of the whole PCI configuration space. It is available only
to root as several PCI devices crash when you try to read some parts of the
config space (this behavior probably doesn't violate the PCI standard, but
it's at least very stupid)." In practice, link speed/width fields such as LnkCap and LnkSta are
the fields people reach for when checking whether a card is negotiating the
lanes it should be -- those appear in `-vv` output on typical PCIe hardware,
and reading them usually needs root. (The man page documents the root
restriction verbatim above; the LnkCap/LnkSta field names are a practical
convention of what `-vv` prints, not quoted page text.)

### Step 2: lscpu -- CPU architecture and topology

"lscpu gathers CPU architecture information from sysfs, /proc/cpuinfo and any
applicable architecture-specific libraries." The output "includes ...
information about the CPU caches and cache sharing, family, model, bogoMIPS,
byte order, stepping and microcode version."

Topology: "On architectures that support retrieving physical topology
information, lscpu also displays the number of physical sockets, chips,
cores in the host system." This is where you check whether hyperthreading or
NUMA is doing what you think it is.

Extended and machine-readable output: "-e, --extended[=list] Display the CPU
information in human-readable format. If the list argument is omitted, the
default columns are included in the command output." You can restrict the
columns: `lscpu -e=cpu,node`. Caches: "-C, --caches[=list] Display details
about CPU caches." JSON: "-J, --json Use JSON output format for the default
summary or extended output (see --extended)."

```bash
lscpu              # full summary
lscpu -e           # per-CPU table
lscpu -e=cpu,node  # only cpu + node columns
lscpu -C           # cache details
lscpu -J           # JSON for scripts
```

### Step 3: lsblk -- block devices, filesystems, and UUIDs

"By default, the command prints all block devices (except RAM disks)" in a
tree. Filesystem info: "-f, --fs Output info about filesystems. This option
is equivalent to -o NAME,FSTYPE,FSVER,LABEL,UUID,FSAVAIL,FSUSE%,MOUNTPOINTS."
The page also says "The authoritative information about filesystems and
raids is provided by the blkid(8) command."

Whole-device view: "-d, --nodeps Do not print holder devices or slaves. For
example, lsblk --nodeps /dev/sda prints information about the sda device
only." As a practical convention, `-d` is the quick way to list physical
disks without the holder stack above them.

Custom columns and JSON: `-o` accepts a column list (for example
`-o NAME,SIZE,ROTA,TRAN,MODEL,MOUNTPOINTS`), and "-J, --json Use JSON output
format." The manual page warns: "The default output ... is subject to
change. So whenever possible, you should avoid using default outputs in your
scripts. Always explicitly define expected columns by using --output
columns-list and --list in environments where a stable output is required."
Use `lsblk --list-columns` to see what columns exist on your build -- that
is the check to run first when a column misbehaves on an older distro: the
plural `MOUNTPOINTS` column arrived with util-linux 2.37 (older util-linux releases predate the plural column, so fall back to
singular `MOUNTPOINT` there), and `MODEL` is a practical column name
that does not appear anywhere on the man page itself.

```bash
lsblk -f                                             # filesystems + UUIDs
lsblk -d -o NAME,SIZE,ROTA,TRAN,MODEL               # physical disks only
lsblk -J -o NAME,SIZE,TYPE,MOUNTPOINTS              # JSON for scripts
lsblk --list-columns                                # available columns
```

### Step 4: free -- RAM, and the difference between free and available

"free displays the total amount of free and used physical and swap memory in
the system, as well as the buffers and caches used by the kernel. The
information is gathered by parsing /proc/meminfo."

Units: "-h, --human Show all output fields automatically scaled to shortest
three digit unit and display the units of print out." "-m, --mebi Display the
amount of memory in mebibytes. -g, --gibi Display the amount of memory in
gibibytes."

The field definitions matter. Verbatim from the manual page: "used Used or
unavailable memory (calculated as total - available)"; "free Unused memory
(MemFree and SwapFree in /proc/meminfo)"; "buff/cache Sum of buffers and
cache"; and "available Estimation of how much memory is available for
starting new applications, without swapping. Unlike the data provided by the
cache or free fields, this field takes into account page cache and also that
not all reclaimable memory slabs will be reclaimed due to items being in use
(MemAvailable in /proc/meminfo)".

The classic reading mistake is treating a small `free` value as a crisis. On
a healthy Linux box, `free` is small on purpose because the kernel fills
unused RAM with cache. The number to watch is `available`.

```bash
free -h    # human-readable; watch 'available'
free -m    # mebibytes, easier to compare against process RSS numbers
```

## Command and Flag Comparison

| Command | Flag | What the manual page documents | Triage use |
| --- | --- | --- | --- |
| lspci | (none) | "shows a brief list of devices" | first look at every PCIe device |
| lspci | -v / -vv / -vvv | increasing verbosity; -vv "includes everything deemed useful" | driver claims, link fields |
| lspci | -k | "Show kernel drivers handling each device and also kernel modules capable of handling it" | device present but no driver bound |
| lspci | -nn | "Show PCI vendor and device codes as both numbers and names" | ID lookups and bug reports |
| lspci | -s | "Show only devices in the specified domain" | isolate one slot/device |
| lspci | -xxx | hex dump of config space, "available only to root" | deep register-level debugging |
| lscpu | -e | "Display the CPU information in human-readable format" | per-CPU topology table |
| lscpu | -C | "Display details about CPU caches" | cache sizes and sharing |
| lscpu | -J | "Use JSON output format for the default summary or extended output" | scripts and monitoring |
| lsblk | -f | "Output info about filesystems" (NAME,FSTYPE,FSVER,LABEL,UUID,...) | UUIDs and mount points |
| lsblk | -d | "Do not print holder devices or slaves" | physical-disk-only view |
| lsblk | -o | explicit column list | stable script output |
| lsblk | -J | "Use JSON output format" | structured consumption |
| free | -h | "Show all output fields automatically scaled to shortest three digit unit" | quick readable check |
| free | -m / -g | memory in mebibytes / gibibytes | match against process RSS numbers |

## Common Failure Modes & Practical Fixes

| Symptom | Cause | Fix |
| --- | --- | --- |
| Small `free` RAM looks like an imminent OOM | `free` excludes cache by design; the manual page defines `available` as the estimate of memory for new applications without swapping | Read the `available` column; only panic if it is truly low or swap is climbing |
| `lspci -vv` shows sparse or missing link information without sudo | "Access to some parts of the PCI configuration space is restricted to root on many operating systems" | Re-run with `sudo` so the extended config space is readable |
| A script breaks after an OS update changes lsblk output | "The default output ... is subject to change" | Pin columns with `-o NAME,SIZE,TYPE,...` and check `lsblk --list-columns` |
| UUID or FSTYPE columns come back empty | Filesystem info comes from udev/blkid; without udev the command must read devices directly and "root permissions are necessary" | Run as root, or call `blkid` directly |
| `buff/cache` is mistaken for memory you can reclaim instantly | The page defines `buff/cache` as "Sum of buffers and cache", only partly reclaimable | Use `available`, which accounts for unreclaimable slabs and page cache |

## Sources

- lspci(8) manual page: https://man7.org/linux/man-pages/man8/lspci.8.html (accessed 2026-12-17)
- lscpu(1) manual page: https://man7.org/linux/man-pages/man1/lscpu.1.html (accessed 2026-12-17)
- lsblk(8) manual page: https://man7.org/linux/man-pages/man8/lsblk.8.html (accessed 2026-12-17)
- free(1) manual page: https://man7.org/linux/man-pages/man1/free.1.html (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
