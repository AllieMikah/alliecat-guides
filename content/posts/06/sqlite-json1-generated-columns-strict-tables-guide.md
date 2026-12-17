---
title: "SQLite JSON1, Generated Columns & STRICT Tables Guide: Safe Schema & Fast Indexing"
date: "2026-12-17"
lane: "06"
slug: "sqlite-json1-generated-columns-strict-tables-guide"
author: "AllieCat Productions"
description: "Use SQLite JSON1, generated columns, and STRICT tables to validate JSON payloads, auto-index computed fields, and reject type drift with safe schemas."
tags: ["sqlite", "json1", "generated-columns", "strict-tables", "indexes", "schema-design"]
draft: false
categories: ["Local Agent Stacks"]
review_passes: 3
---

# SQLite JSON1, Generated Columns & STRICT Tables Guide: Safe Schema & Fast Indexing

SQLite stores JSON as ordinary text, and since version 3.38.0 the JSON1 extension ships by default. The official docs describe three tools that work together well: the JSON1 operators for pulling values out of a payload, generated columns that compute derived fields automatically, and STRICT tables that force every column to carry an honest datatype. This guide shows how to combine all three into one schema that validates on insert, indexes computed fields, and rejects type drift.

## Quick Copy-Paste Summary / Deliverable

```sql
CREATE TABLE events (
  id INTEGER PRIMARY KEY,
  payload TEXT NOT NULL CHECK (json_valid(payload)),
  status TEXT GENERATED ALWAYS AS (payload ->> '$.status') VIRTUAL,
  amount REAL GENERATED ALWAYS AS (payload ->> '$.amount') STORED
) STRICT;

CREATE INDEX idx_events_status ON events(status);
CREATE INDEX idx_events_amount ON events(amount);

SELECT id, status, amount
FROM events
WHERE status = 'active' AND amount > 100.0;
```

The `CHECK (json_valid(payload))` constraint rejects malformed JSON at insert time. That pairing is a practical schema convention rather than a single documented feature: `json_valid()` is the documented JSON1 validation function, and STRICT tables document that CHECK constraints work the same, so the convention stands on documented parts. The `->>` operator pulls a real SQL value out of the JSON text, so `status` compares cleanly against the string `'active'`. Indexing the generated columns is expected query-planner behavior from the documented index rules: an index over a VIRTUAL generated column is an expression index, an index over a STORED generated column is an ordinary index, and `EXPLAIN QUERY PLAN` can confirm `SEARCH ... USING INDEX` for your own table size and predicates. Per the docs, "CHECK constraints work the same. NOT NULL constraints work the same." in a STRICT table, so all three tools compose without surprises.

## JSON Operators & Column Modes Comparison

The official json1.html page states the core difference verbatim: "The -> operator returns a text JSON representation of the selected subcomponent or NULL if that subcomponent does not exist. The ->> operator returns an SQL TEXT, INTEGER, REAL, or NULL value that represents the selected subcomponent, or NULL if the subcomponent does not exist." It adds: "The difference is that -> always returns a JSON representation of that subcomponent and the ->> operator always returns an SQL representation of that subcomponent."

For the general function form, the docs state: "A call to json_extract() with two arguments will return a JSON representation of the subcomponent if and only if the subcomponent is a JSON array or object, and will return an SQL representation of the subcomponent if the subcomponent is a JSON null, string, or numeric value." Validation comes from json_valid: "The json_valid(X,Y) function returns 1 if the argument X is well-formed JSON, or returns 0 if X is not well-formed." The right-hand operand of `->` and `->>` can be a full JSON path expression, or, "For compatibility with PostgreSQL, the -> and ->> operators also accept an alphanumeric text object label or integer array index as their right-hand operand. If the right operand is an alphanumeric text label X, then it is interpreted as the JSON path '$.X'."

| Tool | What it does | Key detail |
| --- | --- | --- |
| `->` | Returns the JSON text representation of the selected subcomponent | JSON strings keep their quotes: `"active"` |
| `->>` | Returns an SQL TEXT, INTEGER, REAL, or NULL value | Strings arrive as plain SQL text: `active` |
| `json_extract()` | Returns JSON representation only for arrays/objects, SQL representation for null/string/numeric | General form, accepts multiple paths |
| `VIRTUAL` column | Value computed when read; uses more CPU cycles when being read | Default when the keyword is omitted; can be added via ALTER TABLE ADD COLUMN |
| `STORED` column | Value computed when the row is written; takes up space in the database file | Cannot be added via ALTER TABLE ADD COLUMN |
| `STRICT` table | Every column must declare a datatype from INT, INTEGER, REAL, TEXT, BLOB, ANY | Raises SQLITE_CONSTRAINT_DATATYPE on lossy inserts |

The docs also note an indexing consequence that matters for query speed: "Generated columns can participate in indexes, just like ordinary columns. An index that uses STORED generated columns is just an ordinary index, but an index that uses one or more VIRTUAL generated columns is an expression index."

## Exact Configuration / Step-by-Step Walkthrough

1. **Enable STRICT per table.** "SQLite supports a strict typing mode, as of version 3.37.0 (2021-11-27), that is enabled separately for each table." Add the `STRICT` keyword after the closing parenthesis of the CREATE TABLE statement.
2. **Declare every column datatype.** "Every column definition must specify a datatype for that column. The freedom to specify a column without a datatype is removed." The allowed names are exactly `INT`, `INTEGER`, `REAL`, `TEXT`, `BLOB`, `ANY`. The docs add: "No other datatype names are allowed, though new types might be added in future releases of SQLite."
3. **Guard the JSON payload with CHECK.** Use `payload TEXT NOT NULL CHECK (json_valid(payload))` so every stored payload is well-formed JSON. This is a practical convention built on the documented json_valid() behavior; the docs confirm CHECK constraints work identically in STRICT tables.
4. **Add generated columns.** "If the trailing 'VIRTUAL' or 'STORED' keyword is omitted, then VIRTUAL is the default." Choose VIRTUAL when you only need the value at query time, STORED when you want it physically persisted: "The value of a VIRTUAL column is computed when read, whereas the value of a STORED column is computed when the row is written. STORED columns take up space in the database file, whereas VIRTUAL columns use more CPU cycles when being read."
5. **Index the generated columns.** `CREATE INDEX idx_events_status ON events(status);` -- a VIRTUAL-based index is an expression index; a STORED-based index is an ordinary index. Either way the WHERE clause is expected to take the documented index path; `EXPLAIN QUERY PLAN` can confirm `SEARCH ... USING INDEX` for your own table size and predicates.
6. **Query with `->>`.** Because `->>` returns SQL values, `WHERE status = 'active'` compares text to text. Use `->` only when you want the raw JSON text of a sub-object or array.
7. **Verify the schema.** Run `PRAGMA integrity_check` or `PRAGMA quick_check`. The docs state these commands "check the type of the content of all columns in STRICT tables and show errors if anything is amiss."

Constraints compose freely: "Generated columns may have NOT NULL, CHECK, and UNIQUE constraints, and foreign key constraints, just like ordinary columns." One alias note from the docs: "An INTEGER PRIMARY KEY column is an alias for the rowid, but an INT PRIMARY KEY column is not."

## Common Failure Modes & Practical Fixes

| Failure mode | What happens | Practical fix |
| --- | --- | --- |
| Comparing `->` output with a SQL string | `payload -> '$.status' = 'active'` fails because `->` keeps JSON quotes: the value is `"active"` | Use `->>` for SQL-level comparisons; keep `->` for JSON text output |
| Non-deterministic function in a generated column | Generated column expressions "may only use scalar deterministic functions", so `random()` or `datetime('now')` expressions drift or are rejected per expression rules | Use deterministic expressions; recompute via UPDATE when needed |
| `VARCHAR` or `BOOLEAN` in a STRICT table | Neither name is in the allowed set INT/INTEGER/REAL/TEXT/BLOB/ANY, so CREATE TABLE fails | Declare `TEXT` or `INTEGER`; store `1`/`0` for booleans |
| DEFAULT clause on a generated column | "Generated columns may not have a default value (they may not use the 'DEFAULT' clause)." | Drop DEFAULT; the AS expression is always the value |
| Adding a STORED column later | "It is not possible to ALTER TABLE ADD COLUMN a STORED column." | Add a VIRTUAL column instead, or recreate the table |
| Generated column in a PRIMARY KEY | "Generated columns may not be used as part of the PRIMARY KEY." | Keep the PRIMARY KEY on a regular column |
| JSON5 input rejected by json_valid | Default flags require canonical RFC-8259 JSON | Call `json_valid(X,2)` to accept JSON5 extensions |

A practical convention worth stating plainly: mixing `->` and `->>` in the same query is fine, but pick one style per column in generated columns so index behavior stays predictable. The docs confirm the underlying mechanics -- "SQLite attempts to coerce the data into the appropriate type using the usual affinity rules, as PostgreSQL, MySQL, SQL Server, and Oracle all do. If the value cannot be losslessly converted in the specified datatype, then an SQLITE_CONSTRAINT_DATATYPE error is raised."

## Sources

- SQLite JSON1 extension documentation: https://www.sqlite.org/json1.html (accessed 2026-12-17)
- SQLite Generated Columns documentation: https://www.sqlite.org/gencol.html (accessed 2026-12-17)
- SQLite STRICT Tables documentation: https://www.sqlite.org/stricttables.html (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
