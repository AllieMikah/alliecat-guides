---
title: "PostgreSQL pg_dump and pg_restore: Homelab Backup and Recovery Guide"
date: "2026-12-18"
lane: "15"
slug: "postgresql-pg-dump-pg-restore-homelab-backup-recovery-guide"
author: "AllieCat Productions"
description: "PostgreSQL homelab backup guide: pg_dump formats, parallel jobs, compression, filtering, plus pg_restore clean restores and pg_dumpall clusters."
tags: ["postgresql", "pg-dump", "pg-restore", "homelab", "backup", "devops"]
draft: false
categories: ["Home-Lab Infrastructure"]
review_passes: 3
---

# PostgreSQL pg_dump and pg_restore: Homelab Backup and Recovery Guide

A homelab database that lives on your own hardware needs a backup routine you
can actually rehearse. PostgreSQL's two workhorse command-line tools, `pg_dump`
and `pg_restore`, cover logical backups from a single table up to an entire
cluster. Everything below is grounded in the current PostgreSQL documentation
(PostgreSQL 19, accessed 2026-12-18; doc-grounded, not runtime-tested -- all
command examples follow the documented syntax), quoted verbatim where it matters.

## The Four pg_dump Output Formats

`pg_dump -F` (also spelled `--format`) selects the format of the output. The
official reference lists four:

- **p -- plain:** Output a plain-text SQL script file (the default).
- **c -- custom:** Output a custom-format archive suitable for input into pg_restore. Together with the directory output format, this is the most flexible output format in that it allows manual selection and reordering of archived items during restore. This format is also compressed by default.
- **d -- directory:** Output a directory-format archive suitable for input into pg_restore. This will create a directory with one file for each table and large object being dumped, plus a so-called Table of Contents file describing the dumped objects in a machine-readable format that pg_restore can read. A directory format archive can be manipulated with standard Unix tools; for example, files in an uncompressed archive can be compressed with the gzip, lz4, or zstd tools. This format is compressed by default using gzip and also supports parallel dumps.
- **t -- tar:** Output a tar-format archive suitable for input into pg_restore. The tar format is compatible with the directory format: extracting a tar-format archive produces a valid directory-format archive. However, the tar format does not support compression. Also, when using tar format the relative order of table data items cannot be changed during restore.

```bash
# plain SQL script, whole file compressed into a single stream
pg_dump -U postgres -Fp -Z 6 appdb > appdb.sql.gz

# custom-format archive, compressed by default
pg_dump -U postgres -Fc appdb > appdb.dump

# directory archive, parallel across 4 workers
pg_dump -U postgres -Fd -j 4 appdb -f appdbdir

# tar archive (this format does not support compression)
pg_dump -U postgres -Ft appdb -f appdb.tar
```

## Parallel Dumps with -j

"Run the dump in parallel by dumping njobs tables simultaneously. This option may reduce the time needed to perform the dump but it also increases the load on the database server. You can only use this option with the directory output format because this is the only output format where multiple processes can write their data at the same time. pg_dump will open njobs + 1 connections to the database, so make sure your max_connections setting is high enough to accommodate all connections." To perform a parallel dump, the database server needs to support synchronized snapshots, a feature that was introduced in PostgreSQL 9.2 for primary servers and 10 for standbys.

That directory-only restriction is stated in the PostgreSQL 19 reference. The practical consequence for a homelab server: `-j` is a directory-format
feature -- the directory format is the only one that supports parallel dumps -- and pg_dump opens one extra connection per worker. If you want one
command that is both parallel and directly restorable with `pg_restore`, dump
to a directory.

## Compression with -Z

"Specify the compression method and/or the compression level to use. The compression method can be set to gzip, lz4, zstd, or none for no compression. A compression detail string can optionally be specified. If the detail string is an integer, it specifies the compression level. Otherwise, it should be a comma-separated list of items, each of the form keyword or keyword=value. Currently, the supported keywords are level and long."

For the custom and directory archive formats, this specifies compression of individual table-data segments, and the default is to compress using gzip at a moderate level. For plain text output, setting a nonzero compression level causes the entire output file to be compressed, as though it had been fed through gzip, lz4, or zstd; but the default is not to compress. With zstd compression, long mode may improve the compression ratio, at the cost of increased memory use. The tar archive format currently does not support compression at all.

```bash
# zstd at level 9 with long mode, custom-format archive
pg_dump -U postgres -Fc -Z zstd:level=9,long appdb > appdb.dump

# lz4, directory format, parallel
pg_dump -U postgres -Fd -Z lz4 -j 4 appdb -f appdbdir
```

## Schema, Data, and Table Filtering

- `-s` / `--schema-only`: Dump only the object definitions (schema), not data or statistics. This option cannot be used with --data-only or --statistics-only. It is similar to, but for historical reasons not identical to, specifying --section=pre-data --section=post-data. (Do not confuse this with the --schema option, which uses the word "schema" in a different meaning.) To exclude table data for only a subset of tables in the database, see --exclude-table-data.
- `-a` / `--data-only`: Dump only the data, not the schema (data definitions) or statistics. Table data, large objects, and sequence values are dumped.
- `-t` / `--table=pattern`: Dump only tables with names matching pattern. Multiple tables can be selected by writing multiple -t switches. The pattern parameter is interpreted as a pattern according to the same rules used by psql's \d commands (see Patterns), so multiple tables can also be selected by writing wildcard characters in the pattern. When using wildcards, be careful to quote the pattern if needed to prevent the shell from expanding the wildcards; see Examples below. As well as tables, this option can be used to dump the definition of matching views, materialized views, foreign tables, and sequences. It will not dump the contents of views or materialized views, and the contents of foreign tables will only be dumped if the corresponding foreign server is specified with --include-foreign-data. The -n and -N switches have no effect when -t is used, because tables selected by -t will be dumped regardless of those switches, and non-table objects will not be dumped.
- `-T` / `--exclude-table=pattern`: Do not dump any tables matching pattern. The pattern is interpreted according to the same rules as for -t. -T can be given more than once to exclude tables matching any of several patterns. When both -t and -T are given, the behavior is to dump just the tables that match at least one -t switch but no -T switches. If -T appears without -t, then tables matching -T are excluded from what is otherwise a normal dump.

```bash
# schema only, for a fast structural snapshot
pg_dump -U postgres -Fp -s appdb > appdb-schema.sql

# data only for one table, no schema
pg_dump -U postgres -Fp -a -t orders appdb > orders-data.sql

# everything except the audit log table
pg_dump -U postgres -Fc -T audit_log appdb > appdb.dump
```

## pg_dumpall: Whole-Cluster Backups

"pg_dump dumps only a single database at a time, and it does not dump information about roles or tablespaces (because those are cluster-wide rather than per-database). To support convenient dumping of the entire contents of a database cluster, the pg_dumpall program is provided. pg_dumpall backs up each database in a given cluster, and also preserves cluster-wide data such as role and tablespace definitions."

The basic usage of this command is: pg_dumpall > dumpfile

```bash
# nightly cluster backup: roles, tablespaces, and every database
pg_dumpall -U postgres -f cluster.sql

# restore the cluster dump
psql -X -f cluster.sql postgres
```

The resulting dump can be restored with psql: psql -X -f dumpfile postgres (Actually, you can specify any existing database name to start from, but if you are loading into an empty cluster then postgres should usually be used.) It is always necessary to have database superuser access when restoring a pg_dumpall dump, as that is required to restore the role and tablespace information. If you use tablespaces, make sure that the tablespace paths in the dump are appropriate for the new installation.

## Consistent Snapshots and Restore Caveats

pg_dump is also the only method that will work when transferring a database to a different machine architecture, such as going from a 32-bit to a 64-bit server. Dumps created by pg_dump are internally consistent, meaning, the dump represents a snapshot of the database at the time pg_dump began running. pg_dump does not block other operations on the database while it is working. (Exceptions are those operations that need to operate with an exclusive lock, such as most forms of ALTER TABLE.)

Key restore caveats worth internalizing before you build a routine on top of these:

Text files created by pg_dump are intended to be read by the psql program using its default settings. The general command form to restore a text dump is:

psql -X dbname < dumpfile

where dumpfile is the file output by the pg_dump command. The database dbname is not created by this command, so you must create it yourself from template0 before executing psql (for example, with createdb -T template0 dbname). The -X flag (short for --no-psqlrc) ensures psql runs with its default settings; psql also accepts options similar to pg_dump for choosing the server and user name.

Non-text file dumps should be restored using the pg_restore utility. Before restoring an SQL dump, every user who owns objects or was granted permissions on objects in the dumped database must already exist. If they do not, the restore will fail to recreate the objects with the original ownership and/or permissions (sometimes that is what you want, but usually it is not).

By default the psql script keeps going after an SQL error. Set ON_ERROR_STOP to make psql exit with status 3 on the first error instead:

psql -X --set ON_ERROR_STOP=on dbname < dumpfile

Either way, a mid-script error leaves you with a partially restored database. To make the whole dump restore as a single transaction -- fully completed or fully rolled back -- pass -1 (or --single-transaction) to psql. Be aware that even a minor error can then roll back a restore that has already run for many hours, though that is often still preferable to manually cleaning up a complex database after a partial restore.

Because pg_dump and psql can write to and read from pipes, you can dump a database straight from one server to another:

pg_dump -h host1 dbname | psql -X -h host2 dbname

One important detail: the dumps produced by pg_dump are relative to template0. Any languages, procedures, and so on added via template1 are dumped by pg_dump as well, so when restoring with a customized template1 you must create the empty database from template0, as shown above. After restoring a backup, run ANALYZE on each database so the query optimizer has useful statistics, and consult the PostgreSQL documentation on loading large amounts of data efficiently for further tuning advice.

## pg_restore Flags

- `-d` / `--dbname=dbname`: Connect to database dbname and restore directly into the database. The dbname can be a connection string. If so, connection string parameters will override any conflicting command line options.
- `-C` / `--create`: Create the database before restoring into it. If --clean is also specified, drop and recreate the target database before connecting to it. With --create, pg_restore also restores the database's comment if any, and any configuration variable settings that are specific to this database -- that is, any ALTER DATABASE ... SET ... and ALTER ROLE ... IN DATABASE ... SET ... commands that mention this database. Access privileges for the database itself are also restored, unless --no-acl is specified. When this option is used, the database named with -d is used only to issue the initial DROP DATABASE and CREATE DATABASE commands. All data is restored into the database name that appears in the archive. This option cannot be used together with --single-transaction.
- `-c` / `--clean`: Before restoring database objects, issue commands to DROP all the objects that will be restored. This option is useful for overwriting an existing database. If any of the objects do not exist in the destination database, ignorable error messages will be reported, unless --if-exists is also specified.
- `--if-exists`: Use DROP ... IF EXISTS commands to drop objects in --clean mode. This suppresses "does not exist" errors that might otherwise be reported. This option is not valid unless --clean is also specified.
- `-j` / `--jobs=njobs`: Run the most time-consuming steps of pg_restore -- those that load data, create indexes, or create constraints -- concurrently, using up to njobs concurrent sessions. This option can dramatically reduce the time to restore a large database to a server running on a multiprocessor machine. This option is ignored when emitting a script rather than connecting directly to a database server. Each job is one process or one thread, depending on the operating system, and uses a separate connection to the server. The optimal value for this option depends on the hardware setup of the server, of the client, and of the network. Factors include the number of CPU cores and the disk setup. A good place to start is the number of CPU cores on the server, but values larger than that can also lead to faster restore times in many cases. Of course, values that are too high will lead to decreased performance because of thrashing. Only the custom and directory archive formats are supported with this option. The input must be a regular file or directory (not, for example, a pipe or standard input). Also, multiple jobs cannot be used together with the option --single-transaction.
- `-l` / `--list`: List the table of contents of the archive. The output of this operation can be used as input to the -L option. Note that if filtering switches such as -n or -t are used with -l, they will restrict the items listed.
- `-L` / `--use-list=list-file`: Restore only those archive elements that are listed in list-file, and restore them in the order they appear in the file. Note that if filtering switches such as -n or -t are used with -L, they will further restrict the items restored. list-file is normally created by editing the output of a previous -l operation. Lines can be moved or removed, and can also be commented out by placing a semicolon (;) at the start of the line.
- `-1` / `--single-transaction`: Execute the restore as a single transaction (that is, wrap the emitted commands in BEGIN / COMMIT). This ensures that either all the commands complete successfully, or no changes are applied. This option implies --exit-on-error. It cannot be used together with --create, nor with multiple jobs (--jobs).

```bash
# create the target database, drop existing objects, restore
# (-d postgres is the maintenance connection; data lands in the archive's original DB name)
pg_restore -U postgres -C -d postgres -c --if-exists appdb.dump

# parallel restore of a large directory archive
pg_restore -U postgres -d appdb -j 4 appdbdir

# selective restore: inspect the table of contents, then pick items
pg_restore -U postgres -l appdb.dump > toc.txt
pg_restore -U postgres -d appdb -L toc.txt appdb.dump

# all-or-nothing restore
pg_restore -U postgres -d appdb -1 appdb.dump
```

## A Homelab Backup Routine That Rehearses Well

Put three artifacts on a schedule: a plain-text cluster dump for disaster
recovery, a per-database custom-format dump for fast single-database restores,
and a directory dump when the database is large enough that `-j` matters. Then
rehearse the restore path the same way you rehearse the dump path -- restoring
into a scratch database is the cheapest full rehearsal a homelab can run. One
warning about `-C`: it targets the database name stored in the archive, not the
name you pass to `-d`, so `-C -d rehearsal` will drop and overwrite the live
`appdb`. For a scratch rehearsal under a different name, omit `-C` and create
the scratch database yourself:

```bash
#!/usr/bin/env bash
set -euo pipefail
BACKUP=/var/backups/postgres
mkdir -p "$BACKUP"
pg_dumpall -U postgres -f "$BACKUP/cluster.sql"
for db in appdb mediadb; do
  pg_dump -U postgres -Fc -Z zstd "$db" -f "$BACKUP/$db.dump"
done
# weekly rehearsal: restore into a scratch database
# (no -C: it would target the archive's original DB name and clobber live appdb)
dropdb -U postgres --if-exists rehearsal
createdb -U postgres -T template0 rehearsal
pg_restore -U postgres -d rehearsal "$BACKUP/appdb.dump"
```

## Sources

- [PostgreSQL: Documentation: 19: pg_dump](https://www.postgresql.org/docs/current/app-pgdump.html) (accessed 2026-12-18)
- [PostgreSQL: Documentation: 19: pg_restore](https://www.postgresql.org/docs/current/app-pgrestore.html) (accessed 2026-12-18)
- [PostgreSQL: Documentation: 19: 25.1. SQL Dump](https://www.postgresql.org/docs/current/backup-dump.html) (accessed 2026-12-18)

*Published by AllieCat Productions (online digital publishing & tools).*
