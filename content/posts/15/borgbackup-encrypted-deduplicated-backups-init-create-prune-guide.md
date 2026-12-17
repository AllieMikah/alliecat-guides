---
title: "BorgBackup Encrypted Deduplicated Backups Guide: init, create, prune & Safe Restore Drills"
date: "2026-12-17"
lane: "15"
slug: "borgbackup-encrypted-deduplicated-backups-init-create-prune-guide"
author: "AllieCat Productions"
description: "BorgBackup guide: init with repokey or keyfile, create with stats and compression, prune retention with dry-run, compact, and safe restore drills."
tags: ["borgbackup", "backup", "encryption", "deduplication", "linux"]
draft: false
categories: ["Home-Lab Infrastructure"]
review_passes: 3
---

# BorgBackup Encrypted Deduplicated Backups Guide: init, create, prune & Safe Restore Drills

BorgBackup ("borg") gives you encrypted, deduplicated, compressed backup archives with a small command set. This guide walks the whole loop -- `init`, `create`, `prune`, `compact`, `extract` -- using the current stable documentation (Borg 1.4.5). All paths below are generic: swap in your own repo path, source paths, and host.

## Quick Copy-Paste Summary

```bash
# 1) Initialize an encrypted repository (local or remote)
borg init --encryption=repokey /mnt/backup/repo
borg init --encryption=repokey backup@backup.example.com:/srv/borg/repo

# 2) Create an archive with stats, progress, and compression
borg create --stats --progress --compression zstd,10 \
  /mnt/backup/repo::archive-2026-12-17 ~/projects

# 3) Prune with a retention policy (dry-run first, then for real)
borg prune --keep-daily 7 --keep-weekly 4 --keep-monthly 6 --list --dry-run /mnt/backup/repo
borg prune --keep-daily 7 --keep-weekly 4 --keep-monthly 6 /mnt/backup/repo

# 4) Reclaim disk space after pruning
borg compact /mnt/backup/repo

# 5) Inspect, then restore (full archive or a subset; swap home/user/projects for your own stored path)
mkdir -p /tmp/restore-test && cd /tmp/restore-test
borg extract --dry-run --list /mnt/backup/repo::archive-2026-12-17 home/user/projects
borg extract /mnt/backup/repo::archive-2026-12-17 etc/ssh
```

## Exact Configuration / Step-by-Step Walkthrough

### Step 1 -- `borg init`: repokey vs keyfile

The init docs describe the key storage split directly:

> Store the encrypted Borg key inside the repository directory (with repokey and repokey-blake2 modes; with keyfile and keyfile-blake2 modes the Borg key is stored in your home directory instead, see below)

> About modes with encryption: With repokey and repokey-blake2 modes the key is stored with the repo and encrypted with your passphrase.

The docs give a rule of thumb:

> As a general rule of thumb, use repokey with a strong passphrase: borg init --encryption repokey /path/to/repo

> However, note that you can't really do anything wrong if you choose repokey with a strong passphrase.

Practical decision table (conventions, labeled as practical convention -- the docs list trade-offs but do not mandate a choice):

| Situation | Mode the docs point to | Why |
|---|---|---|
| Default, passphrase you will remember | repokey (or repokey-blake2 on newer hardware) | Key lives inside the repo, encrypted with your passphrase |
| No passphrase wanted | keyfile (or keyfile-blake2) with an empty passphrase | "If you just don't want to choose a passphrase, use keyfile or keyfile-blake2 modes with an empty passphrase." |
| Passphrase would sit on the backed-up system's own disk | keyfile | "If you're thinking about storing the passphrase on the disk of the system you're backing up, consider using the keyfile method instead." |
| Disk/filesystem already encrypted independently | repokey or repokey-blake2 with empty passphrase | "when independently encrypting your repository disk or filesystem, you can think about using repokey or repokey-blake2 modes with an empty passphrase." |
| Might add a passphrase later | repokey over authenticated | "choosing repokey over authenticated mode has the advantage of allowing you to add a passphrase later using borg key change-passphrase" |

Commands:

```bash
# Local repo, key stored inside the repo, protected by a passphrase
borg init --encryption=repokey /mnt/backup/repo

# Local repo, key stored as a file in your home directory
borg init --encryption=keyfile /mnt/backup/repo

# Remote repo over SSH (practical convention: the remote path must exist and SSH must work)
borg init --encryption=repokey backup@backup.example.com:/srv/borg/repo
```

Export the key so the repo survives even if the repo directory itself is lost:

> See borg key export to create a backup of your key (e.g., by printing it on paper).

> Creating an offsite backup of your Borg key (e.g., by printing it on paper) is recommended, see borg key export .

```bash
borg key export /mnt/backup/repo key-backup-2026-12-17.txt
```

Practical convention: store the exported key offline (print it, or keep it on a different device) so a dead repo directory is not a dead backup.

### Step 2 -- `borg create`: encrypted, deduplicated archives

Documented flags for this step:

> --stats print statistics for the created archive

> --progress option shows (from left to right) Original, Compressed and Deduplicated (O, C and D, respectively), then the number of files (N) processed so far, followed by the currently processed path.

> --compression COMPRESSION select compression algorithm, see the output of the "borg help compression" command for details.

> --exclude PATTERN exclude paths matching PATTERN

> --exclude-from EXCLUDEFILE read exclude patterns from EXCLUDEFILE, one per line

Deduplication happens automatically at the repository level -- the docs describe archives as being built from the repository's deduplicated storage, and `--progress` reports Original, Compressed and Deduplicated sizes separately. Which compression algorithm and level you pick is a choice; the documented entry point is `borg help compression`:

```bash
# See which compression algorithms/levels your build accepts
borg help compression

# Create a compressed, deduplicated archive with stats and progress
borg create --stats --progress --compression zstd,10 \
  /mnt/backup/repo::archive-2026-12-17 ~/projects

# Same, but exclude caches and a list of patterns from a file
borg create --stats --progress --compression zstd,10 \
  --exclude '*.cache' --exclude-from ~/projects/backup-excludes.txt \
  /mnt/backup/repo::archive-2026-12-17 ~/projects
```

Practical convention: name archives with the date (`archive-YYYY-MM-DD`) so prune's retention rules stay readable, and keep exclude lists in version control.

### Step 3 -- `borg prune`: retention, dry-run, and compact

Documented retention flags:

> --keep-daily number of daily archives to keep

> --keep-weekly number of weekly archives to keep

> --keep-monthly number of monthly archives to keep

> --dry-run do not change repository

> --list output verbose list of archives it keeps/prunes

> --keep-within INTERVAL keep all archives within this time interval

The core behavior, verbatim from the prune docs:

> The prune command prunes a repository by deleting all archives not matching any of the specified retention options.

> Important: Repository disk space is not freed until you run borg compact .

So on Borg 1.4.x, pruning marks archives as deleted but the repository disk space is NOT reclaimed until you run `borg compact`. Run it after every prune:

```bash
# Preview the retention policy (nothing changes)
borg prune --keep-daily 7 --keep-weekly 4 --keep-monthly 6 --list --dry-run /mnt/backup/repo

# Apply it for real
borg prune --keep-daily 7 --keep-weekly 4 --keep-monthly 6 /mnt/backup/repo

# Reclaim the disk space
borg compact /mnt/backup/repo
```

The docs note this retention style is commonly referred to as GFS (Grandfather-father-son) rotation. Combining `--keep-daily`, `--keep-weekly`, and `--keep-monthly` gives you recent daily archives plus older weekly/monthly snapshots.

### Step 4 -- `borg extract`: full and partial restores

Documented behavior:

> This command extracts the contents of an archive. By default, the entire archive is extracted, but a subset of files and directories can be selected by passing a list of PATH arguments.

> The default interpretation for the paths to extract is pp: which is a literal path-prefix match. If you want to use e.g. a wildcard, you must select a different pattern style such as sh: or fm: .

> --dry-run do not actually change any files

> --list output verbose list of items (files, dirs, ...)

> By using --dry-run , you can do all extraction steps except actually writing the output data: reading metadata and data chunks from the repository, checking the hash/HMAC, decrypting, and decompressing.

> Note Currently, extract always writes into the current working directory ("."), so make sure you cd to the right place before calling borg extract .

Archived paths never carry a leading slash -- from the pattern docs (`borg help patterns`, which the extract docs point to for pattern details):

> Be careful, your patterns must match the archived paths: Archived paths never start with a leading slash ('/'), nor with '.', nor with '..'. When you back up absolute paths like /home/user , the archived paths start with home/user .

So after `borg create ... ~/projects` (which shell-expands to `/home/user/projects` for a user named `user`), the archive stores paths starting with your real home path without the leading slash (for example `home/user/projects`). Swap `home/user/projects` below for your own archived path (practical convention: run `borg list /mnt/backup/repo::archive-2026-12-17` if you are unsure of the stored prefix). Pass that relative archive path to `borg extract`: the `pp:` style strips any leading path separator from the pattern too, so an absolute pattern like `/home/user/projects` matches on the same machine, but avoid `~` on cross-machine or rescue restores where `~` expands to a different user's home directory:

```bash
# Dry-run: see what would be restored without touching any files
# (--list prints the item list; --dry-run alone verifies the archive silently)
borg extract --dry-run --list /mnt/backup/repo::archive-2026-12-17 home/user/projects

# Restore one subtree (path-prefix match, pp: default)
borg extract /mnt/backup/repo::archive-2026-12-17 etc/ssh

# Restore with a wildcard pattern (sh: style)
borg extract /mnt/backup/repo::archive-2026-12-17 'sh:srv/app/src/*.c'
```

### Step 5 -- Restore drill (practical convention)

A backup you never restore is a hypothesis, not a backup. Run this drill after every monthly prune:

1. Create a scratch directory and cd into it -- `borg extract` always writes into the current working directory, so set the landing zone first: `mkdir -p /tmp/restore-test && cd /tmp/restore-test`.
2. `borg extract --dry-run --list /mnt/backup/repo::archive-2026-12-17 home/user/projects` (swapping `home/user/projects` for your own stored home path) -- confirm the archive lists what you expect (`--list` prints the item list; `--dry-run` alone verifies the archive silently).
3. Restore one real subtree: `borg extract /mnt/backup/repo::archive-2026-12-17 etc/ssh` -- it lands under `/tmp/restore-test` because you cd'd there in step 1.
4. Diff the restored files against the live ones (`diff -r /tmp/restore-test/etc/ssh /etc/ssh` is a practical convention).
5. Run `borg compact /mnt/backup/repo` and check `df -h /mnt/backup` -- confirm the disk space actually came back.

## Command Reference Table

| Command | Documented flags | What it does |
|---|---|---|
| `borg init` | `--encryption=repokey`, `--encryption=keyfile`, `repokey-blake2`, `keyfile-blake2` | Creates the repository and chooses where the encryption key lives (inside the repo vs a key file) |
| `borg key export` | repo path, output file | Creates a backup of the repository key, e.g. stored or printed offline |
| `borg create` | `--stats`, `--quick-stats`, `--progress`, `--compression`, `--exclude`, `--exclude-from`, `--list` | Creates an archive of the given paths with compression and deduplication |
| `borg prune` | `--keep-daily`, `--keep-weekly`, `--keep-monthly`, `--keep-within`, `--dry-run`, `--list`, `--stats` | Deletes archives not matching the retention options |
| `borg compact` | repo path | Reclaims repository disk space after archives are pruned |
| `borg extract` | `--dry-run`, `--list`, PATH arguments, `pp:`/`sh:`/`fm:` pattern styles | Extracts the whole archive or a selected subset of paths |

## Common Failure Modes & Practical Fixes

Every row separates documented behavior (what the Borg 1.4.5 `/stable/` docs state) from practical convention (what this guide recommends on top of it). The `Source` column names the page each documented behavior comes from.

| Failure mode | Documented behavior (Borg 1.4.5 docs) | Practical convention (guide recommendation) | Source |
|---|---|---|---|
| Lost passphrase or key -> repo unreachable | "However, note that you can't really do anything wrong if you choose repokey with a strong passphrase." With repokey you can add a passphrase later: "choosing repokey over authenticated mode has the advantage of allowing you to add a passphrase later using borg key change-passphrase" | Export the key (`borg key export`) and keep a copy offline, including by printing it on paper | init.html |
| Prune ran but disk space did not come back | "Important: Repository disk space is not freed until you run borg compact ." | Run `borg compact /mnt/backup/repo` after every prune | prune.html |
| keyfile mode surprises | With keyfile modes the Borg key is stored in your home directory instead of the repo; keyfile modes "allow for 'passphrase and having-the-key' security when using a strong passphrase, but can also be used with an empty passphrase" | Back up that key file separately, or pick repokey if you want the key to travel with the repo | init.html |
| Restore pulls the wrong subset | Extract path arguments default to `pp:` ("The default interpretation for the paths to extract is pp: which is a literal path-prefix match."); wildcards need `sh:` or `fm:` styles; "Currently, extract always writes into the current working directory" | Dry-run with `--list` first, then adjust the pattern style; cd to a scratch directory before extracting | extract.html |
| Corrupted archives block pruning | "--force force pruning of corrupted archives, use --force --force in case --force does not work." | Run prune with the documented force options, then `borg compact` | prune.html |
| Remote repo init fails silently in scripts | (no documented behavior -- this row is convention-only) | Remote repos (`backup@backup.example.com:/srv/borg/repo`) depend on SSH access and an existing remote path; test the connection before wiring the repo into cron | convention |

## Sources

- BorgBackup init usage docs -- https://borgbackup.readthedocs.io/en/stable/usage/init.html (accessed 2026-12-17)
- BorgBackup create usage docs -- https://borgbackup.readthedocs.io/en/stable/usage/create.html (accessed 2026-12-17)
- BorgBackup prune usage docs -- https://borgbackup.readthedocs.io/en/stable/usage/prune.html (accessed 2026-12-17)
- BorgBackup extract usage docs -- https://borgbackup.readthedocs.io/en/stable/usage/extract.html (accessed 2026-12-17)
- BorgBackup help docs (pattern styles incl. `borg help patterns`) -- https://borgbackup.readthedocs.io/en/stable/usage/help.html (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
