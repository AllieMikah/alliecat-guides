---
title: "rsync Over SSH Backup Cookbook: Safe Dry-Runs, Excludes, --delete Guards & --link-dest Snapshots"
date: "2026-12-17"
lane: "15"
slug: "rsync-ssh-incremental-backups-dry-run-excludes-guide"
author: "AllieCat Productions"
description: "Copy-paste rsync over SSH backup cookbook: dry-run mirrors with itemized changes, exclude-from lists, max-delete guards, link-dest snapshots."
tags: ["rsync", "ssh", "backups", "linux", "homelab"]
draft: false
categories: ["Home-Lab Infrastructure"]
review_passes: 3
---

# rsync Over SSH Backup Cookbook: Safe Dry-Runs, Excludes, --delete Guards & --link-dest Snapshots

rsync over SSH is the backbone of a homelab backup routine: it copies only what changed, it can show you exactly what it is about to do before it does anything, and it keeps unchanged files hard-linked between snapshots so ten nightly backups cost roughly one backup's disk space. Everything below comes from four primary sources, all fetched on 2026-12-17: the official rsync manual (rsync.1), the rsync documentation index, and the two OpenSSH manuals (ssh.1 and ssh_config.5). Quoted behavior is what the manuals say; habits that go beyond the manuals are labeled as practical homelab convention.

## Quick Copy-Paste Summary / Deliverable

### Block 1 - Safe dry-run mirror (see every change before rsync touches anything)

```bash
rsync -a -n -i --delete /srv/data/ backupuser@backup-host.example:/srv/backups/live/
```

The manual defines each piece: `-a` is "archive mode is -rlptgoD (no -A,-X,-U,-N,-H)", `-n`/`--dry-run` will "perform a trial run with no changes made", and `-i`/`--itemize-changes` will "output a change-summary for all updates". Run this first on any new mirror: the itemized output tells you exactly which files would be created, updated, or deleted, and nothing is touched until you drop the `-n`.

Reading those codes: rsync.1 says the `%i` escape "has a cryptic output that is 11 letters long" in the general format `YXcstpoguax` - Y is the update type, X is the file type, and the remaining letters are per-attribute flags. Four codes cover most dry-run output: `<f+++++++++` is a new file being sent to the remote host (pushing, as in Block 1; pulling from a remote shows `>` for "a file is being transferred to the local host (received)", `f` = file, `+` = "the file is newly created"); `*deleting` is an item about to be removed (`*` = "the rest of the itemized-output area contains a message"); `<f.st......` (or `>f.st......` on a pull) is an existing file whose size (`s`) and modification time (`t`) differ, with `.` meaning "the attribute is unchanged"; and a line starting `cd` marks a locally created directory (`c` = "a local change/creation is occurring for the item (such as the creation of a directory or the changing of a symlink, etc.)", `d` = directory). So "created, updated, or deleted" maps to `+` for new files, attribute letters for updates, and `*deleting` for removals.

### Block 2 - Live mirror with excludes and a delete guard

```bash
rsync -a -i --delete --max-delete=500 --exclude-from=/srv/backups/exclude.txt --partial /srv/data/ backupuser@backup-host.example:/srv/backups/live/
```

`--delete` will "delete extraneous files from dest directories", and `--max-delete=NUM` means "don't delete more than NUM files" - if a path is wrong or a mount is missing, the guard stops rsync from wiping the whole destination in one pass. rsync.1 also documents a warn-only mode: "You may specify --max-delete=0 to be warned about any extraneous files in the destination without removing any of them" - handy for an audit pass that must not delete anything. One version caveat from the manual: "a client rsync older than 3.0.0 (March 2008) treats --max-delete=0 as unlimited, so use --max-delete=-1 if the command might be run by such an old rsync" (a 3.0.0-or-newer client protects an older remote by forwarding the option as --max-delete=-1). `--exclude-from=FILE` will "read exclude patterns from FILE"; a typical exclude.txt (practical homelab convention, not an rsync requirement) looks like:

```
.tmp/
lost+found/
node_modules/
```

`--partial` will "keep partially transferred files", so an interrupted transfer resumes instead of restarting from zero. Add `--bwlimit=RATE` ("limit socket I/O bandwidth") when a backup would otherwise saturate the link during the day.

### Block 3 - Nightly snapshot script with --link-dest

```bash
#!/bin/sh
# nightly snapshot: unchanged files are hard-linked to the previous snapshot
ssh backupuser@backup-host.example 'mkdir -p /srv/backups/snapshots'
TS=$(date +%Y-%m-%d_%H%M)
PREV=$(ssh backupuser@backup-host.example 'find /srv/backups/snapshots -mindepth 1 -maxdepth 1 -type d -exec basename {} \; | sort | tail -1')
if [ -n "$PREV" ]; then
  rsync -a -i --link-dest="/srv/backups/snapshots/$PREV" /srv/data/ backupuser@backup-host.example:/srv/backups/snapshots/$TS/
else
  rsync -a -i /srv/data/ backupuser@backup-host.example:/srv/backups/snapshots/$TS/
fi
```

`--link-dest=DIR` will "hardlink to files in DIR when unchanged": every file that did not change since the previous snapshot becomes a second name for the same disk blocks, so each nightly costs only the delta. The `if [ -n "$PREV" ]` guard covers the first run: on an empty snapshots directory there is no previous snapshot to link against, so the first nightly is a plain full copy and every nightly after it costs only the delta - that first-run-full-copy-then-delta shape is a practical homelab convention, not an rsync.1 requirement. Unlike the live-mirror blocks above, each snapshot lands in a fresh timestamped directory, so Block 3 intentionally runs without `--delete`. One documented trap: "If DIR is a relative path, it is relative to the destination directory" - so write absolute paths (as above) or your hard links land somewhere you did not intend.

### SSH host alias via ~/.ssh/config

```
Host backup
    HostName backup-host.example
    User backupuser
    Port 22
    IdentityFile ~/.ssh/id_backup
```

With that alias in place, every command above shortens to `backup:/srv/backups/live/`. The ssh_config.5 manual defines the keyword: "Host - Restricts the following declarations (up to the next Host or Match keyword) to be only for those hosts that match one of the patterns given after the keyword". The ssh.1 manual adds that `-F` "Specifies an alternative per-user configuration file" when you need a config that is not the default one. rsync itself is not limited to ssh: rsync.1 says you "can use any transparent remote shell, including ssh or rsh", selected with `-e`/`--rsh=COMMAND`.

## Flag Reference Table

| Flag | Documented behavior (rsync.1, accessed 2026-12-17) | Used in |
|---|---|---|
| `-a` / `--archive` | "archive mode is -rlptgoD (no -A,-X,-U,-N,-H)" | Blocks 1-3 |
| trailing `/` on source | "A trailing slash on the source changes this behavior to avoid creating an additional directory level at the destination" | Blocks 1-3 |
| `-n` / `--dry-run` | "perform a trial run with no changes made" | Block 1 |
| `-i` / `--itemize-changes` | "output a change-summary for all updates" | Blocks 1-3 |
| `--delete` | "delete extraneous files from dest directories" | Blocks 1-2 |
| `--max-delete=NUM` | "don't delete more than NUM files" | Block 2 |
| `--exclude-from=FILE` | "read exclude patterns from FILE" | Block 2 |
| `-e` / `--rsh=COMMAND` | "can use any transparent remote shell, including ssh or rsh" | SSH alias section |
| `--link-dest=DIR` | "hardlink to files in DIR when unchanged"; relative DIR is "relative to the destination directory" | Block 3 |
| `--partial` | "keep partially transferred files" | Block 2 |
| `--bwlimit=RATE` | "limit socket I/O bandwidth" | optional throttle |

OpenSSH side (accessed 2026-12-17): ssh_config.5 defines the `Host` keyword block above; ssh.1 documents `-F` for an alternative per-user configuration file.

## Documented Behavior vs Practical Homelab Convention

Documented by the manuals (quotes above): the archive shorthand, trailing-slash semantics, dry-run and itemize output, delete guards, exclude files, remote shell selection, link-dest hard-linking, partial files, and bandwidth limiting.

Practical homelab convention, not an rsync requirement: running the dry-run first as a reflex; keeping exclude.txt next to the backup scripts; picking 500 as a `--max-delete` value (a guess that fits a typical photo/document tree - adjust to your scale); scheduling the nightly block with cron or a systemd timer; treating the previous snapshot as the `--link-dest` reference so retention is just "keep the last N timestamped directories".

## Common Failure Modes & Practical Fixes

| Failure mode | Why it happens | Practical fix | Source |
|---|---|---|---|
| A nested `data/data/` folder appears at the destination | the source was written without a trailing slash, so rsync copies the directory itself into the destination instead of its contents | write the source as `/srv/data/` with the trailing slash | This guide |
| `--delete` wipes the destination when the source is wrong or unmounted | every file at the destination looks extraneous against an empty or missing source | run the `-n -i` dry-run first and confirm the source path and mount before dropping `-n`; keep `--max-delete=NUM` as a guard | This guide |
| `--link-dest` hard links land in the wrong place | a relative DIR resolves from the destination directory, not from your working directory | use an absolute path for DIR, e.g. `/srv/backups/snapshots/<prev>` | This guide |
| SSH port or key mismatch stalls the backup mid-run | ssh defaults do not match the backup host's port or key setup | define a `Host` alias block in `~/.ssh/config` (HostName, User, Port, IdentityFile), or point ssh at an alternate config with `-F` | This guide |

## Sources (all accessed 2026-12-17)

- rsync.1 official manual: https://download.samba.org/pub/rsync/rsync.1
- rsync documentation index: https://rsync.samba.org/documentation.html
- ssh.1 OpenSSH manual: https://man.openbsd.org/ssh.1
- ssh_config.5 OpenSSH manual: https://man.openbsd.org/ssh_config.5

*Published by AllieCat Productions (online digital publishing & tools).*
