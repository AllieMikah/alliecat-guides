---
title: "Restic Encrypted Deduplicated Backups Guide (Backup, Excludes, Forget/Prune & Safe Restore Drills)"
date: "2026-12-17"
lane: "15"
slug: "restic-encrypted-backups-forget-prune-restore-guide"
author: "AllieCat Productions"
description: "Set up restic encrypted deduplicated backups: exclude patterns, one-file-system, keep-* retention policies, forget plus prune, and restore drills."
tags: ["restic", "backup", "deduplication", "retention-policy", "restore-drill", "homelab"]
draft: false
categories: ["Home-Lab Infrastructure"]
review_passes: 3
---

# Restic Encrypted Deduplicated Backups Guide (Backup, Excludes, Forget/Prune & Safe Restore Drills)

Restic stores the contents of directories as snapshots in a repository, and every snapshot is encrypted before it is written. Deduplication comes from change detection against a parent snapshot: on each run restic compares the current files against the previous snapshot and only stores what is new or changed. This guide walks the full documented pipeline - backup with exclude patterns, retention policies via forget, space reclamation via prune, and safe restore drills - using the generic paths from the official examples (`/srv/restic-repo`, `/home/user/work`, `/tmp/restore`) throughout.

Assumption (practical convention, labelled as such): the repository already exists at `/srv/restic-repo` and you have it configured with a password; every official example in the sources below starts from a prepared repository at that path.

## Quick Copy-Paste Summary / Deliverable

First backup with excludes and a tag:

```bash
restic -r /srv/restic-repo --verbose backup /home/user/work --exclude /home/user/work/node_modules --exclude-caches --tag nightly
```

Dry-run a retention policy before touching anything:

```bash
restic -r /srv/restic-repo forget --keep-last 7 --keep-daily 14 --keep-weekly 8 --keep-monthly 12 --keep-yearly 3 --dry-run
```

Apply the same policy and reclaim the space in one step:

```bash
restic -r /srv/restic-repo forget --keep-last 7 --keep-daily 14 --keep-weekly 8 --keep-monthly 12 --keep-yearly 3 --prune
```

Restore drills - latest snapshot to a staging target, then a subfolder restore:

```bash
restic -r /srv/restic-repo restore latest --target /tmp/restore
restic -r /srv/restic-repo restore latest:/home/user/work --target /tmp/restore --include /foo
```

Restore with deletion of files absent from the snapshot (dry-run first, per the docs):

```bash
restic -r /srv/restic-repo restore 79766175:/home/user/work --target /tmp/restore --include /foo --delete --dry-run -vv
restic -r /srv/restic-repo restore 79766175:/home/user/work --target /tmp/restore --include /foo --delete
```

Pipe a database dump straight into the repository, or dump one back out:

```bash
restic -r /srv/restic-repo backup --stdin-filename production.sql --stdin-from-command -- mysqldump --host example.com mydb
restic -r /srv/restic-repo dump latest production.sql | mysql
```

## Exact Configuration / Step-by-Step Walkthrough

### Step 1: Run the first backup and read the output

The official example command is:

```bash
restic -r /srv/restic-repo --verbose backup ~/work
```

The documented console output shows the scan and save phases:

```text
enter password for repository:
repository a14e5863 opened (version 2, compression level auto)
start scan on [/home/user/work]
start backup on [/home/user/work]
scan finished in 1.837s: 5307 files, 1.720 GiB
Files:        5307 new,     0 changed,     0 unmodified
Dirs:         1867 new,     0 changed,     0 unmodified
Added to the repository: 1.200 GiB (1.103 GiB stored)
processed 5307 files, 1.720 GiB in 0:12
snapshot 40dc1520 saved
```

Verbosity is a real dial, not a cosmetic flag. Per the docs: "If you don't pass the `--verbose` option, restic will print less data. You'll still get a nice live status display." And: "If you're interested in what restic does, pass `--verbose` twice (or `--verbose=2`) to display detailed information about each file and directory restic encounters."

### Step 2: Understand parent-snapshot deduplication

"The previous backup snapshot, called 'parent' snapshot in restic terminology" is what every subsequent backup is compared against. Each item in a new snapshot is classified:

- `new`: the item did not exist in the parent snapshot.
- `unmodified`: the item is the same as in the parent snapshot.
- changed items existed in the parent snapshot but differ in content or metadata.

If there is no parent snapshot - for example on the first backup - everything is stored as new. You can override the automatic choice: it "is possible to manually specify a specific parent snapshot using the `--parent` option."

One documented gotcha about paths: "When switching between absolute and relative paths, the change detection in restic will not be able to detect unmodified files. This is because the change detection depends on the file path inside the snapshot."

### Step 3: Exclude what you do not want

The backup command documents this family of exclude options:

- `--exclude` Specify one or more times to exclude one or more items
- `--iexclude` Same as `--exclude` but ignores the case of paths
- `--exclude-caches` Specify once to exclude a folder's content if it contains the special CACHEDIR.TAG file, but keep `CACHEDIR.TAG`.
- `--exclude-file` Specify one or more times to exclude items listed in a given file
- `--iexclude-file` Same as `--exclude-file` but ignores cases like in `--iexclude`
- `--exclude-if-present foo` Specify one or more times to exclude a folder's content if it contains a file called `foo`
- `--exclude-larger-than size` Specify once to exclude files larger than the given size
- `--exclude-cloud-files` Specify once to exclude online-only cloud files (such as OneDrive Files On-Demand, iCloud drive), currently only supported on Windows and macOS

Documented example: "Using `--exclude '/home/user/repos/**/target'` will exclude all `target` directories at any depth."

Critical caveat, verbatim: "Excludes do not apply to backup sources that were explicitly passed to the `backup` command. That is `restic backup ~/work.txt` will always backup the file `~/work.txt` independent of any excludes." This only applies to the exact paths passed explicitly; content inside a directory you back up is still filtered by the given excludes.

### Step 4: Keep backups off other filesystems

"By specifying the option `--one-file-system` you can instruct restic to only backup files from the file systems the initially specified files or directories reside on. In other words, it will prevent restic from crossing filesystem boundaries and subvolumes when performing a backup." Internally, restic identifies a file's filesystem by the device ID returned by `lstat()`.

Example from the docs: backing up `/` with the option skips `/media/usb` (a different filesystem) and virtual filesystems like `/proc`. You can still name multiple filesystems explicitly - `restic -r /srv/restic-repo backup --one-file-system / /media/usb` backs up both `/` and `/media/usb` but still excludes `/sys` and `/proc`.

Platform note, verbatim: "`--one-file-system` is currently unsupported on Windows, and will cause the backup to immediately fail with an error."

### Step 5: Tag snapshots for later retention rules

"Snapshots can have one or more tags, short strings which add identifying information. Just specify the tags for a snapshot one by one with `--tag`:"

```bash
restic -r /srv/restic-repo backup --tag projectX --tag foo --tag bar ~/work
```

"The tags can later be used to keep (or forget) snapshots with the `forget` command. The command `tag` can be used to modify tags on an existing snapshot."

### Step 6: Feed command output into restic

Three documented stdin modes:

- `--stdin`: read the backup data directly from the piped input, e.g. `gzip bigfile.dat | restic -r /srv/restic-repo backup --stdin`.
- `--stdin-filename`: name the stored file, since "the default file name is `stdin`" otherwise, e.g. `restic -r /srv/restic-repo backup --stdin-filename production.sql --stdin-from-command -- mysqldump --host example.com mydb [...]`.
- `--stdin-from-command`: run the command and store its output, e.g. `restic -r /srv/restic-repo backup --stdin-from-command -- mysqldump --host example.com mydb [...]`.

Warning, verbatim: piping into `--stdin` "is discouraged as it will mask errors from the command, leading to corrupted backups." If you must use `--stdin`, the docs say to use the shell option `set -o pipefail` so a non-zero exit code anywhere in the pipe fails the whole chain, and to check the exit code and act accordingly.

### Step 7: Dry-run before every destructive step

Backup dry runs: "You can perform a backup in dry run mode to see what would happen without modifying the repository." The flag is `--dry-run`/`-n` - "Report what would be done, without writing to the repository" - and "Combined with `--verbose`, you can see a list of changes":

```bash
restic -r /srv/restic-repo backup ~/work --dry-run -vv | grep "added"
```

Forget dry runs: "You can always use the `--dry-run` option of the `forget` command, which instructs restic to not remove anything but instead just print what actions would be performed."

### Step 8: Build a retention policy with forget

"Removing snapshots manually is tedious and error-prone, therefore restic allows specifying a policy (one or more `--keep-*` options) for which snapshots to keep." The documented policy options:

- `--keep-last n` keep the `n` last (most recent) snapshots.
- `--keep-hourly n` for the last `n` hours which have one or more snapshots, keep only the most recent one for each hour.
- `--keep-daily n` for the last `n` days which have one or more snapshots, keep only the most recent one for each day.
- `--keep-weekly n` for the last `n` weeks which have one or more snapshots, keep only the most recent one for each week.
- `--keep-monthly n` for the last `n` months which have one or more snapshots, keep only the most recent one for each month.
- `--keep-yearly n` for the last `n` years which have one or more snapshots, keep only the most recent one for each year.
- `--keep-within duration` keep all snapshots having a timestamp within the specified duration of the latest snapshot, e.g. `2y5m7d3h`.
- `--keep-tag` keep snapshots that match at least one tag list; tags separated by commas mean AND within the list, and multiple `--keep-tag` arguments combine with OR. "Specifying `--keep-tag ''` will match untagged snapshots only."

There are matching duration variants: `--keep-within-hourly`, `--keep-within-daily`, `--keep-within-weekly`, `--keep-within-monthly`, `--keep-within-yearly`. Note that "`1w` is not a recognized duration" in the `--keep-within-*` family.

Calendar behaviour, verbatim: "All calendar related options (`--keep-{hourly,daily,...}`) work on natural time boundaries and *not* relative to when you run `forget`. Weeks are Monday 00:00 to Sunday 23:59, days 00:00 to 23:59, hours :00 to :59, etc. They also only count hours/days/weeks/etc which have one or more snapshots. A value of `unlimited` will be interpreted as 'forever', i.e. 'keep all'."

You can also restrict which snapshots the policy processes with `--host` (particular hostname) or `--tag` (tag lists; AND within a list, OR across repeated arguments). Example: `restic forget --tag foo --keep-last 1` removes all but the latest snapshot of all snapshots that have the tag `foo`.

### Step 9: Understand grouping - the default behaviour that surprises people

"When `forget` is run with a policy, restic first loads the list of all snapshots and groups them by their host name and paths. The grouping options can be set with `--group-by`, e.g. using `--group-by paths,tags` to instead group snapshots by paths and tags. The policy is then applied to each group of snapshots individually. This is a safety feature to prevent accidental removal of unrelated backup sets. To disable grouping and apply the policy to all snapshots regardless of their host, paths and tags, use `--group-by ''` (that is, an empty value to `--group-by`). Note that one would normally set the `--group-by` option for the `backup` command to the same value."

Practical consequence: if a machine's hostname or the backed-up paths change over time, each distinct host/path combination becomes its own group, and each group keeps its own set of snapshots under the policy. That is usually what you want per backup set, but it means "keep-last 3" can keep more than three snapshots overall if several groups exist.

### Step 10: Forget removes references; prune frees the space

The core distinction, verbatim: "For all remove operations, two commands need to be called in sequence: `forget` to remove snapshots, and `prune` to remove the remaining data that was referenced only by the removed snapshots. The latter can be automated with the `--prune` option of `forget`, which runs `prune` automatically if any snapshots were actually removed."

```bash
restic forget --keep-last 1 --prune
```

"Pruning snapshots can be a time-consuming process, depending on the number of snapshots and data to process. During a prune operation, the repository is locked and backups cannot be completed. Please plan your pruning so that there's time to complete it and it doesn't interfere with regular backup runs."

Documented prune controls:

- `--max-unused` limits the amount of unused data left in partly used packs; "The default value is 5%." Passing `unlimited` means no limit - restic leaves partially used data in place to minimize time and bandwidth, though metadata is still repacked.
- `--max-repack-size size` limits the total size of files to repack; handy "if you expect many files to be repack and fear to run low on storage," because "`prune` first stores all repacked files and deletes the obsolete files at the end."
- `--repack-cacheable-only` repacks only files that would be stored in the cache; "The default value is false."
- `--repack-smaller-than` repacks all packfiles below the given size, compacting packs that came from a repository with a smaller `--pack-size`.
- `--dry-run` only shows what prune would do; `--verbose` shows additional statistics; `--json` gives the statistics in JSON format.

### Step 11: Recover when a repository fills the disk

"In some cases when a repository has grown large enough to fill up all disk space or the allocated quota, then `prune` might fail to free space. `prune` works in such a way that a repository remains usable no matter at which point the command is interrupted. However, this also means that `prune` requires some scratch space to work."

The documented recovery path: run `prune --max-repack-size 0` to minimize scratch space (for restic versions before 0.13.0, `prune --max-repack-size 1` must be used), which works if several snapshots have been removed with `forget` first. If the command succeeds but space is still tight, remove a few more snapshots and run prune again. As a method of last resort, `prune --unsafe-recover-no-free-space SOME-ID` allows prune to work with little to no free space - but a failed prune run "can cause the repository to become temporarily unusable," in which case you may need to manually remove all files from the repository's `index/` folder and run `restic repair index` afterwards.

### Step 12: Restore drills

Restore the latest snapshot to a staging directory:

```bash
restic -r /srv/restic-repo restore latest --target /tmp/restore
```

"Use the word `latest` to restore the latest snapshot. You can also combine `latest` with the `--host` and `--path` filters to choose the latest snapshot for a specific host, path or both." Important nuance: "the `--path` option is only used to select the snapshot to restore, not to restrict the restore to a subset of files in the snapshot." So `restore latest --path /home/art --host luigi --target /tmp/restore` restores both `/home/art` and `/home/documents` into `/tmp/restore/home/...`.

Filter what gets restored: "Use either `--exclude` or `--include` to restrict the restore to a subset of files in the snapshot (the two are mutually exclusive)." Case-insensitive variants `--iexclude` and `--iinclude` exist, and there are `--include-file`, `--exclude-file`, `--iinclude-file` and `--iexclude-file` flags that read patterns from a file. Use `restic ls latest` or `restic find foo` to find the path to a file within the snapshot, and pass that path to `--include` verbatim.

Subfolder restore: "To only restore a specific subfolder, you can use the `<snapshot>:<subfolder>` syntax, where `snapshot` is the ID of a snapshot (or the string `latest`) and `subfolder` is a path within the snapshot tree as shown by `restic ls`." The subfolder syntax also affects `--include` and `--exclude`, "such that their arguments should be specified relative to `subfolder` (e.g. `/foo` instead of `/home/user/work/foo`)." Example: `restic -r /srv/restic-repo restore 79766175:/home/user/work --target /tmp/restore --include /foo` restores `/home/user/work/foo` to `/tmp/restore/foo`.

Overwrite behaviour when restoring in-place, verbatim:

- `--overwrite always` (default): always overwrites already existing files; restic "will verify the existing file content and only restore mismatching parts to minimize downloads. Updates the metadata of all files."
- `--overwrite if-changed`: like the default but speeds up the file content check by assuming files with matching size and mtime are up to date.
- `--overwrite if-newer`: only overwrite existing files if the file in the snapshot has a newer mtime.
- `--overwrite never`: never overwrite existing files.

In-place restore warning, verbatim: "Restoring data in-place can leave files in a partially restored state if the `restore` operation is interrupted. To ensure you can revert back to the previous state, create a current `backup` before restoring a different snapshot."

Delete files absent from the snapshot: pass `--delete` and "The command will then **delete all files** from the target directory that do not exist in the snapshot." The docs warn: "Always use the `--dry-run -vv` option to verify what would be deleted before running the actual command." And: "When using `--target` and `--delete` then the `restore` command only works if either an `--include` or `--exclude` option is also specified. This ensures that you cannot accidentally delete the whole system."

Other documented restore options: `--sparse` (restic does not restore files as sparse by default; with `--sparse`, long runs of zero bytes become holes), `--include-xattr` / `--exclude-xattr` (use one or the other, not both, to control which extended attributes are restored), and Windows-specific privilege notes: restoring symbolic links requires `SeCreateSymbolicLinkPrivilege` or administrator rights, and restoring full security descriptors requires `SeRestorePrivilege`, `SeSecurityPrivilege` and `SeTakeOwnershipPrivilege` (or administrator); "If not all of these privileges are available, only the DACL is restored."

### Step 13: Dump single files and mount the repository

`dump` reads file contents directly out of snapshots without a full restore:

```bash
restic -r /srv/restic-repo dump latest production.sql | mysql
restic -r /srv/restic-repo dump --path /production.sql latest production.sql | mysql
restic -r /srv/restic-repo dump latest /home/other/work > restore.tar
restic -r /srv/restic-repo dump -a zip latest /home/other/work > restore.zip
restic -r /srv/restic-repo dump latest:/home/other/work / > restore.tar
```

The `mount` command exposes the whole repository as a filesystem: create a mount point such as `/mnt/restic`, then run `restic -r /srv/restic-repo mount /mnt/restic`, and quit with Ctrl-c or umount when finished. Constraints, verbatim: "Mounting repositories via FUSE is only possible on Linux, macOS and FreeBSD." On Linux the fuse kernel module must be loaded and `fusermount` available. "The mountpoint must not overlap the local repository directory" - mounting over the local repository directory causes the FUSE server to read its own backend files through the new mount and deadlock the kernel; restic detects this and refuses such mountpoints. The docs add that `restic mount` "is mostly useful if you want to restore just a few" files interactively.

## Commands & Retention Flags Reference Table

| Command / flag | Documented behaviour |
| --- | --- |
| `restic -r REPO --verbose backup PATH` | Verbose backup; without it restic prints less data; pass twice (`--verbose=2`) for per-file detail |
| `--exclude PATTERN` | Exclude one or more items; repeatable; glob patterns like `**` work |
| `--iexclude PATTERN` | Same as `--exclude` but case-insensitive |
| `--exclude-file FILE` | Exclude items listed in a given file; repeatable |
| `--exclude-caches` | Exclude a folder's content if it contains `CACHEDIR.TAG`, but keep the tag file |
| `--exclude-if-present foo` | Exclude a folder's content if it contains a file called `foo` |
| `--exclude-larger-than size` | Exclude files larger than the given size |
| `--exclude-cloud-files` | Exclude online-only cloud files; Windows and macOS only |
| `--one-file-system` | Do not cross filesystem boundaries; unsupported on Windows (backup fails immediately) |
| `--tag TAG` | Attach a tag to the snapshot; repeatable; tags later drive forget rules |
| `--parent ID` | Manually select the parent snapshot for change detection |
| `--stdin` / `--stdin-filename NAME` / `--stdin-from-command` | Store piped input (named file) or run a command and store its output |
| `--dry-run` / `-n` | Report what would be done without writing to the repository; combine with `-vv` for a change list |
| `forget --keep-last n` | Keep the n most recent snapshots |
| `forget --keep-hourly n` | Keep the most recent snapshot of each of the last n hours that have snapshots |
| `forget --keep-daily n` | Keep the most recent snapshot of each of the last n days that have snapshots |
| `forget --keep-weekly n` | Keep the most recent snapshot of each of the last n weeks that have snapshots |
| `forget --keep-monthly n` | Keep the most recent snapshot of each of the last n months that have snapshots |
| `forget --keep-yearly n` | Keep the most recent snapshot of each of the last n years that have snapshots |
| `forget --keep-within duration` | Keep snapshots within duration of the latest snapshot (e.g. `2y5m7d3h`) |
| `forget --keep-tag TAGS` | AND within a comma-separated list; OR across repeated `--keep-tag` args; `''` matches untagged only |
| `forget --group-by FIELDS` | Default grouping is host name and paths; e.g. `paths,tags`; `''` applies the policy to all snapshots |
| `forget --dry-run` | Print what would be removed without removing anything |
| `forget --prune` | Run prune automatically if any snapshots were actually removed |
| `prune --max-unused` | Limit unused data left in partly used packs; default 5%; `unlimited` disables the limit |
| `prune --max-repack-size size` | Limit total repack size; prune stores repacked files before deleting obsolete ones |
| `prune --repack-cacheable-only` | Repack only cacheable files; default false |
| `prune --unsafe-recover-no-free-space ID` | Last-resort recovery when the disk/quota is full; failed runs can leave the repo temporarily unusable |
| `restore latest --target DIR` | Restore the latest snapshot into DIR; combine with `--host`/`--path` to pick the snapshot |
| `restore --include / --exclude` | Mutually exclusive subset filters; `--iinclude`/`--iexclude` are case-insensitive variants |
| `restore SNAPSHOT:SUBDIR` | Restore a subfolder; `--include`/`--exclude` then resolve relative to the subfolder |
| `restore --overwrite MODE` | `always` (default), `if-changed`, `if-newer`, `never` |
| `restore --delete` | Delete files in the target not present in the snapshot; pair with `--dry-run -vv` first |
| `restore --sparse` | Restore long zero runs as sparse holes (off by default) |
| `dump latest FILE` | Stream a single file out of a snapshot, e.g. into mysql or a tar/zip archive |
| `mount MOUNTPOINT` | Expose the repository as a FUSE filesystem (Linux, macOS, FreeBSD) |

## Common Failure Modes & Practical Fixes

| Failure mode | Practical fix |
| --- | --- |
| Running `forget` without `--prune` and expecting disk space back | `forget` only removes snapshot references; add `--prune` to forget, or run `prune` afterwards, to actually remove unreferenced pack data |
| First-ever `forget` run without a dry run | Use `forget --dry-run` first; it prints the actions that would be performed without removing anything |
| `--group-by` surprises after hostname or path changes | Default grouping is host name and paths, so each distinct combination keeps its own snapshot set; set `--group-by ''` to apply one policy across all snapshots, or match `--group-by paths,tags` explicitly |
| Calendar policies behaving unexpectedly | `--keep-daily` and friends count natural boundaries (days 00:00-23:59, weeks Monday-Sunday), not windows relative to when forget runs |
| Restoring over live data with no way back | Restore to a staging `--target` first; for in-place restores, create a current backup before restoring a different snapshot so a previous state exists to revert to |
| `--delete` wiping more than intended | Always run with `--dry-run -vv` first; with `--target` and `--delete`, also specify `--include` or `--exclude` so only matched paths are deleted |
| Backup blocked during maintenance | During a prune operation the repository is locked and backups cannot be completed; schedule prune outside backup windows |
| Prune fails on a full disk | Run `prune --max-repack-size 0` (or `1` on versions before 0.13.0) to minimize scratch space; as last resort `--unsafe-recover-no-free-space SOME-ID`, then `restic repair index` if it fails |
| Piped command fails silently into `--stdin` | Use `--stdin-from-command`, or `set -o pipefail` plus an exit-code check, so a failing command does not produce a corrupted backup |
| Switching absolute/relative backup paths | Change detection cannot detect unmodified files across the switch because it depends on the path inside the snapshot; keep one path style per backup set |

## Sources

- [Restic backup documentation (040_backup.rst)](https://raw.githubusercontent.com/restic/restic/master/doc/040_backup.rst) - accessed 2026-12-17
- [Restic restore documentation (050_restore.rst)](https://raw.githubusercontent.com/restic/restic/master/doc/050_restore.rst) - accessed 2026-12-17
- [Restic forget documentation (060_forget.rst)](https://raw.githubusercontent.com/restic/restic/master/doc/060_forget.rst) - accessed 2026-12-17

*Published by AllieCat Productions (online digital publishing & tools).*
