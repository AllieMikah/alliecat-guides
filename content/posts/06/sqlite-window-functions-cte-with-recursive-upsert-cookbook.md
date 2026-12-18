---
title: "SQLite Window Functions, CTEs, and UPSERT: A Cookbook"
date: "2026-12-17"
lane: "06"
slug: "sqlite-window-functions-cte-with-recursive-upsert-cookbook"
author: "AllieCat Productions"
description: "SQLite window functions, WITH and WITH RECURSIVE CTEs, and UPSERT with ON CONFLICT, with verbatim syntax, version notes, and copy-paste recipes."
tags: ["sqlite", "window-functions", "ctes", "upsert", "sql-cookbook", "recursive-queries"]
draft: false
categories: ["Local Agent Stacks"]
review_passes: 3
---

# SQLite Window Functions, CTEs, and UPSERT: A Cookbook

SQLite ships three features that turn it from a plain row store into a real analytics and data-plumbing engine: window functions via the OVER clause, common table expressions built with WITH and WITH RECURSIVE, and UPSERT via INSERT ... ON CONFLICT. This cookbook walks through the exact documented syntax for each, with version notes, worked examples, reference tables, and the failure modes that actually bite people. Every syntax claim below is anchored to the official SQLite documentation pages accessed 2026-12-17.

## Quick Copy-Paste Summary / Deliverable

Row numbering with OVER:

```sql
CREATE TABLE t0(x INTEGER PRIMARY KEY, y TEXT);
INSERT INTO t0 VALUES (1, 'aaa'), (2, 'ccc'), (3, 'bbb');
SELECT x, y, row_number() OVER (ORDER BY y) AS row_number FROM t0 ORDER BY x;
```

Top-N per group (rank inside each partition, then keep the winners):

```sql
SELECT player, score
FROM (
  SELECT player, score, rank() OVER (PARTITION BY league ORDER BY score DESC) AS rnk
  FROM scores
)
WHERE rnk <= 3;
```

Tree traversal with a recursive CTE (org chart walk from Alice down):

```sql
WITH RECURSIVE under_alice(name,level) AS (
  VALUES('Alice',0)
  UNION ALL
  SELECT org.name, under_alice.level+1
  FROM org JOIN under_alice ON org.boss=under_alice.name
  ORDER BY 2
)
SELECT substr('..........',1,level*3) || name FROM under_alice;
```

Safe idempotent upsert (increment a counter if the row exists):

```sql
CREATE TABLE vocabulary(word TEXT PRIMARY KEY, count INT DEFAULT 1);
INSERT INTO vocabulary(word) VALUES('jovial')
ON CONFLICT(word) DO UPDATE SET count=count+1;
```

## Exact Configuration / Step-by-Step Walkthrough

### Step 1 -- Window functions: the OVER clause

A window function is defined by its OVER clause. From the documentation: "A window function is an SQL function where the input values are taken from a "window" of one or more rows in the results set of a SELECT statement." And the dividing line is explicit: "Window functions are distinguished from scalar functions and aggregate functions by the presence of an OVER clause. If a function has an OVER clause, then it is a window function. If it lacks an OVER clause, then it is an ordinary aggregate or scalar function." Aggregates can also carry a filter: "Window functions might also have a FILTER clause in between the function and the OVER clause."

```sql
SELECT c, a, b, group_concat(b, '.') FILTER (WHERE c!='two') OVER (
  ORDER BY a
) AS group_concat
FROM t1 ORDER BY a;
```

Partitions divide the work. "A partition consists of all rows that have the same value for all terms of the PARTITION BY clause in the window-defn." Practical convention: when you omit PARTITION BY entirely, the whole result set is treated as one partition.

The frame-spec selects which rows the function sees. The documented grammar offers three frame types and explicit boundaries:

```text
frame-spec: GROUPS | RANGE | ROWS
boundaries: UNBOUNDED PRECEDING | expr PRECEDING | CURRENT ROW | expr FOLLOWING | UNBOUNDED FOLLOWING
EXCLUDE:    CURRENT ROW | GROUP | TIES | NO OTHERS
```

When ORDER BY is present, rows that tie on every ORDER BY expression are peers: "rows with the same values for all ORDER BY expressions are considered "peers". Or, if there are no ORDER BY terms, all rows are peers. Peers are always within the same frame." If you write no frame-spec at all, the documented default is: "The default frame-spec is: RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW EXCLUDE NO OTHERS" and "The default means that aggregate window functions read all rows from the beginning of the partition up to and including the current row and its peers."

Named windows keep long queries readable. "Named window-defn clauses may also be added to a SELECT statement using a WINDOW clause and then referred to by name within window function invocations."

```sql
SELECT x, y, row_number() OVER win1, rank() OVER win2 FROM t0
WINDOW win1 AS (ORDER BY y), win2 AS (PARTITION BY x ORDER BY y);
```

Practical convention: the WINDOW clause is what lets two different OVER specs coexist in one SELECT without repeating them.

The 11 built-in window functions, each documented with its own semantics:

- row_number() -- "The number of the row within the current partition. Rows are numbered starting from 1 in the order defined by the ORDER BY clause in the window definition, or in arbitrary order otherwise."
- rank() -- "The row_number() of the first peer in each group - the rank of the current row with gaps."
- dense_rank() -- "The number of the current row's peer group within its partition - the rank of the current row without gaps."
- percent_rank() -- "Despite the name, this function always returns a value between 0.0 and 1.0 equal to (rank - 1)/(partition-rows - 1)".
- cume_dist() -- "The cumulative distribution. Calculated as row-number/partition-rows".
- ntile(N) -- "divides the partition into N groups as evenly as possible and assigns an integer between 1 and N to each group".
- lag(expr), lag(expr, offset), lag(expr, offset, default) -- "returns the result of evaluating expression expr against the previous row in the partition."
- lead(expr), lead(expr, offset), lead(expr, offset, default) -- "returns the result of evaluating expression expr against the next row in the partition."
- first_value(), last_value(), nth_value() -- the positional frame-aware functions.

Two documented gotchas: "Most built-in window functions ignore the frame-spec, the exceptions being first_value(), last_value() and nth_value(). It is a syntax error to specify a FILTER clause as part of a built-in window function invocation."

Version note: "Window function support was first added to SQLite with release version 3.25.0 (2018-09-15)." and "In SQLite version 3.28.0 (2019-04-16), windows function support was extended to include the EXCLUDE clause, GROUPS frame types, window chaining, and support for "<expr> PRECEDING" and "<expr> FOLLOWING" boundaries in RANGE frames."

### Step 2 -- Common table expressions: WITH and WITH RECURSIVE

Ordinary CTEs factor subqueries out of the main statement. "Recursive common table expressions provide the ability to do hierarchical or recursive queries of trees and graphs, a capability that is not otherwise available in the SQL language." The canonical counting example from the docs:

```sql
WITH RECURSIVE cnt(x) AS (VALUES(1) UNION ALL SELECT x+1 FROM cnt WHERE x<1000000)
SELECT x FROM cnt;
```

The recursive body must be a compound select, and the recursion rule is strict: "The "select-stmt" must be a compound select. That is to say, the CTE body must be two or more individual SELECT statements separated by compound operators like UNION, UNION ALL, INTERSECT, or EXCEPT." All non-recursive SELECT statements must come before any recursive ones, separated by UNION or UNION ALL. Version note: "The ability for the recursive-select to be a compound was added in version 3.34.0 (2020-12-01). In earlier versions of SQLite, the recursive-select could only be a single simple SELECT statement."

UNION versus UNION ALL changes queue behavior, and the docs are blunt about it: "If a UNION operator connects the initial-select with the recursive-select, then only add rows to the queue if no identical row has been previously added to the queue." versus "If the operator is UNION ALL, then all rows generated by both the initial-select and the recursive-select are always added to the queue even if they are repeats." Also: "When determining if a row is repeated, NULL values compare equal to one another and not equal to any other value." And the performance advice straight from the page: "For this reason, programmers should strive to use UNION ALL instead of UNION when feasible." UNION earns its keep exactly when cycles must not loop forever: "UNION is used instead of UNION ALL to prevent the recursion from entering an infinite loop if the graph contains cycles."

LIMIT and OFFSET are your termination insurance:

```sql
WITH RECURSIVE ancestor(id,mtime) AS (
  SELECT id, mtime FROM checkin WHERE id=@BASELINE
  UNION
  SELECT derivedfrom.xfrom, checkin.mtime
  FROM ancestor, derivedfrom, checkin
  WHERE ancestor.id=derivedfrom.xto
  AND checkin.id=derivedfrom.xfrom
  ORDER BY checkin.mtime DESC
  LIMIT 20
)
SELECT * FROM checkin JOIN ancestor USING(id);
```

"The LIMIT clause, if present, determines the maximum number of rows that will ever be added to the recursive table in step 2b. Once the limit is reached, the recursion stops. A limit of zero means that no rows are ever added to the recursive table, and a negative limit means an unlimited number of rows may be added to the recursive table." And: "But the LIMIT clause will always stop the recursion. So it is good practice to always include a LIMIT clause as a safety if an upper bound on the size of the recursion is known." The documented rule, verbatim: "The OFFSET clause, if it is present and has a positive value N, prevents the first N rows from being added to the recursive table. The first N rows are still processed by the recursive-select -- they just are not added to the recursive table. Rows are not counted toward fulfilling the LIMIT until all OFFSET rows have been skipped."

MATERIALIZED hints control how the planner implements the CTE: "The "AS MATERIALIZED" and "AS NOT MATERIALIZED" forms of a common table expression are non-standard SQL syntax copied from PostgreSQL. Using MATERIALIZED or NOT MATERIALIZED after the AS keyword provides non-binding hints to the query planner about how the CTE should be implemented." With MATERIALIZED, "select-stmt will be materialized into an ephemeral table that is held in memory or in a temporary disk file." Version gate: "The MATERIALIZED and NOT MATERIALIZED hints are only available in SQLite version 3.35.0 (2021-03-12) and later."

Two structural limits worth memorizing: "The WITH clause cannot be used within a CREATE TRIGGER. The WITH clause must appear at the beginning of a top-level SELECT statement or at the beginning of a subquery."

### Step 3 -- UPSERT: INSERT ... ON CONFLICT

The core behavior, in one sentence from the docs: "UPSERT is a clause added to INSERT that causes the INSERT to behave as an UPDATE or a no-op if the INSERT would violate a uniqueness constraint." Lineage note: "UPSERT is not standard SQL. UPSERT in SQLite follows the syntax established by PostgreSQL, with generalizations."

The syntax between the keywords has a name: "The syntax in between the "ON CONFLICT" and "DO" keywords is called the "conflict target". The conflict target specifies a uniqueness constraint that will trigger the upsert." You get exactly one free omission: "The conflict target may be omitted on the last ON CONFLICT clause in the INSERT statement, but is required for all other ON CONFLICT clauses." When a conflict fires: "If the insert operation would cause the conflict target uniqueness constraint to fail, then the insert is omitted and the corresponding DO NOTHING or DO UPDATE operation is performed instead."

Multiple clauses chain in order: "The ON CONFLICT clauses are checked in the order specified. If the last ON CONFLICT clause omits the conflict target, then it will fire if any uniqueness constraint fails which is not captured by prior ON CONFLICT clauses." And: "Only a single ON CONFLICT clause, specifically the first ON CONFLICT clause with a matching conflict target, may run for each row of the INSERT."

Which constraints count: "The UPSERT processing happens only for uniqueness constraints." A uniqueness constraint is "an explicit UNIQUE or PRIMARY KEY constraint within the CREATE TABLE statement, or a unique index." Everything else stays untouched: "UPSERT does not intervene for failed NOT NULL, CHECK, or foreign key constraints or for constraints that are implemented using triggers."

The excluded. pseudo-table is how you reach the would-be-inserted values. "Column names in the expressions of a DO UPDATE refer to the original unchanged value of the column, before the attempted INSERT. To use the value that would have been inserted had the constraint not failed, add the special "excluded." table qualifier to the column name."

```sql
CREATE TABLE phonebook(name TEXT PRIMARY KEY, phonenumber TEXT);
INSERT INTO phonebook(name,phonenumber) VALUES('Alice','704-555-1212')
ON CONFLICT(name) DO UPDATE SET phonenumber=excluded.phonenumber;
```

You can also gate the update with WHERE. "Note that the DO UPDATE clause acts only on the single row that experienced the constraint error during INSERT. It is not necessary to include a WHERE clause that restricts the action to that one row. The only use for the WHERE clause at the end of the DO UPDATE is to optionally change the DO UPDATE into a no-op depending on the original and/or new values."

```sql
INSERT INTO phonebook2(name,phonenumber,validDate)
VALUES('Alice','704-555-1212','2018-05-08')
ON CONFLICT(name) DO UPDATE SET
phonenumber=excluded.phonenumber,
validDate=excluded.validDate
WHERE excluded.validDate>phonebook2.validDate;
```

Parsing ambiguity is real when the INSERT feeds itself from a SELECT. "When the INSERT statement to which the UPSERT is attached takes its values from a SELECT statement, there is a potential parsing ambiguity. The parser might not be able to tell if the "ON" keyword is introducing the UPSERT or if it is the ON clause of a join. To work around this, the SELECT statement should always include a WHERE clause, even if that WHERE clause is just "WHERE true"."

```sql
INSERT INTO t1 SELECT * FROM t2 WHERE true
ON CONFLICT(x) DO UPDATE SET y=excluded.y;
```

Practical convention for partial unique indexes: the conflict target grammar accepts a WHERE expression right after the indexed column -- ON CONFLICT (indexed-column) WHERE expr -- which pins the upsert to one specific partial unique index instead of every unique constraint on the table.

UPSERT versus INSERT OR REPLACE. The INSERT documentation frames REPLACE as a conflict-resolution algorithm: "The initial "INSERT" keyword can be replaced by "REPLACE" or "INSERT OR action" to specify an alternative constraint conflict resolution algorithm to use during that one INSERT command." and "For compatibility with MySQL, the parser allows the use of the single keyword REPLACE as an alias for "INSERT OR REPLACE"." Practical convention: INSERT OR REPLACE resolves the conflict by replacing the pre-existing row, while ON CONFLICT DO UPDATE edits the existing row in place and can reference both the old values and the excluded. new values. Choose REPLACE when you want the row swapped, UPSERT when you want the row updated.

Version history: "UPSERT syntax was added to SQLite with version 3.24.0 (2018-06-04)." and "The syntax was generalized to permit multiple ON CONFLICT clauses and to allow DO UPDATE resolution without a conflict target in SQLite version 3.35.0 (2021-03-12)."

## Clauses and Functions Reference Table

| Item | What it does | Version note |
|------|--------------|--------------|
| OVER clause | Makes a function a window function; carries the window-defn | 3.25.0 (2018-09-15) |
| PARTITION BY | Divides rows into partitions; omit it and the whole result set is one partition | 3.25.0 |
| frame-spec | ROWS, RANGE, or GROUPS windows with explicit boundaries | 3.25.0 (ROWS/RANGE); 3.28.0 (GROUPS) |
| EXCLUDE | CURRENT ROW, GROUP, TIES, or NO OTHERS | 3.28.0 (2019-04-16) |
| GROUPS frame | Frames over peer groups instead of row counts | 3.28.0 |
| WINDOW clause | Names a window-defn for reuse inside one SELECT | 3.25.0 |
| FILTER (WHERE ...) | Filters rows feeding an aggregate window function | 3.30.0 (2019-10-04); syntax error on built-in window functions |
| row_number(), rank(), dense_rank() | Sequential row numbers (no gaps), peer rank with gaps, peer rank without gaps | 3.25.0 |
| percent_rank(), cume_dist(), ntile(N) | Distribution-style window functions | 3.25.0 |
| lag(), lead() | Previous/next row value with optional offset and default | 3.25.0 |
| first_value(), last_value(), nth_value() | Frame-aware positional functions that honor frame-spec | 3.25.0 |
| WITH | Prepends a common table expression to a top-level SELECT or subquery | 3.8.3 (2014-02-03) |
| WITH RECURSIVE | Enables hierarchical and graph queries via queue-based recursion | 3.8.3 (2014-02-03); two or more recursive terms added in 3.34.0 (2020-12-01) |
| AS MATERIALIZED / AS NOT MATERIALIZED | Non-binding planner hints; MATERIALIZED builds an ephemeral table | 3.35.0 (2021-03-12) |
| LIMIT / OFFSET in recursive CTE | Caps rows added to the recursive table; the first N rows are still processed by the recursive-select but are not added to the recursive table | Documented with WITH RECURSIVE (no separate release version cited) |
| ON CONFLICT (target) | Names the uniqueness constraint that triggers the upsert | 3.24.0 (2018-06-04) |
| DO NOTHING / DO UPDATE SET | No-op path or in-place update of the conflicting row | 3.24.0 |
| excluded. qualifier | References the value that would have been inserted | 3.24.0 |
| WHERE true after SELECT | Resolves ON parsing ambiguity when INSERT feeds from SELECT | 3.24.0+ (documented workaround) |

## Common Failure Modes & Practical Fixes

| Failure mode | What actually happens | Fix |
|--------------|----------------------|-----|
| FILTER on a built-in window function | Syntax error -- FILTER is only for aggregate window functions | Move FILTER onto an aggregate like group_concat, or drop it |
| Expecting frame-spec to move rank() | Most built-in window functions ignore the frame-spec | Use first_value(), last_value(), or nth_value() when the frame must matter |
| Recursive CTE on a cyclic graph with UNION ALL | Rows repeat forever and the recursion never terminates | Use UNION so identical rows are discarded, and/or add LIMIT |
| Recursion with no terminating WHERE | Queue never drains | Add a WHERE bound; remember the LIMIT clause will always stop the recursion |
| INSERT ... SELECT ... ON CONFLICT without WHERE | Parser ambiguity between UPSERT ON and join ON | Add WHERE true (or a real WHERE clause) to the SELECT |
| UPSERT on a virtual table | Does not work at all | Use a regular table, or handle conflicts manually |
| NOT NULL, CHECK, or FK violation | UPSERT does not intervene | Fix the constraint data; UPSERT only handles uniqueness constraints |
| DO UPDATE hits a new constraint violation | Resolution is always ABORT; the whole INSERT rolls back | Ensure the updated values satisfy all constraints |
| MATERIALIZED hint on old SQLite | Hint unavailable before 3.35.0 | Upgrade, or drop the hint and let the planner decide |
| WITH inside CREATE TRIGGER | Not allowed | Restructure: the WITH clause belongs in a top-level SELECT or subquery |
| Omitting PARTITION BY by accident | Whole result set becomes one partition | State the partition columns explicitly |

## Sources

- https://www.sqlite.org/windowfunctions.html -- accessed 2026-12-17
- https://www.sqlite.org/lang_with.html -- accessed 2026-12-17
- https://www.sqlite.org/lang_upsert.html -- accessed 2026-12-17
- https://www.sqlite.org/lang_insert.html -- accessed 2026-12-17
- https://www.sqlite.org/changes.html -- accessed 2026-12-17
- https://www.sqlite.org/lang_aggfunc.html -- accessed 2026-12-17

*Published by AllieCat Productions (online digital publishing & tools).*
