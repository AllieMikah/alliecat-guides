---
title: "Linux Storage Diagnostics: findmnt, blkid, fstrim and swapon Guide"
date: "2026-12-17"
lane: "05"
slug: "linux-storage-diagnostics-findmnt-blkid-fstrim-swapon-guide"
author: "AllieCat Productions"
description: "Linux storage diagnostics with util-linux: findmnt mount tables, fstab verification, blkid probing and formats, fstrim trimming, swapon swap control."
tags: ["linux", "findmnt", "blkid", "fstrim", "swapon", "storage"]
draft: false
categories: ["PC Build Physics"]
review_passes: 3
---

# Linux Storage Diagnostics: findmnt, blkid, fstrim and swapon Guide

Four util-linux tools cover the everyday storage inspection loop. `findmnt` shows what is mounted and whether the mount tables are sane, `blkid` reports the identifiers and types sitting on block devices, `fstrim` discards unused blocks on SSDs, and `swapon` shows and controls swap areas. Everything below is grounded in the official util-linux manpages for these four commands.

## Quick Copy-Paste Summary / Deliverable

```bash
# Is /etc/fstab clean before a reboot?
findmnt --verify

# A readable table of what is mounted right now
findmnt -o TARGET,SOURCE,FSTYPE,OPTIONS

# What identifiers does one device carry, in shell-friendly form?
blkid -o export /dev/sda1

# Find a device by UUID
blkid -t UUID=1a2b3c4d-5e6f-7a8b-9c0d-1e2f3a4b5c6d

# Trim unused blocks on everything fstab points at, verbosely
fstrim -Av

# Swap state as a table, sizes in raw bytes
swapon --show --bytes
```

## Exact Configuration / Step-by-Step Walkthrough

### 1. findmnt: what is mounted, and whether fstab is sane

"findmnt will list all mounted filesystems or search for a filesystem." The manpage notes: "The findmnt command is able to search in /etc/fstab, /etc/mtab or /proc/self/mountinfo." Pick which table you want to read:

- `-s, --fstab` -- "Search in /etc/fstab. The output is in the list format (see --list)." This is the table you edit by hand, so it is the one to audit.
- `-m, --mtab` -- "Search in /etc/mtab. The output is in the list format by default (see --tree). The output may include user space mount options."
- `-k, --kernel[=method]` -- "Reads information about filesystems from the kernel. This is the default output. The format is tree-like and only includes mount options managed by the kernel (see also --mtab)."

The pre-reboot check is `-x, --verify`: "Check mount table content. The default is to verify /etc/fstab parsability and usability. It's possible to use this option also with --tab-file. It's possible to specify source (device) or target (mountpoint) to filter mount table. The option --verbose forces findmnt to print more details." Practical convention: wire `findmnt --verify` into any script that edits fstab, and run it before every reboot, not after.

Output control:

- `-o, --output list` -- "Define output columns. See the --help output to get a list of the currently supported columns."
- `-t, --types list` -- "Limit the set of printed filesystems. More than one type may be specified in a comma-separated list."
- `-T, --target path` -- "Define the mount target."
- `-D, --df` -- "Imitate the output of df(1). This option is equivalent to -o SOURCE,FSTYPE,SIZE,USED,AVAIL,USE%,TARGET but excludes all pseudo filesystems."
- `-J, --json` -- "Use JSON output format."

Documented examples worth stealing:

```bash
findmnt --fstab -t nfs
findmnt --fstab --evaluate
findmnt -n --raw --evaluate --output=target LABEL=/boot
findmnt --poll --mountpoint /mnt/foo
```

### 2. blkid: identifiers and types on a block device

"Use the specified output format" is controlled by `-o, --output format`. Note that "the order of variables and devices is not fixed" (manpage wording). The format parameter accepts seven values:

| Format | Manpage description |
|---|---|
| `full` | "print all tags (the default)"; intended for humans and not designed to be parsed |
| `value` | "print the value of the tags"; values are printed as-is, without any escaping |
| `list` | "print the devices in a user-friendly format"; DEPRECATED in favour of `lsblk(8)`, unsupported for low-level probing |
| `device` | "print the device name only"; always enabled for the `--label` and `--uuid` options |
| `udev` | "print key=value pairs for easy import into the udev environment"; keys prefixed by `ID_FS_` or `ID_PART_`; DEPRECATED |
| `export` | "print key=value pairs for easy import into the environment"; unsafe characters are escaped by a backslash so the shell `read` builtin can read the output back |
| `json` | "Print the tags entries in JSON objects"; the PARSING THE OUTPUT section calls it "the recommended machine readable output" |

`full` prints all tags and is the default. The `export` format is the shell-friendly one: it escapes unsafe characters by a backslash, which "makes it possible to read the output back by the shell read builtin". The separate `-d, --no-encoding` flag "disables the backslash escaping of the --output export format", and its manpage paragraph carries the warning that "Such output must not be parsed by a shell". The PARSING THE OUTPUT section adds the standing rule: "Never pass blkid output to eval or to any other interpreter."

Selection and probing:

- `-s, --match-tag tag` -- "For each (specified) device, show only the tags that match tag. It is possible to specify multiple --match-tag options."
- `-t, --match-token NAME=value` -- "Search for block devices with tokens named NAME that have the value value, and display any devices which are found." Common tokens are `TYPE`, `LABEL`, and `UUID`.
- `-p, --probe` -- "Switch to low-level superblock probing mode (bypassing the cache)." The manpage adds: "Note that low-level probing also returns information about partition table type (PTTYPE tag) and partitions (PART_ENTRY_* tags)."
- `-c, --cache-file cachefile` -- "Read from cachefile instead of reading from the default cache file (see the CONFIGURATION FILE section for more details)."

```bash
# Everything blkid knows about one device, export format
blkid -o export /dev/sdb1

# Force a fresh low-level probe instead of trusting the cache
blkid -p /dev/sdb1

# Locate the device carrying a given UUID, then mount it by UUID in fstab
blkid -t UUID=1a2b3c4d-5e6f-7a8b-9c0d-1e2f3a4b5c6d
```

### 3. fstrim: discard unused blocks

"fstrim is used on a mounted filesystem to discard (or "trim") blocks which are not in use by the filesystem." Scope options:

- `-a, --all` -- "Trim all mounted filesystems on devices that support the discard operation." Other supplied options like `--offset`, `--length`, `--step` and `--minimum` are applied to all of them.
- `-A, --fstab` -- "Trim all mounted filesystems mentioned in /etc/fstab on devices that support the discard operation."
- `-I, --listed-in list` -- restrict the run to a list of tables, for example `--listed-in /etc/fstab:/proc/self/mountinfo`.
- `-n, --dry-run` -- "This option does everything apart from actually call FITRIM ioctl." (manpage wording, verbatim.)
- `-v, --verbose` -- "Verbose execution. With this option fstrim will output the number of bytes passed from the filesystem down the block stack to the device for potential discard."

```bash
# See what would happen without trimming anything
fstrim -n -v /

# The common weekly pattern: everything fstab knows about
fstrim -Av
```

One documented caveat: "Running fstrim frequently, or even using mount -o discard, might negatively affect the lifetime of poor-quality SSD devices." The same manpage paragraph documents the normal cadence: "For most desktop and server systems a sufficient trimming frequency is once a week."

### 4. swapon: swap areas and priorities

- `-a, --all` -- "All devices marked as "swap" in /etc/fstab are made available, except for those with the "noauto" option."
- `-s, --summary` -- "Display swap usage summary by device. Equivalent to cat /proc/swaps." The manpage marks this output format DEPRECATED in favour of `--show`.
- `--show[=columns]` -- "Display a definable table of swap areas." Available columns are listed in `swapon --help`.
- `--bytes` -- "Display swap size in bytes in --show output instead of in user-friendly units."
- `-p, --priority priority` -- "Specify the priority of the swap device. priority is a value between 0 and 32767. Higher numbers indicate higher priority."
- `-d, --discard[=policy]` -- "Enable swap discards, if the swap backing device supports the discard or trim operation. This may improve performance on some Solid State Devices, but often it does not." With `--discard=once` the whole swap area is discarded a single time when swapon runs; with `--discard=pages` freed swap pages are discarded asynchronously before they are available for reuse. "If no policy is selected, the default behavior is to enable both discard types."

fstab entries can carry `discard`, `discard=once` or `discard=pages` as mount options, and can set priority via the swap priority field.

```bash
# What is active, with exact byte sizes
swapon --show --bytes

# Enable a swap device with an explicit priority
swapon -p 10 /dev/sdb1

# Enable discard on a swap partition while activating it
swapon --discard=pages /dev/sdb2
```

## Common Failure Modes & Practical Fixes

1. **fstab typo found only after reboot.** `findmnt --verify` checks /etc/fstab parsability and usability before the reboot, and `--verbose` prints more details. Run it as the last step of every fstab edit.
2. **blkid reports stale tags after repartitioning.** Use `-p` to switch to low-level superblock probing mode, which bypasses the cache. The probe also surfaces PTTYPE and PART_ENTRY_* tags that cached output can miss.
3. **fstrim appears to do nothing.** Check exit behaviour per device: `-a` only touches filesystems on devices that support the discard operation. Add `-v` to see bytes pushed down the block stack, and `-n` first to preview without calling the FITRIM ioctl.
4. **Swap ordering is backwards.** Priority values run 0 to 32767 and higher numbers mean higher priority. Re-check with `swapon --show` after changing priorities; the old `-s` summary is deprecated.
5. **Poor-quality SSD wearing early.** Frequent fstrim runs or `mount -o discard` might negatively affect the lifetime of cheap SSDs. For those devices, back off to a less frequent manual trim schedule.

## Sources

- [findmnt(8) manpage (util-linux AsciiDoc)](https://raw.githubusercontent.com/util-linux/util-linux/master/misc-utils/findmnt.8.adoc) (accessed 2026-12-17)
- [blkid(8) manpage (util-linux AsciiDoc)](https://raw.githubusercontent.com/util-linux/util-linux/master/misc-utils/blkid.8.adoc) (accessed 2026-12-17)
- [fstrim(8) manpage (util-linux AsciiDoc)](https://raw.githubusercontent.com/util-linux/util-linux/master/sys-utils/fstrim.8.adoc) (accessed 2026-12-17)
- [swapon(8) manpage (util-linux AsciiDoc)](https://raw.githubusercontent.com/util-linux/util-linux/master/sys-utils/swapon.8.adoc) (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
