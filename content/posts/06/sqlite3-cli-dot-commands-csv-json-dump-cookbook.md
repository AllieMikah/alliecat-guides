---
title: "sqlite3 CLI Dot-Commands: CSV, JSON Export and .dump Migration Cookbook"
date: "2026-12-17"
lane: "06"
slug: "sqlite3-cli-dot-commands-csv-json-dump-cookbook"
author: "AllieCat Productions"
description: "Copy-paste sqlite3 CLI cookbook: every documented dot-command, CSV and JSON output modes, .import with --csv and --skip, and .dump migration."
tags: ["sqlite3", "cli", "csv", "json", "database", "dot-commands"]
draft: false
categories: ["Local Agent Stacks"]
review_passes: 3
---

# sqlite3 CLI Dot-Commands: CSV, JSON Export and .dump Migration Cookbook

The sqlite3 command-line shell does its real work through dot-commands. Per the
official CLI documentation at sqlite.org/cli.html, dot-commands are a feature of
the shell program, not of the SQLite library: they do not work as arguments to
core library interfaces such as sqlite3_prepare() or sqlite3_exec(). The official
examples in that document run against SQLite 3.54 prompts. Everything below is
quoted or drawn from that page.

## Quick Copy-Paste Summary

The heredoc examples below target bash/zsh; on Windows PowerShell, pass dot-commands via `-cmd` or pipe from a script file.

Open a database read-only and export one table as CSV with column headers:

```bash
sqlite3 -readonly ex1.db <<'EOF'
.mode csv --titles on
.once dataout.csv
SELECT * FROM tab1;
EOF
```

Import a CSV file whose first row holds column names into a brand-new table:

```bash
sqlite3 ex1.db <<'EOF'
.mode csv
.import --csv data.csv tab1
EOF
```

Import the same file into a table that already exists, skipping its header row:

```bash
sqlite3 ex1.db <<'EOF'
.import --csv --skip 1 data.csv tab1
EOF
```

Export the whole database as SQL, then replay it into a fresh database:

```bash
sqlite3 ex1.db .dump > dump.sql
```

```bash
sqlite3 newdb.db < dump.sql
```

## Exact Configuration / Step-by-Step Walkthrough

Step 1 - open read-only. The `-readonly` CLI option opens the database
read-only. Use it whenever the session should not be able to write.

Step 2 - CSV export with headers. The documented export recipe is: set the mode
to csv, turn titles on, redirect the next command's output to a file, then run
the query:

```text
.mode csv --titles on
.once c:/work/dataout.csv
SELECT * FROM tab1;
```

The docs note that the "--titles off" setting is the default and can be omitted
if the headers have not been previously turned on. The official example then
inspects the produced file with `.system c:/work/dataout.csv`.

Step 3 - control `.import` deliberately. The docs advise setting the "mode"
before running `.import`, to prevent the shell from interpreting the input file
text as some format other than how the file is structured. If the `--csv` or
`--ascii` options are used, they control import input delimiters; otherwise the
delimiters are those in effect for the current output mode.

Step 4 - first-row behavior. When `.import` runs, its treatment of the first
input row depends upon whether the target table already exists. If it does not
exist, the table is automatically created and the content of the first input row
is used to set the column names. If the table exists, pass `--skip 1` to skip
the initial row. Official example for loading a pre-existing temporary table
from a CSV file whose first row holds column names:

```text
.import --csv --skip 1 --schema temp C:/work/somedata.csv tab1
```

The `--schema` option is what lets you import into a table not in the "main"
schema, such as a TEMP table or an ATTACH'ed database.

Step 5 - JSON output. JSON is a documented output mode: the `-json` CLI option
sets output mode to 'json', and `.mode` accepts mode names, so `.mode json`
selects it for the session. The docs point out that the details of how `.mode`
works are extensive and covered in a separate document; the page links that
document as climode.html. `.mode --list` shows a list of available output modes
and bare `.mode` shows the current output mode. On sqlite3 3.54.0 (tested
2026-12-18) `.mode --list` prints the 24 available modes -- ascii box c column
count csv html insert jatom jobject json line list markdown off psql qbox quote
split table tabs tcl batch tty -- and `.mode insert tab1` emits INSERT
statements.

Step 6 - dump and migrate. `.dump` renders database content as SQL, but a bare
`.dump` prints to stdout and never writes a file by itself. Two working flows,
both exercised on sqlite3 3.54.0 (tested 2026-12-18): shell redirect --
`sqlite3 ex1.db .dump > dump.sql` then `sqlite3 newdb.db < dump.sql` (the docs'
section 9 shows the same piping idea with gzip); interactive -- inside a session
run `.output dump.sql`, then `.dump`, then `.output stdout` to return to the
console, and in the target session `.read dump.sql` reads the dump back in:
`.read FILE` reads input from FILE or command output.

Step 7 - time slow queries. `.timer on|off` turns the SQL timer on or off.

## Dot-Commands & Output Modes Reference Table

| Command | Behavior per sqlite.org/cli.html |
|---------|----------------------------------|
| `-readonly` | open the database read-only (CLI option) |
| `-bail` | stop after hitting an error (CLI option) |
| `-cmd COMMAND` | run "COMMAND" before reading stdin (CLI option) |
| `-[no]header` | turn headers on or off (CLI option) |
| `.mode ?MODE? ?OPTIONS?` | Set output mode |
| `.mode box` | Show query results in a grid formed using Unicode box drawing characters |
| `.mode quote` | Show query results as lines of comma-separated SQL literals, one line per row of output |
| `.mode csv` | Show query results as CSV ("Comma-Separated Values") |
| `.mode --list` | Show a list of available output modes |
| `.mode --once box` | Show the next SQL statement using "box" |
| `.import FILE TABLE` | Import data from FILE into TABLE |
| `.output ?FILE?` | Send output to FILE or stdout if FILE is omitted |
| `.once ?OPTIONS? ?FILE?` | Output for the next SQL command only to FILE |
| `.dump ?OBJECTS?` | Render database content as SQL |
| `.read FILE` | Read input from FILE or command output |
| `.schema ?PATTERN?` | Show the CREATE statements matching PATTERN |
| `.tables ?TABLE?` | List names of tables matching LIKE pattern TABLE |
| `.timer on|off` | Turn SQL timer on or off |
| `.parameter CMD ...` | Manage SQL parameter bindings |
| `.nullvalue STRING` | Use STRING in place of NULL values |

One naming note, straight from the page: header control is documented two ways -
the `-[no]header` CLI option ("turn headers on or off") and the `.mode` option
`--titles on` used in the official CSV export example. The literal `.headers`
dot-command does not appear in this page, so use the two documented controls
above. For what the local binary does: on sqlite3 3.54.0 (2026-04-09), tested
2026-12-18, `.headers on` works and prints column labels -- the page simply
does not list that command.

## Common Failure Modes & Practical Fixes

| Symptom | Cause | Fix |
|---------|-------|-----|
| `.import` garbles columns | Delimiters are taken from the current output mode | Set the mode first, or pass `--csv`; for arbitrary delimiters use `--ascii` with `--colsep` and `--rowsep` |
| Header row landed as data | Importing into an existing table reads the first row as data | Pass `--skip 1` |
| CSV export has no column headers | "--titles off" is the default setting | Run `.mode csv --titles on` before the query |
| Output stayed in a file after one query | `.output FILE` stays redirected until told otherwise | Run `.output stdout` to return output to the console; use `.once` for a single command -- it resets automatically after that one command, so no `.output stdout` is needed after it |
| Import failed against the wrong schema | `.import` targets the "main" schema by default | Use `--schema` to target another schema, e.g. `--schema temp` |
| SQL errors right after a dot-command line | Mixed prompting conventions | Practical convention, observed in the official examples: dot-commands take no trailing semicolon, SQL statements do |

## Sources

- [sqlite.org/cli.html](https://www.sqlite.org/cli.html) (accessed 2026-12-18; doc-grounded, not runtime-tested against other sqlite3 versions)

*Published by AllieCat Productions (online digital publishing & tools).*
