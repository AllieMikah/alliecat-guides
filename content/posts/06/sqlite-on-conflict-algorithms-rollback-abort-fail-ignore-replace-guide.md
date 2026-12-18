---
title: "SQLite's Five ON CONFLICT Algorithms: ROLLBACK, ABORT, FAIL, IGNORE, REPLACE"
date: "2026-12-17"
lane: "06"
slug: "sqlite-on-conflict-algorithms-rollback-abort-fail-ignore-replace-guide"
author: "AllieCat Productions"
description: "SQLite's five ON CONFLICT algorithms explained: ROLLBACK, ABORT, FAIL, IGNORE, REPLACE, statement-level precedence, and REPLACE side effects."
tags: ["sqlite", "database", "sql", "constraints", "conflict-resolution", "upsert"]
draft: false
categories: ["Local Agent Stacks"]
review_passes: 3
---

# SQLite's Five ON CONFLICT Algorithms: ROLLBACK, ABORT, FAIL, IGNORE, REPLACE

SQLite's ON CONFLICT clause is its own non-standard extension. From the official reference: "The ON CONFLICT clause is a non-standard extension specific to SQLite that can appear in many other SQL commands." It has deep roots: "The ON CONFLICT clause described here has been a part of SQLite since before version 3.0.0 (2004-06-18)." One trap worth naming up front, straight from the docs: "Do not confuse these two separate uses of the "ON CONFLICT" phrase." The first is the conflict-resolution clause covered here; the second belongs to UPSERT, "an extension to INSERT added in version 3.24.0 (2018-06-04)." Same words, different machinery.

For INSERT and UPDATE statements the clause changes its spelling but not its meaning: "For the INSERT and UPDATE commands, the keywords "ON CONFLICT" are replaced by "OR" so that the syntax reads more naturally. For example, instead of "INSERT ON CONFLICT IGNORE" we have "INSERT OR IGNORE". The keywords change but the meaning of the clause is the same either way."

## The Five Conflict Resolution Algorithms

The reference names the full set: "There are five conflict resolution algorithm choices: ROLLBACK, ABORT, FAIL, IGNORE, and REPLACE. The default conflict resolution algorithm is ABORT." Here is what each one does, quoted from the same page:

- ROLLBACK: "When an applicable constraint violation occurs, the ROLLBACK resolution algorithm aborts the current SQL statement with an SQLITE_CONSTRAINT error and rolls back the current transaction. If no transaction is active (other than the implied transaction that is created on every command) then the ROLLBACK resolution algorithm works the same as the ABORT algorithm."
- ABORT: "When an applicable constraint violation occurs, the ABORT resolution algorithm aborts the current SQL statement with an SQLITE_CONSTRAINT error and backs out any changes made by the current SQL statement; but changes caused by prior SQL statements within the same transaction are preserved and the transaction remains active. This is the default behavior and the behavior specified by the SQL standard."
- FAIL: "When an applicable constraint violation occurs, the FAIL resolution algorithm aborts the current SQL statement with an SQLITE_CONSTRAINT error. But the FAIL resolution does not back out prior changes of the SQL statement that failed nor does it end the transaction. For example, if an UPDATE statement encountered a constraint violation on the 100th row that it attempts to update, then the first 99 row changes are preserved but changes to rows 100 and beyond never occur. The FAIL behavior only works for uniqueness, NOT NULL, and CHECK constraints. A foreign key constraint violation causes an ABORT."
- IGNORE: "When an applicable constraint violation occurs, the IGNORE resolution algorithm skips the one row that contains the constraint violation and continues processing subsequent rows of the SQL statement as if nothing went wrong. Other rows before and after the row that contained the constraint violation are inserted or updated normally. No error is returned for uniqueness, NOT NULL, and UNIQUE constraint errors when the IGNORE conflict resolution algorithm is used. However, the IGNORE conflict resolution algorithm works like ABORT for foreign key constraint errors."
- REPLACE: "When a UNIQUE or PRIMARY KEY constraint violation occurs, the REPLACE algorithm deletes pre-existing rows that are causing the constraint violation prior to inserting or updating the current row and the command continues executing normally. If a NOT NULL constraint violation occurs, the REPLACE conflict resolution replaces the NULL value with the default value for that column, or if the column has no default value, then the ABORT algorithm is used. If a CHECK constraint or foreign key constraint violation occurs, the REPLACE conflict resolution algorithm works like ABORT. When the REPLACE conflict resolution strategy deletes rows in order to satisfy a constraint, delete triggers fire if and only if recursive triggers are enabled. The update hook is not invoked for rows that are deleted by the REPLACE conflict resolution strategy. Nor does REPLACE increment the change counter. The exceptional behaviors defined in this paragraph might change in a future release."

The five-algorithm matrix, condensed:

| Algorithm | On a constraint violation | Fate of prior rows and the transaction |
| --- | --- | --- |
| ROLLBACK | Statement aborts with SQLITE_CONSTRAINT | Current transaction rolls back; identical to ABORT when no explicit transaction is active |
| ABORT (default) | Statement aborts with SQLITE_CONSTRAINT | Changes made by that statement back out; prior statements in the transaction survive; transaction stays active |
| FAIL | Statement aborts at the offending row | Earlier rows of the same statement are preserved; the transaction is not ended |
| IGNORE | The offending row is skipped | Rows before and after are processed normally; no error for uniqueness or NOT NULL errors; FK errors behave like ABORT |
| REPLACE | Pre-existing conflicting rows are deleted before the new row lands | Command continues normally; DELETE triggers fire only when recursive triggers are enabled |

## Which Constraint Classes Carry ON CONFLICT

The scope rule is blunt: "The ON CONFLICT clause is allowed on UNIQUE, NOT NULL, and PRIMARY KEY constraints only. The ON CONFLICT clause is not allowed on CHECK and FOREIGN KEY constraints."

CHECK and FOREIGN KEY violations are not left unhandled, though. The algorithm still governs them during statement execution, per the quotes above: FAIL works on uniqueness, NOT NULL, and CHECK constraints, and a foreign key violation causes an ABORT under FAIL; IGNORE works like ABORT for foreign key errors; and REPLACE on a CHECK or foreign key violation works like ABORT. So the clause is declared on UNIQUE, NOT NULL, and PRIMARY KEY columns, while CHECK and FK violations still receive algorithm-based resolution when they fire. That reconciliation -- declaration scope from the scope-rule quote, violation-time behavior from the algorithm list -- is an interpretation of those two quotes read together, not a separately documented rule. Treating IGNORE as the standard way to dedupe bulk loads is a practical convention, not a documented rule.

## Statement-Level OR Overrides Table-Level ON CONFLICT

The precedence rule, verbatim: "The algorithm specified in the OR clause of an INSERT or UPDATE overrides any algorithm specified in a CREATE TABLE. If no algorithm is specified anywhere, the ABORT algorithm is used."

```sql
CREATE TABLE t (k INTEGER UNIQUE ON CONFLICT IGNORE, label TEXT);

INSERT OR REPLACE INTO t VALUES (1, 'old'), (1, 'new');
-- statement-level REPLACE wins over the table-level IGNORE clause
SELECT k, label FROM t;  -- 1|new: REPLACE overwrote 'old'; IGNORE would have kept 'old'
```

## Multi-Row Behavior: What Actually Happens Row by Row

The difference between ABORT, FAIL, IGNORE, and ROLLBACK only becomes visible on multi-row statements, because each algorithm treats the rows before the offending one differently. The nine scenarios below were executed locally on SQLite 3.54.0 (2026-04-09):

| Scenario | Observed result |
| --- | --- |
| INSERT INTO t(v) VALUES(1),(2),(1), UNIQUE on v, default ABORT | Statement fails on row 3; rows 1 and 2 back out; table ends empty |
| Same statement with OR FAIL | Rows 1 and 2 preserved; processing stops at row 3 (2 rows remain) |
| Same statement with OR IGNORE | Row 3 skipped silently; 2 rows remain |
| Same statement with OR REPLACE | Conflicting row deleted and re-inserted with a fresh rowid; 2 rows remain |
| BEGIN; INSERT 100; default ABORT fails mid-statement; INSERT 200; COMMIT | Failed statement backed out, prior row 100 survives, transaction still alive; COMMIT succeeds with both rows (100 + 200 = 2 rows) |
| BEGIN; INSERT 100; OR ROLLBACK fails mid-statement; INSERT 200; COMMIT | Whole transaction rolled back (100 gone) and ended; INSERT 200 autocommits; COMMIT errors "cannot commit - no transaction is active", leaving 1 row (200) |
| DELETE trigger present, recursive_triggers OFF, REPLACE hits a conflict | Trigger did not fire (0 log rows) |
| Same with recursive_triggers ON | Trigger fired (1 log row) |
| Column declared NOT NULL DEFAULT 42, INSERT OR REPLACE with NULL | Default value 42 used in place of the NULL |

Two takeaways from that table. First, ABORT and ROLLBACK are indistinguishable only outside an explicit BEGIN: the docs say that with no active transaction the ROLLBACK algorithm "works the same as the ABORT algorithm," but inside one they part ways -- under ABORT the prior row survives and COMMIT succeeds with both rows (100 + 200 = 2 rows), while under OR ROLLBACK the whole transaction rolls back and ends, the next INSERT autocommits on its own, and the final COMMIT errors with "cannot commit - no transaction is active," leaving only the autocommitted row. Second, the recursive_triggers pragma is the switch that decides whether REPLACE's row deletions fire your DELETE triggers.

```sql
PRAGMA recursive_triggers = ON;

CREATE TABLE log (msg TEXT);
CREATE TABLE r (id INTEGER PRIMARY KEY, v INTEGER UNIQUE);
CREATE TRIGGER r_del AFTER DELETE ON r
BEGIN
  INSERT INTO log(msg) VALUES('deleted');
END;

INSERT OR REPLACE INTO r(v) VALUES (1);
INSERT OR REPLACE INTO r(v) VALUES (1);  -- deletes the first row; trigger fires
SELECT count(*) FROM log;  -- 1 with recursive_triggers ON, 0 with it OFF
```

## REPLACE Side Effects Worth Memorizing

REPLACE is the algorithm with the most documented side effects, all quoted from the conflict reference above:

- Pre-existing rows causing the violation are deleted before the current row is inserted or updated.
- A NOT NULL violation replaces the NULL value with the column default; with no default at all, the ABORT algorithm takes over.
- CHECK and foreign key violations fall back to ABORT behavior.
- DELETE triggers fire if and only if recursive triggers are enabled.
- The update hook is not invoked for rows deleted by REPLACE.
- REPLACE does not increment the change counter.
- The docs warn: "The exceptional behaviors defined in this paragraph might change in a future release."

## Note 1: SQLITE_TOOBIG Breaks the ABORT Pattern

The conflict reference carries one footnote that surprises people: "If a statement fails with SQLITE_TOOBIG, then it might behave like ROLLBACK instead of like ABORT. This difference is only observable if the statement is running within a larger transaction that was explicitly started using BEGIN, since otherwise ABORT and ROLLBACK are the same thing. This departure from standard behavior enables SQLite to run faster in the overwhelmingly common case where SQLITE_TOOBIG is not encountered." Inside an explicit BEGIN, a too-large row can therefore wipe your whole transaction even when the declared algorithm is ABORT.

## Sources

- [The ON CONFLICT Clause](https://www.sqlite.org/lang_conflict.html) (accessed 2026-12-17)
- [INSERT Statement](https://www.sqlite.org/lang_insert.html) (accessed 2026-12-17)
- [UPDATE Statement](https://www.sqlite.org/lang_update.html) (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
