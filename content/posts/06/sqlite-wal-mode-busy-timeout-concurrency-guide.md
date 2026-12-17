---
title: "SQLite WAL Mode, busy_timeout & Concurrent Writes Guide: Safe PRAGMA Baseline, Checkpointing & Fixing SQLITE_BUSY"
date: "2026-12-17"
lane: "06"
slug: "sqlite-wal-mode-busy-timeout-concurrency-guide"
author: "AllieCat Productions"
description: "Fix SQLITE_BUSY and runaway WAL files with a safe PRAGMA baseline: journal_mode=WAL, synchronous=NORMAL, busy_timeout, checkpointing, and BEGIN IMMEDIATE."
tags: ["sqlite", "wal", "pragmas", "busy-timeout", "checkpointing", "transactions"]
draft: false
categories: ["Local Agent Stacks"]
review_passes: 3
---

# SQLite WAL Mode, busy_timeout & Concurrent Writes Guide: Safe PRAGMA Baseline, Checkpointing & Fixing SQLITE_BUSY

SQLite's write-ahead logging (WAL) mode is the standard fix for "readers block writers" contention, but it comes with a set of PRAGMAs whose defaults and interactions are easy to get wrong. This guide gives you a copy-paste connection baseline, the documented behavior behind each setting, and a failure-mode table for the SQLITE_BUSY and runaway `-wal` file problems that bite most often.

## Quick Copy-Paste Summary / Deliverable

Connection-init PRAGMA block -- run once per connection, right after opening `app.db`:

```sql
PRAGMA journal_mode = WAL;        -- persistent: stays set once applied
PRAGMA synchronous = NORMAL;      -- WAL-safe companion setting
PRAGMA busy_timeout = 5000;       -- wait up to 5s for the write lock
PRAGMA wal_autocheckpoint = 1000; -- keep the documented default
```

Write-transaction snippet using `BEGIN IMMEDIATE` so the write lock is taken at transaction start:

```sql
BEGIN IMMEDIATE;
INSERT INTO events (kind, payload) VALUES ('login', '{"user":"demo"}');
COMMIT;
```

If `BEGIN IMMEDIATE` returns `SQLITE_BUSY`, another connection holds an active write transaction; with `busy_timeout` set, the connection retries internally before giving up.

## Exact Configuration / Step-by-Step Walkthrough

### Documented SQLite behavior (from the official docs)

1. **Concurrency.** In WAL mode, readers do not block writers and a writer does not block readers; reading and writing proceed concurrently. Source: sqlite.org/wal.html.
2. **Single writer.** Because there is only one WAL file, there can only be one writer at a time. Concurrent readers are fine; concurrent writers serialize. Source: sqlite.org/wal.html.
3. **Journal modes.** `PRAGMA journal_mode` accepts `DELETE | TRUNCATE | PERSIST | MEMORY | WAL | OFF`. The WAL setting persists in the database file once applied. Source: sqlite.org/pragma.html.
4. **`synchronous` levels.** Values are `0/OFF`, `1/NORMAL`, `2/FULL`, `3/EXTRA`. With `synchronous=NORMAL`, the engine still syncs at the most critical moments but less often than in FULL mode; WAL mode is safe from corruption with `synchronous=NORMAL`, and transactions are durable across application crashes regardless of the setting. The documented tradeoff: a transaction committed in WAL mode with `synchronous=NORMAL` might roll back following a power loss or system crash (durability loss, not corruption). Source: sqlite.org/pragma.html.
5. **`busy_timeout`.** Measured in milliseconds; it is the pragma form of the `sqlite3_busy_timeout()` C interface, and each database connection can have only a single busy handler. Warning: because SQLite permits only one busy handler per connection, a driver, library, or connection pool that registers its own busy handler can silently override `PRAGMA busy_timeout = 5000`. Source: sqlite.org/pragma.html, sqlite.org/c3ref/busy_timeout.html.
6. **Autocheckpointing.** `wal_autocheckpoint` is enabled by default with an interval of 1000 pages; a checkpoint runs automatically whenever the WAL equals or exceeds N pages in length, and all automatic checkpoints are PASSIVE. Setting the interval to zero or a negative value turns autocheckpointing off. Source: sqlite.org/pragma.html.
7. **`BEGIN IMMEDIATE`.** `IMMEDIATE` causes the connection to start a new write immediately, without waiting for a write statement; it might fail with `SQLITE_BUSY` if another write transaction is already active on another connection. `EXCLUSIVE` and `IMMEDIATE` are the same in WAL mode. Source: sqlite.org/lang_transaction.html.

### Practical tuning conventions (convention, not engine requirements)

- `busy_timeout = 5000` is a practical convention for multi-connection apps; SQLite does not require any specific value.
- Pairing WAL with `synchronous = NORMAL` is the widely used baseline; the docs note WAL is corruption-safe at NORMAL and that transactions stay durable across application crashes.
- Keeping `wal_autocheckpoint = 1000` (the documented default) is fine for most workloads; tune only if you measure WAL growth.

### PRAGMA reference table (defaults vs recommended baseline)

| PRAGMA | SQLite default | Recommended baseline | Notes |
|---|---|---|---|
| `journal_mode` | DELETE (rollback journal) | WAL | Persistent once set; values: DELETE, TRUNCATE, PERSIST, MEMORY, WAL, OFF |
| `synchronous` | FULL (2) | NORMAL (1) in WAL | NORMAL is corruption-safe in WAL; power loss may roll back the last committed transaction |
| `busy_timeout` | 0 ms | 5000 ms | Milliseconds; one busy handler per connection -- a driver/library/pool busy handler can silently override this pragma |
| `wal_autocheckpoint` | 1000 pages | 1000 pages | Auto checkpoints are PASSIVE; 0 or negative disables |

Defaults note: sqlite.org/pragma.html explicitly documents `journal_mode=DELETE`, `synchronous=FULL` (for rollback journals), and `wal_autocheckpoint=1000` as defaults; `busy_timeout=0` (alongside all four values) was observed directly on a fresh SQLite 3.54.0 database (`journal_mode=delete`, `synchronous=2`, `busy_timeout=0`, `wal_autocheckpoint=1000`, with `PRAGMA wal_checkpoint(TRUNCATE)` returning `(busy, log, checkpointed) = (0, 0, 0)`).

### Checkpoint modes table

| Mode | Waits for readers/writers | Behavior |
|---|---|---|
| PASSIVE | Never waits; busy-handler never invoked | Checkpoints as many frames as possible without interrupting anyone |
| FULL | Blocks until no writer and all readers are on the most recent snapshot | Checkpoints all frames and syncs the database file; readers proceed |
| RESTART | Like FULL, then blocks until all readers finish with the log file | Next writer restarts the log from the beginning |
| TRUNCATE | Like RESTART | Also truncates the WAL file to zero bytes on success |
| NOOP | Does not checkpoint | Used to obtain the returned values only |

`PRAGMA wal_checkpoint` returns one row of three integers: 0 (or 1 if a FULL/RESTART/TRUNCATE checkpoint was blocked), the number of modified pages in the WAL, and the number of pages moved back into the database file. Source: sqlite.org/pragma.html.

## Common Failure Modes & Practical Fixes

| Failure | Symptom | Practical fix | Source |
|---|---|---|---|
| SQLITE_BUSY on writes | Write fails immediately while another connection holds the write lock | Set `PRAGMA busy_timeout=5000` at connection init; use `BEGIN IMMEDIATE` and retry with backoff on failure | This guide; sqlite.org/pragma.html, sqlite.org/lang_transaction.html |
| Growing `-wal` file | WAL keeps growing past expectations | Check autocheckpoint is not disabled (0/negative disables it) and that no long-running open read transaction is pinning an old snapshot -- the #1 real cause of a runaway `-wal` file, because checkpoints cannot advance past it. `PRAGMA wal_checkpoint(FULL)`/`RESTART` reset the WAL write pointer to frame 0 without shrinking the file; only `PRAGMA wal_checkpoint(TRUNCATE)` shrinks the `-wal` file back to 0 bytes | This guide; sqlite.org/pragma.html |
| NFS/SMB problems | WAL misbehaves on a network filesystem | All processes using the database must be on the same host computer -- WAL does not work over a network filesystem; the wal-index lives in shared memory, so all readers must exist on the same machine | sqlite.org/wal.html |
| Raw file copy loses recent data | Copying only `app.db` misses uncheckpointed transactions | Copying `app.db`, `app.db-wal`, and `app.db-shm` while another connection is actively writing is still unsafe (a non-atomic copy can tear pages); prefer SQLite's online backup (`VACUUM INTO`, `.backup`, or the Online Backup API), or close all writers, run `PRAGMA wal_checkpoint(TRUNCATE)`, then copy | This guide; sqlite.org/lang_vacuum.html |
| Power-loss durability gap | Last committed transaction rolls back after a power failure with `synchronous=NORMAL` | Use `synchronous=FULL` if you need durability across power loss; NORMAL keeps transactions durable across application crashes | sqlite.org/pragma.html |

## Sources (accessed 2026-12-16)

- https://www.sqlite.org/wal.html -- WAL advantages, single-writer rule, network-filesystem caveat
- https://www.sqlite.org/pragma.html -- journal_mode, synchronous, busy_timeout, wal_autocheckpoint, wal_checkpoint modes
- https://www.sqlite.org/lockingv3.html -- locking protocol reference
- https://www.sqlite.org/lang_transaction.html -- BEGIN DEFERRED/IMMEDIATE/EXCLUSIVE semantics
- https://www.sqlite.org/c3ref/busy_timeout.html -- single-busy-handler semantics and handler clearing
- https://www.sqlite.org/lang_vacuum.html -- VACUUM INTO online backup copies

*Published by AllieCat Productions (online digital publishing & tools).*
