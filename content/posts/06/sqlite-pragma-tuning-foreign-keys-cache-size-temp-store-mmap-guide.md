---
title: "SQLite PRAGMA Tuning: Foreign Keys, Cache Size, Temp Store, and Memory-Mapped I/O"
date: "2026-12-18"
lane: "06"
slug: "sqlite-pragma-tuning-foreign-keys-cache-size-temp-store-mmap-guide"
author: "AllieCat Productions"
description: "Tune SQLite connections with PRAGMA: foreign keys, cache size signs, temp store, synchronous levels, mmap_size, optimize, and page_size, with checks."
tags: ["sqlite", "pragma", "foreign-keys", "cache-size", "temp-store", "mmap", "query-tuning", "sql"]
draft: false
categories: ["Local Agent Stacks"]
review_passes: 3
---

# SQLite PRAGMA Tuning: Foreign Keys, Cache Size, Temp Store, and Memory-Mapped I/O

SQLite exposes most of its tuning surface through connection-level PRAGMAs. They are not global settings baked into the library: each open database connection carries its own copy of these knobs, and what you set on one connection does not leak into another. This guide walks the eight PRAGMAs that matter most for a working application - foreign_keys, foreign_key_check, cache_size, temp_store, synchronous, mmap_size, optimize, and page_size - with the defaults, the sign conventions, and copy-pasteable checks you can run in the sqlite3 CLI.

## Foreign keys: off by default, per connection

Foreign key enforcement ships disabled. From the foreign keys documentation: "Foreign key constraints are disabled by default (for backwards compatibility), so must be enabled separately for each database connection." That sentence is the whole story: if your app opens five connections, every one of them needs `PRAGMA foreign_keys = ON;` or your inserts bypass enforcement.

The enforcement toggle has one sharp edge. From the pragma reference: "This pragma is a no-op within a transaction; foreign key constraint enforcement may only be enabled or disabled when there is no pending BEGIN or SAVEPOINT." Turn it on before your `BEGIN`, not inside it.

CLI check - defaults on a sample build (macOS system sqlite3 3.54.0); your build may differ where compile-time options override the library defaults:

```sql
PRAGMA foreign_keys;
PRAGMA cache_size;
PRAGMA synchronous;
PRAGMA temp_store;
PRAGMA mmap_size;
PRAGMA page_size;
```

Returns `0`, `2000`, `2`, `0`, `0`, `4096` - enforcement off, cache sized at 2000 pages, synchronous FULL, temp store DEFAULT, mmap off, 4096-byte pages. The cache_size value is the one place this build diverges from the documented defaults: the library default is -2000 (see below), but this build is compiled with SQLITE_DEFAULT_CACHE_SIZE=2000, so the query returns 2000. Check your own build with `PRAGMA compile_options;`.

CLI check - the enable/disable round trip, exactly as documented:

```sql
PRAGMA foreign_keys;        -- 0
PRAGMA foreign_keys = ON;
PRAGMA foreign_keys;        -- 1
PRAGMA foreign_keys = OFF;
PRAGMA foreign_keys;        -- 0
```

One documented tip: "If the command 'PRAGMA foreign_keys' returns no data instead of a single row containing '0' or '1', then the version of SQLite you are using does not support foreign keys (either because it is older than 3.6.19 or because it was compiled with SQLITE_OMIT_FOREIGN_KEY or SQLITE_OMIT_TRIGGER defined)."

To find violations after the fact, use `foreign_key_check`. It "checks the database, or the table called 'table-name', for foreign key constraints that are violated" and "returns one row output for each foreign key violation." Each row has four columns: the table that contains the REFERENCES clause, the rowid of the offending row (NULL if the child table is WITHOUT ROWID), the name of the referred-to table, and the index of the specific foreign key constraint. CLI check:

```sql
CREATE TABLE parent(id INTEGER PRIMARY KEY);
CREATE TABLE child(id INTEGER PRIMARY KEY, pid INTEGER REFERENCES parent(id));
INSERT INTO child VALUES(1, 99);   -- parent 99 does not exist
PRAGMA foreign_key_check;          -- child|1|parent|0
PRAGMA foreign_keys = ON;
INSERT INTO child VALUES(2, 98);   -- now enforcement is on: fails
```

The insert fails with "FOREIGN KEY constraint failed (19)" once enforcement is on. Two more documented rules worth knowing: deferred foreign key constraints "are not checked until the transaction tries to COMMIT", and before you run `DROP TABLE` or `ALTER TABLE` you may want to disable enforcement first, because "while foreign key constraints are disabled, there is nothing to stop the user from violating" them. Also note that "foreign keys may not cross schema boundaries."

## cache_size: positive means pages, negative means KiB

The cache_size syntax carries the sign convention directly in the grammar:

```sql
PRAGMA schema.cache_size = pages;
PRAGMA schema.cache_size = -kibibytes;
```

It is the "suggested maximum number of database disk pages that SQLite will hold in memory at once per open database file." Whether the suggestion is honored is up to the Application Defined Page Cache in use; the default page cache built into SQLite honors it. The documented default: "The default suggested cache size is -2000, which means the cache size is limited to 2048000 bytes of memory." You can change that baseline with the SQLITE_DEFAULT_CACHE_SIZE compile-time option, and note that "the TEMP database has a default suggested cache size of 0 pages."

Practical reading: `-64` gives you a 64 KiB cache; `640` gives you 640 pages (2.5 MiB at the default 4096-byte page size). The sign convention decides what scales when the page size changes: a positive `cache_size` sets a page count directly (so changing page size scales cache memory by arithmetic), while a negative `cache_size` targets KiB directly, with the page count adjusted so the cache uses approximately abs(N*1024) bytes based on the current page size. The documented interaction: SQLite remembers the number of pages in the page cache, not the amount of memory used, so if you set the cache size using a negative number and subsequently change the page size, "the maximum amount of cache memory will go up or down in proportion to the change in page size."

## temp_store: file versus memory

temp_store decides where temporary tables and indices live:

```sql
PRAGMA schema.temp_store = 0 | DEFAULT | 1 | FILE | 2 | MEMORY;
```

"When temp_store is DEFAULT (0), the compile-time C preprocessor macro SQLITE_TEMP_STORE is used to determine where temporary tables and indices are stored. When temp_store is MEMORY (2) temporary tables and indices are kept as if they were in pure in-memory databases. When temp_store is FILE (1) temporary tables and indices are stored in a file." If you set FILE and want to control the location, `temp_store_directory` specifies the directory - but it is advisory: "Some OS interfaces may choose to ignore this variable and place temporary files in some other directory different from the directory specified here."

## synchronous: the durability dial

synchronous trades fsync frequency for durability:

```sql
PRAGMA schema.synchronous = 0 | OFF | 1 | NORMAL | 2 | FULL | 3 | EXTRA;
```

The documented meanings, in order of cost:

- OFF (0): fastest, least durable.
- NORMAL (1): "the SQLite database engine will still sync at the most critical moments, but less often than in FULL mode. There is a very small (though non-zero) chance that a power failure at just the wrong time could corrupt the database in journal_mode=DELETE on an older filesystem."
- FULL (2): "the SQLite database engine will use the xSync method of the VFS to ensure that all content is safely written to the disk surface prior to continuing. This ensures that an operating system crash or power failure will not corrupt the database." The page states plainly: "FULL is the default synchronous mode for a rollback journal." The SQLITE_DEFAULT_SYNCHRONOUS compile-time option (0-3) determines the default value of the PRAGMA synchronous setting; if it is not overridden at compile-time, the default setting is 2 (FULL).
- EXTRA (3): "like FULL with the addition that the directory containing a rollback journal is synced after that journal is unlinked to commit a transaction in DELETE mode." And: "EXTRA is no different from FULL in WAL mode."

The query form returns the setting as an integer, so `PRAGMA synchronous;` is your sanity check.

## mmap_size: memory-mapped I/O

By default SQLite reads and writes through the VFS: "The default mechanism by which SQLite accesses and updates database disk files is the xRead() and xWrite() methods of the sqlite3_io_methods VFS object." Memory-mapped I/O "is disabled by default. To activate memory-mapped I/O, use the mmap_size pragma and set the mmap_size to some large number, usually 256MB or larger, depending on how much address space your application can spare. The rest is automatic."

```sql
PRAGMA schema.mmap_size = N;
```

N is "the maximum number of bytes of the database file that will be accessed using memory-mapped I/O." Two edge behaviors from the reference: "If N is zero then memory mapped I/O is disabled. If N is negative, then the limit reverts to the default value determined by the most recent sqlite3_config(SQLITE_CONFIG_MMAP_SIZE), or to the compile time default determined by SQLITE_DEFAULT_MMAP_SIZE if no start-time limit has been set." The pragma never exceeds the hard limit set by SQLITE_MAX_MMAP_SIZE. Two documented caveats: on systems without mmap support "the PRAGMA mmap_size statement will be a silent no-op", and SQLite "uses a read-only memory map to prevent stray pointers in the application from overwriting and corrupting the database file."

CLI check - set and read back:

```sql
PRAGMA mmap_size = 268435456;
PRAGMA mmap_size;    -- 268435456
```

## optimize: run ANALYZE-like work without the ceremony

```sql
PRAGMA optimize;
PRAGMA optimize(MASK);
PRAGMA schema.optimize;
PRAGMA schema.optimize(MASK);
```

These "attempt to optimize the database. All schemas are optimized in the first two forms, and only the specified schema is optimized in the latter two." The documented guidance splits by connection lifetime: "Applications with short-lived database connections should run 'PRAGMA optimize;' once, just prior to closing each database connection. Applications that use long-lived database connections should run 'PRAGMA optimize=0x10002;' when the connection is first opened, and then also run 'PRAGMA optimize;' periodically, perhaps once per day or once per hour. All applications should run 'PRAGMA optimize;' after a schema change, especially after one or more CREATE INDEX statements." The pragma also "will automatically set a reasonable, temporary analysis limit that ensures that the PRAGMA optimize command will finish quickly even on enormous databases."

## page_size: set it before you create tables

"The page size must be a power of two between 512 and 65536 inclusive." History from the reference: "For many years, the default page size was almost always 1024 bytes, but beginning with SQLite version 3.12.0 (2016-03-29), the default page size increased to 4096. The default page size is recommended for most applications."

Setting it is not instantaneous: "Specifying a new page size does not change the page size immediately. Instead, the new page size is remembered and is used to set the page size when the database is first created, if it does not already exist when the page_size pragma is issued, or at the next VACUUM command that is run on the same database connection while not in WAL mode." The SQLITE_DEFAULT_PAGE_SIZE compile-time option changes the baseline. CLI check - change and apply:

```sql
PRAGMA page_size;       -- 4096
PRAGMA page_size = 8192;
VACUUM;
PRAGMA page_size;       -- 8192
```

## Sources

- [SQLite PRAGMA reference](https://www.sqlite.org/pragma.html) (accessed 2026-12-18)
- [SQLite Foreign Key Support](https://www.sqlite.org/foreignkeys.html) (accessed 2026-12-18)
- [SQLite Memory-Mapped I/O](https://www.sqlite.org/mmap.html) (accessed 2026-12-18)

*Published by AllieCat Productions (online digital publishing & tools).*
