---
title: "SQLite Online Backups, VACUUM INTO & PRAGMA integrity_check Guide: Safe Live Snapshots Without Corrupt Copies"
date: "2026-12-17"
lane: "06"
slug: "sqlite-online-backup-vacuum-into-integrity-check-guide"
author: "AllieCat Productions"
description: "Back up a live SQLite database safely with VACUUM INTO consistent snapshots, the Online Backup API, and integrity_check vs quick_check comparisons."
tags: ["sqlite", "backup", "vacuum", "integrity-check", "online-backup", "pragmas"]
draft: false
categories: ["Local Agent Stacks"]
review_passes: 3
---

# SQLite Online Backups, VACUUM INTO & PRAGMA integrity_check Guide: Safe Live Snapshots Without Corrupt Copies

SQLite makes live backups easy: three documented mechanisms cover almost every real scenario -- `VACUUM INTO` for a compacted, consistent standalone copy, the Online Backup API (and its `.backup` CLI shorthand) for copying while writers stay active, and `PRAGMA integrity_check` / `quick_check` / `foreign_key_check` to validate the result. This guide gives you copy-paste commands, the documented behavior behind each method, and the failure modes that actually bite.

## Quick Copy-Paste Summary / Deliverable

Live snapshot with the CLI backup command (safe while writers are active):

```bash
sqlite3 ./project/app.db ".backup './project/backups/app-$(date +%Y%m%d-%H%M%S).db'"
```

Compacted, consistent standalone copy from inside SQL (VACUUM INTO):

```sql
VACUUM INTO './project/backups/app-vacuumed.db';
```

Validate any backup before you trust it:

```sql
PRAGMA integrity_check;        -- full check; returns a single row 'ok' when clean
PRAGMA quick_check;             -- faster triage pass
PRAGMA foreign_key_check;       -- FK violations integrity_check does not catch
```

## Step-by-Step Walkthrough

### Documented SQLite behavior (from the official docs)

1. **What VACUUM does.** "The VACUUM command rebuilds the database file, repacking it into a minimal amount of disk space." It reclaims free pages left behind by deleted data, stores each table and index largely contiguously, and can reduce the number of partially filled pages. Source: sqlite.org/lang_vacuum.html.
2. **VACUUM INTO is a backup mechanism.** "The VACUUM command with an INTO clause is an alternative to the backup API for generating backup copies of a live database. The advantage of using VACUUM INTO is that the resulting backup database is minimal in size and hence the amount of filesystem I/O may be reduced. Also, all deleted content is purged from the backup, leaving behind no forensic traces. On the other hand, the backup API uses fewer CPU cycles and can be executed incrementally." Source: sqlite.org/lang_vacuum.html.
3. **Target file rules.** "The file named by the INTO clause must not previously exist, or else it must be an empty file, or the VACUUM INTO command will fail with an error." The INTO argument can be any SQL expression that evaluates to a string, and a URI filename works when URI filenames are enabled. Source: sqlite.org/lang_vacuum.html.
4. **Consistency and durability.** "The VACUUM INTO command is transactional in the sense that the generated output database is a consistent snapshot of the original database. However, if the VACUUM INTO command is interrupted by an unplanned shutdown or power loss, then the generated output database might be incomplete and corrupt." That mid-write risk is unconditional -- `PRAGMA synchronous` does not remove it. What `PRAGMA synchronous` buys is post-completion durability: "However, if the PRAGMA synchronous setting of the original database is NORMAL or FULL, then SQLite invokes fsync() or FileFlushBuffers() to sync the output database to disk after it has been written. This means that in these cases, a power failure or unplanned shutdown that occurs after the VACUUM INTO command has completed should not corrupt the database (assuming the OS, file-system and hardware are functioning correctly)." Source: sqlite.org/lang_vacuum.html.
5. **Disk space requirement.** VACUUM works by copying the database into a temporary file and overwriting the original; "when VACUUMing a database, as much as twice the size of the original database file is required in free disk space." VACUUM INTO works the same way except it uses the INTO-clause file in place of the temporary database and skips the copy-back step. Source: sqlite.org/lang_vacuum.html.
6. **Deleted-content hygiene.** Deleted content is not erased -- the space is merely marked available for reuse, so it can be recovered by forensic analysis. "Running VACUUM will clean the database of all traces of deleted content, thus preventing an adversary from recovering deleted content." This is an alternative to `PRAGMA secure_delete=ON`. Source: sqlite.org/lang_vacuum.html.
7. **Why raw file copying is risky.** The historical method was: take a shared lock on the database file, copy it with an external tool (e.g. the unix `cp` utility or the DOS `copy` command), then relinquish the lock. The documented shortcomings: writers must wait until the shared lock is relinquished; it cannot copy to or from in-memory databases; and "if a power failure or operating system failure occurs while copying the database file the backup database may be corrupted following system recovery." Source: sqlite.org/backup.html.
8. **The Online Backup API.** It "allows the contents of one database to be copied into another database file, replacing any original contents of the target database. The copy operation may be done incrementally, in which case the source database does not need to be locked for the duration of the copy, only for the brief periods of time when it is actually being read from. This allows other database users to continue without excessive delays while a backup of an online database is made." Source: sqlite.org/backup.html.
9. **The C interface.** The minimal call sequence is `sqlite3_backup_init(pTo, "main", pFrom, "main")`, then `sqlite3_backup_step(pBackup, -1)` to copy everything, then `sqlite3_backup_finish(pBackup)`; `sqlite3_errcode(pTo)` reports the result. Source: sqlite.org/backup.html.
10. **integrity_check.** "This pragma does a low-level formatting and consistency check of the database." It looks for out-of-sequence table or index entries, misformatted records, missing pages, missing or surplus index entries, UNIQUE/CHECK/NOT NULL constraint errors, freelist integrity, and sections of the database used more than once or not at all. If it finds no errors, "a single row with the value 'ok' is returned"; otherwise problems are returned as multiple single-column rows, at most N errors before the analysis quits, with N defaulting to 100. Passing a TABLENAME performs a partial check of just that table and its indexes (supported since 3.33.0, 2020-08-14). "PRAGMA integrity_check does not find FOREIGN KEY errors. Use the PRAGMA foreign_key_check command to find errors in FOREIGN KEY constraints." Source: sqlite.org/pragma.html.
11. **quick_check.** "The pragma is like integrity_check except that it does not verify UNIQUE constraints and does not verify that index content matches table content. By skipping UNIQUE and index consistency checks, quick_check is able to run faster. PRAGMA quick_check runs in O(N) time whereas PRAGMA integrity_check requires O(NlogN) time where N is the total number of rows in the database." Source: sqlite.org/pragma.html.
12. **foreign_key_check.** "The foreign_key_check pragma checks the database, or the table called 'table-name', for foreign key constraints that are violated. The foreign_key_check pragma returns one row output for each foreign key violation," with columns naming the table holding the REFERENCES clause, the rowid of the invalid row (or NULL for WITHOUT ROWID tables), and further columns describing the violation. Source: sqlite.org/pragma.html.

### Practical conventions (convention, not engine requirements)

- In WAL mode, recent commits live in the `-wal` file, so copying only `app.db` can silently miss them. The docs ground this: "There is an additional quasi-persistent '-wal' file and '-shm' shared memory file associated with each database", and "The WAL file exists for as long as any database connection has the database open." Convention: copy `app.db`, `app.db-wal`, and `app.db-shm` together only when writers are quiesced, or use the backup API / VACUUM INTO for a live database. Source: sqlite.org/wal.html.
- `.backup` in the sqlite3 CLI is the shorthand for the Online Backup API. The CLI dot-command list defines it verbatim as `.backup ?DB? FILE Backup DB (default "main") to FILE` -- an optional source database name (default "main") plus a target file -- and it handles the step loop for you. Source: sqlite.org/cli.html.
- Run `PRAGMA integrity_check` on the backup file after copying and before restoring, so you validate the copy rather than the original.
- For large databases, run `PRAGMA quick_check` first as a fast triage pass, then `PRAGMA integrity_check` when you need the full check.

### Method comparison table

| Method | Source lock during copy | Writers continue? | Compacts output | Purges deleted content | Best for |
|---|---|---|---|---|---|
| Raw `cp` / `copy` with shared lock | Shared lock held for the whole copy | Writers wait for the lock to be relinquished | No | No | Quiesced databases, very fast snapshots |
| `.backup` / Online Backup API | Only for brief read periods; incremental | Yes, without excessive delays | No | No | Live databases, in-memory sources/targets |
| `VACUUM INTO` | Holds a read transaction on the source for the whole copy -- "transactional in the sense that the generated output database is a consistent snapshot of the original database" | Standard SQLite locking explanation (not stated verbatim on lang_vacuum.html): in rollback journal mode, writers wait for that read transaction to end; in WAL mode, writers may proceed, subject to snapshot retention -- unlike the incremental Online Backup API, which releases its read lock between steps | Yes (minimal size) | Yes (forensic traces removed) | Live databases where you also want compaction |

### Copy-paste walkthrough

1. **Take a live snapshot with the CLI backup command** (safe while other connections write):

```bash
sqlite3 ./project/app.db ".backup './project/backups/app-$(date +%Y%m%d-%H%M%S).db'"
```

2. **Or take a compacted snapshot from SQL** (target file must not exist or must be empty):

```sql
VACUUM INTO './project/backups/app-vacuumed.db';
```

3. **Validate the backup** -- open it and run the full check; expect one row, `ok`:

```sql
PRAGMA integrity_check;
```

4. **Check foreign keys separately**, since integrity_check does not cover them:

```sql
PRAGMA foreign_key_check;
```

5. **Fast triage on big files** before the full check:

```sql
PRAGMA quick_check;
```

6. **In C**, the minimal backup sequence is:

```c
pBackup = sqlite3_backup_init (pTo, "main", pFrom, "main");
if ( pBackup ) {
  (void) sqlite3_backup_step (pBackup, -1);
  (void) sqlite3_backup_finish (pBackup);
}
rc = sqlite3_errcode (pTo);
```

## Common Failure Modes & Practical Fixes

| Failure | Symptom | Practical fix | Source |
|---|---|---|---|
| `VACUUM INTO` fails immediately | Command errors out because the target path already exists | Point INTO at a nonexistent path, or make sure the target file is empty -- "The file named by the INTO clause must not previously exist, or else it must be an empty file, or the VACUUM INTO command will fail with an error" | sqlite.org/lang_vacuum.html |
| `VACUUM` / `VACUUM INTO` fails on a full disk | Operation aborts partway or errors | Free up space first: VACUUMing needs as much as twice the original database size in free disk space | sqlite.org/lang_vacuum.html |
| Raw copy corrupted after power loss | Backup fails to open or reports corruption after an outage | Use the Online Backup API or VACUUM INTO for live databases; the docs note a power failure during a raw copy can leave the backup corrupted following system recovery | sqlite.org/backup.html |
| Backup missing recent data in WAL mode | Restored copy is older than expected | Convention: copy `app.db`, `app.db-wal`, and `app.db-shm` together only with writers quiesced, or use `.backup` / VACUUM INTO so uncheckpointed WAL content is included | This guide (convention); sqlite.org/wal.html (the `-wal`/`-shm` files); VACUUM INTO in sqlite.org/lang_vacuum.html |
| Backup API step stalls under load | Incremental copy takes many calls | `sqlite3_backup_step(pBackup, -1)` copies everything in one call; for incremental use, pass a positive page count per call (the docs' Example 2 copies 5 pages per call, sleeps 250 ms, and loops while the return code is SQLITE_OK, SQLITE_BUSY, or SQLITE_LOCKED, using `sqlite3_backup_remaining()` / `sqlite3_backup_pagecount()` for progress) -- the source is locked only for brief read periods, and if another thread or process writes to the source mid-backup, SQLite detects this and usually restarts the backup when `sqlite3_backup_step()` is next called | sqlite.org/backup.html |
| `integrity_check` returns error rows | Multiple single-column rows describing problems instead of `ok` | Address the reported issues (e.g. reindex where index content is inconsistent); at most 100 errors are reported before the analysis quits by default | sqlite.org/pragma.html |
| Foreign key violations missed | Backup looks clean under integrity_check but FK relations are broken | Run `PRAGMA foreign_key_check` separately -- integrity_check explicitly does not find FOREIGN KEY errors | sqlite.org/pragma.html |
| Full check too slow on a large database | `integrity_check` takes O(NlogN) time | Run `PRAGMA quick_check` first (O(N), skips UNIQUE and index-content verification), then the full check only if triage passes | sqlite.org/pragma.html |

## Sources (accessed 2026-12-17)

- https://www.sqlite.org/lang_vacuum.html -- VACUUM rebuild behavior, VACUUM INTO as a live-database backup alternative, target-file rules, transactional snapshot semantics, disk-space requirement, forensic-trace cleanup
- https://www.sqlite.org/backup.html -- historical cp-with-shared-lock method and its shortcomings, Online Backup API semantics, incremental copying, sqlite3_backup_init/step/finish C sequence
- https://www.sqlite.org/pragma.html -- integrity_check scope and output, quick_check O(N) vs O(NlogN), foreign_key_check output rows, partial integrity checks
- https://www.sqlite.org/cli.html -- accessed 2026-12-17 -- the `.backup` dot-command entry quoted in the Practical conventions section
- https://www.sqlite.org/wal.html -- accessed 2026-12-17 -- the quasi-persistent `-wal`/`-shm` files and WAL-file lifetime quoted in the Practical conventions section

*Published by AllieCat Productions (online digital publishing & tools).*
