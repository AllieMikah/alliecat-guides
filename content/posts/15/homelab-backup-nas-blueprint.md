---
title: "Home-Lab NAS Backup Blueprint: Automated rsync, ZFS Snapshots & Checksum Restore Verification"
date: "2026-12-16"
lane: "15"
slug: "homelab-backup-nas-blueprint"
author: "AllieCat Productions"
description: "Zero-fluff home-lab NAS backup blueprint: dry-run-first rsync, ZFS snapshots and incremental send, rclone crypt, plus a restore-drill verification table."
tags: ["rsync", "zfs", "rclone", "backup", "nas", "home-lab"]
draft: false
categories: ["Home-Lab Infrastructure"]
review_passes: 3
---

# Home-Lab NAS Backup Blueprint: Automated rsync, ZFS Snapshots & Checksum Restore Verification

> *Educational checklists only — not legal or compliance advice.*

Home-lab backups fail in one of two places: the copy never runs, or the copy runs and nobody has ever restored from it. This guide builds both halves on three primary tools -- rsync for file-level mirroring, ZFS for atomic snapshots and checksummed streams, and rclone for encrypted offsite copies -- and ends with a restore drill you can actually run. Every host and IP below is generic: `nas.example.com` stands in for `192.0.2.10` throughout these examples.

## Sources (primary, public)

| Source | Exact URL | Accessed |
|---|---|---|
| rsync reference (man page on the official Samba download site) | https://download.samba.org/pub/rsync/rsync.html | 2026-12-16 |
| OpenZFS `zfs` man pages (`zfs-snapshot`, `zfs-send`, `zfs-receive` under `man/man8` of openzfs/zfs) | https://github.com/openzfs/zfs/tree/master/man/man8 | 2026-12-16 |
| OpenZFS `zpool-scrub(8)` man page (normal scrub examines all pool data & verifies each block's checksum) | https://github.com/openzfs/zfs/blob/master/man/man8/zpool-scrub.8 | 2026-12-16 |
| OpenZFS `zpool-status(8)` man page (detailed pool/device health status & scrub progress) | https://github.com/openzfs/zfs/blob/master/man/man8/zpool-status.8 | 2026-12-16 |
| rclone `sync` command docs | https://rclone.org/commands/rclone_sync/ | 2026-12-16 |
| rclone `copy` command docs | https://rclone.org/commands/rclone_copy/ | 2026-12-16 |
| rclone `crypt` remote docs | https://rclone.org/crypt/ | 2026-12-16 |

## Quick Copy-Paste Summary / Deliverable

Dry-run-first. Every command below has a no-changes trial variant; run it before the real one.

| Layer | Command | What it does | Source |
|---|---|---|---|
| rsync trial | `rsync -a -n --delete --link-dest=/backup/last /srv/data/ /backup/2026-12-16/` | Performs a trial run with no changes made | rsync man page |
| rsync real | `rsync -a --delete --link-dest=/backup/last /srv/data/ /backup/2026-12-16/` | Archive mode (-rlptgoD), deletes extraneous dest files, hardlinks unchanged files against /backup/last | rsync man page |
| rsync extras | `rsync -a -A -X -H --delete --link-dest=/backup/last /srv/data/ /backup/2026-12-16/` | Optional extras when the source uses them: ACLs (`-A`, implies `--perms`), extended attributes (`-X`), and hard links (`-H`, detected only between files inside the transfer); plain `-a` is `-rlptgoD` and excludes them per the rsync man page | rsync man page |
| ZFS snapshot | `zfs snapshot tank/data@pre-backup` | Creates an atomic, consistent point-in-time image of the dataset | zfs-snapshot(8) |
| ZFS full stream | `zfs send tank/data@pre-backup \| zfs receive backup/data@pre-backup` | Generates a backup stream and receives it as a snapshot on the target | zfs-send(8), zfs-receive(8) |
| ZFS incremental | `zfs send -i tank/data@pre-backup tank/data@nightly \| zfs receive backup/data@nightly` | Incremental stream from the incremental source to the incremental target | zfs-send(8) |
| ZFS scrub | `zpool scrub tank` | Examines all data in the pool and verifies each block's checksum (`zpool-scrub(8)`). Caveat: scrub checks checksums when it runs -- a disk degrading between scrubs is not caught by scrub alone, so check `zpool status` (`zpool-status(8)`) for ongoing pool/device health | zpool-scrub(8), zpool-status(8) |
| rclone sync trial | `rclone sync /backup crypt:offsite/backup --dry-run` | Shows what would change before any data loss | rclone sync docs |
| rclone sync real | `rclone sync /backup crypt:offsite/backup` | Makes source and dest identical, modifying destination only | rclone sync docs |
| rclone copy | `rclone copy /backup crypt:offsite/backup` | Copies files, skipping identical ones, without deleting from dest | rclone copy docs |

## Exact Configuration / Step-by-Step Walkthrough

**Step 1 -- Name the layout once.** Source pool `tank` with dataset `tank/data`, served by the NAS at `nas.example.com` (`192.0.2.10` in these examples). The offsite target is an rclone `crypt` remote named `crypt:offsite`.

**Step 2 -- Snapshot before anything touches the data.**

```
zfs snapshot tank/data@pre-backup
```

Snapshots are created atomically: a consistent image of the dataset at a specific point in time, including all modifications completed before that point (zfs-snapshot(8)). Recursive snapshots with `-r` are all created at the same instant, so parent and child datasets stay consistent with each other.

**Step 3 -- Replicate with send/receive.**

```
zfs send tank/data@pre-backup | zfs receive backup/data@pre-backup
zfs send -i tank/data@pre-backup tank/data@nightly | zfs receive backup/data@nightly
```

`zfs send` generates a backup stream of the dataset; `-i` generates an incremental stream from the incremental source to the incremental target, so only what changed between the two snapshots travels (zfs-send(8)). `zfs receive` creates the snapshot from the backup stream on the receiving side (zfs-receive(8)).

**Step 4 -- Mirror files with rsync and link-dest.**

```
rsync -a -n --delete --link-dest=/backup/last /srv/data/ /backup/2026-12-16/      # trial
rsync -a --delete --link-dest=/backup/last /srv/data/ /backup/2026-12-16/         # real
rsync -a -A -X -H --delete --link-dest=/backup/last /srv/data/ /backup/2026-12-16/  # real, with ACLs, xattrs and hard links
```

`-a` is archive mode (`-rlptgoD`); `--delete` removes extraneous files from the destination directories; `--link-dest=DIR` hardlinks files in DIR when unchanged, so each dated copy costs only the delta (rsync man page). Plain `-a` does not carry ACLs, extended attributes, or hard links: per the rsync man page, `-a` is `-rlptgoD` with no `-A`, `-X`, `-U`, `-N`, `-H`. Add `-A` (ACLs, which implies `--perms`), `-X` (extended attributes), and `-H` (hard links — preserved only between files inside the transfer) when your source dataset uses them.

**Step 5 -- Push offsite through the crypt remote.**

```
rclone config   # create a crypt remote: pick a password and a different salt; enable filename encryption
rclone sync /backup crypt:offsite/backup --dry-run
rclone sync /backup crypt:offsite/backup
```

A crypt remote encrypts and decrypts another remote: it wraps any backend and realizes client-side encryption (rclone crypt docs). With filename encryption on, underlying names get `.bin` extensions, which prevents the cloud provider attempting to interpret file content (rclone crypt docs).

**Step 6 -- Scrub to verify checksums.**

```
zpool scrub tank
zpool status tank
```

A normal scrub examines all data in the specified pools and verifies each block's checksum (`zpool-scrub(8)`); `zpool status` displays detailed pool and device health plus active scrub progress (`zpool-status(8)`). Schedule scrubs off-peak and read `zpool status` routinely between runs.

## Restore-Drill Verification

| Drill | Command | What success looks like | Source |
|---|---|---|---|
| Restore a snapshot to a scratch dataset | `zfs send tank/data@pre-backup \| zfs receive tank/verify@pre-backup` | Receive completes without error; `zfs list tank/verify` shows the restored dataset | zfs-receive(8) |
| Incremental restore | `zfs send -i tank/data@pre-backup tank/data@nightly \| zfs receive tank/verify@nightly` | Only the delta between the two snapshots is transferred | zfs-send(8) |
| Checksum sweep | `zpool scrub tank` | `zpool status tank` shows the scrub completed with no checksum errors reported | zpool-scrub(8) |
| rsync trial diff | `rsync -a -n --delete /backup/2026-12-16/ /restore-test/` | The trial run lists exactly what would change, with no changes made | rsync man page |
| Offsite diff before any delete | `rclone sync /backup crypt:offsite/backup --dry-run` | Dry-run output shows what would change, including deletions, before the real run | rclone sync docs |

Time the drill. A backup you have never restored is a hypothesis, not a backup.

## Common Failure Modes & Practical Fixes

| Failure mode | Practical fix | Source |
|---|---|---|
| `--delete` wipes a directory you forgot existed | Run with `-n` first and read the trial output before the real run | rsync man page |
| Incremental send fails because the incremental source snapshot is gone | Keep the source snapshot around; `-i` assumes the source comes from the same filesystem as the target | zfs-send(8) |
| Scrub stays pending forever | Schedule `zpool scrub` off-peak and check `zpool status` after each run | zpool-scrub(8) |
| Cloud provider mangles or interprets filenames | Turn on filename encryption in the crypt remote; `.bin` extensions stop the provider from interpreting content | rclone crypt docs |
| `sync` deletes more than expected | Test first with `--dry-run` or the `--interactive` / `i` flag | rclone sync docs |
| You want copies without deletions | Use `rclone copy` instead of `sync`; copy never deletes from the destination | rclone copy docs |

## Downloadable Kit / Next Steps

- Copy the Quick Copy-Paste table into a cron entry or systemd timer; keep the `-n` trial variant in the same script and log its output.
- Rename `tank`, `backup`, and `crypt:offsite` to your pool/remote names; keep the drill table as a quarterly checklist.
- Pair this with a patching cadence and an MFA baseline so the NAS itself stays updated -- our small-team security baseline checklist covers that side.

*Published by AllieCat Productions (online digital publishing & tools).*
