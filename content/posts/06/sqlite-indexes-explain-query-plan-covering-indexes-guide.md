---
title: "SQLite Indexes & EXPLAIN QUERY PLAN Guide: Composite, Covering, Partial & Expression Indexes"
date: "2026-12-17"
lane: "06"
slug: "sqlite-indexes-explain-query-plan-covering-indexes-guide"
author: "AllieCat Productions"
description: "SQLite indexes and EXPLAIN QUERY PLAN explained: composite, covering, partial, and expression indexes with copy-paste SQL and EQP diagnosis tips."
tags: ["sqlite", "indexes", "sql", "query-planner", "database", "performance"]
draft: false
categories: ["Local Agent Stacks"]
review_passes: 3
---

# SQLite Indexes & EXPLAIN QUERY PLAN Guide: Composite, Covering, Partial & Expression Indexes

SQLite gives you five practical index shapes: single-column, composite, covering, partial, and expression. This guide shows you how to read the query plan with EXPLAIN QUERY PLAN, which documented rules decide whether an index gets used, and the practical schema conventions that make indexes actually fire. All examples use generic tables (orders, events, items) and official sqlite.org documentation.

## Quick Copy-Paste Summary / Deliverable

Copy-paste schema and indexes:

```sql
CREATE TABLE orders (
  id INTEGER PRIMARY KEY,
  customer_id INTEGER NOT NULL,
  status TEXT NOT NULL,
  total_cents INTEGER NOT NULL,
  created_at TEXT NOT NULL
);

CREATE TABLE events (
  id INTEGER PRIMARY KEY,
  order_id INTEGER NOT NULL,
  kind TEXT NOT NULL,
  payload TEXT
);

CREATE TABLE items (
  id INTEGER PRIMARY KEY,
  order_id INTEGER NOT NULL,
  sku TEXT NOT NULL,
  qty INTEGER NOT NULL
);

CREATE INDEX idx_events_order ON events(order_id);
CREATE INDEX idx_orders_status_created ON orders(status, created_at);
CREATE INDEX idx_orders_cover ON orders(customer_id, status, total_cents);
CREATE INDEX idx_orders_open ON orders(id) WHERE status = 'open';
CREATE INDEX idx_items_sku_upper ON items(UPPER(sku));
```

Copy-paste EXPLAIN QUERY PLAN diagnostics:

```sql
EXPLAIN QUERY PLAN SELECT id, kind FROM events WHERE order_id = 42;
EXPLAIN QUERY PLAN SELECT id FROM orders WHERE status = 'open' AND created_at > '2026-01-01';
EXPLAIN QUERY PLAN SELECT customer_id, total_cents FROM orders WHERE customer_id = 42;
EXPLAIN QUERY PLAN SELECT id FROM orders WHERE status = 'open'; -- composite idx_orders_status_created wins in this full schema (see Observed EQP below)
EXPLAIN QUERY PLAN SELECT id FROM items WHERE UPPER(sku) = 'ABC-123';
EXPLAIN QUERY PLAN SELECT * FROM orders ORDER BY created_at;
```

Read the detail column: SCAN means a full-table scan; SEARCH means only a subset of the rows are visited; USING COVERING INDEX means the query reads only from the index; USE TEMP B-TREE FOR ORDER BY means SQLite is sorting with a temporary B-tree.

### Observed EQP output (live check, sqlite3 3.54.0)

Running the schema above in `sqlite3 :memory:` and executing the six diagnostics in order produces:

```text
QUERY PLAN
`--SEARCH events USING INDEX idx_events_order (order_id=?)
QUERY PLAN
`--SEARCH orders USING COVERING INDEX idx_orders_status_created (status=? AND created_at>?)
QUERY PLAN
`--SEARCH orders USING COVERING INDEX idx_orders_cover (customer_id=?)
QUERY PLAN
`--SEARCH orders USING COVERING INDEX idx_orders_status_created (status=?)
QUERY PLAN
`--SEARCH items USING COVERING INDEX idx_items_sku_upper (<expr>=?)
QUERY PLAN
|--SCAN orders
`--USE TEMP B-TREE FOR ORDER BY
```

Reading them in order: the single-column index on events serves the order_id equality (SEARCH); the composite (status, created_at) serves the equality-plus-range query as a covering index; the covering index serves the customer_id query without touching the table; the expression index fires on the exact UPPER(sku) expression (note the `<expr>=?` token shape); and the bare ORDER BY created_at has no index whose scan order matches, so SQLite sorts with a temporary B-tree.

Two planner behaviors worth internalizing:

- When several indexes can serve a query, the planner picks one. For `SELECT id FROM orders WHERE status = 'open'` both idx_orders_status_created and the partial index idx_orders_open qualify, and the live planner (3.54.0, with and without ANALYZE over 5,000 rows) picks the composite: a SEARCH on (status=?) beats a SCAN of the partial index. The partial index shows its SCAN shape when it is the only candidate -- on a table where it is the sole index, `EXPLAIN QUERY PLAN SELECT id FROM t WHERE status = 'open'` reports `SCAN t USING COVERING INDEX i_open` (a full scan of the index, because every entry already satisfies the partial WHERE).
- Equality on an INTEGER PRIMARY KEY column goes straight to the rowid: `WHERE status = 'open' AND id = 7` reports `SEARCH orders USING INTEGER PRIMARY KEY (rowid=?)`, because id is the rowid alias and a rowid equality is the most direct access path.

## Exact Configuration / Step-by-Step Walkthrough

### Step 1: Documented query planner rules

From the official documentation (sqlite.org, accessed 2026-12-17):

1. EQP vocabulary. The detail column of every EXPLAIN QUERY PLAN record begins with SCAN (a full-table scan, including cases where SQLite iterates through all records in a table in an order defined by an index) or SEARCH (only a subset of the table rows are visited). A SEARCH record can show USING INDEX for a plain index or USING COVERING INDEX when the query reads only indexed columns. Sorting that needs a temporary B-tree shows USE TEMP B-TREE FOR ORDER BY (or GROUP BY, or DISTINCT). OR-connected WHERE terms can produce MULTI-INDEX OR.
2. Composite indexes. In a multi-column index the left-most column is the primary key used for ordering the rows in the index; each following column breaks ties in the columns before it. Multi-column indexes only work when the constraint terms in the WHERE clause are AND-connected. A WHERE clause that is an equality constraint on the left-most column of the index makes matching rows adjacent, so an ORDER BY can be satisfied by scanning the index instead of a separate sort step.
3. Index choice and statistics. When several indexes could serve a query, SQLite chooses between them; if ANALYZE has been run, SQLite uses the gathered statistics to prefer the index that normally narrows the search down the most.
4. Prefix rule of thumb (documented). Your schema should never contain two indices where one index is a prefix of the other; drop the index with fewer columns, because the longer index still serves the shorter pattern efficiently.
5. Partial indexes. Let X be the WHERE clause expression of the partial index and W be the WHERE clause of the query. The query may use the partial index if W implies X. SQLite checks two simple rules: (1) if W is AND-connected terms and X is OR-connected terms, and any term of W appears as a term of X, the index is usable; (2) the terms in W and X must match exactly.
6. Expression indexes. An index can be built on an expression. Restrictions: the expression may only refer to columns of the table being indexed; function calls must be deterministic (output always determined completely by input parameters, so random() will not work well, and sqlite_version() is not constant across connections); application-defined functions are non-deterministic by default unless registered with the SQLITE_DETERMINISTIC flag. The indexed expression must appear in the WHERE clause or ORDER BY clause of a query exactly as it is written in the CREATE INDEX statement -- the query planner does not do algebra.

### Index Type Comparison Table

| Index type | Definition pattern | Documented usage condition | EQP signal |
|---|---|---|---|
| Single-column | CREATE INDEX i ON t(col) | Equality or range constraint on col; ORDER BY col can be served by the index | SEARCH t USING INDEX i |
| Composite | CREATE INDEX i ON t(a, b, c) | AND-connected constraints; left-most column orders the index, later columns break ties | SEARCH t USING INDEX i (a=? AND b=?) |
| Covering | Index includes every column the query reads | Query reads only indexed columns | SEARCH t USING COVERING INDEX i |
| Partial | CREATE INDEX i ON t(col) WHERE cond | Query WHERE implies index WHERE; terms must match exactly | SEARCH t USING INDEX i (or SCAN t USING COVERING INDEX i when sole candidate) |
| Expression | CREATE INDEX i ON t(expr) | Deterministic expr; query repeats expr exactly in WHERE or ORDER BY | SEARCH t USING INDEX i (expr=?) |

The EQP signal column lists the token shapes documented in the sqlite.org EXPLAIN QUERY PLAN reference (SCAN, SEARCH, USING INDEX, USING COVERING INDEX, USE TEMP B-TREE). They are documented token shapes, not fixed per-version output: which tokens appear depends on the SQLite version, the indexes available, and whether ANALYZE statistics exist.

### Step 2: Practical schema tuning conventions

These are practical SQLite schema conventions, not SQLite engine requirements:

- Put equality columns before range columns in a composite index. A range constraint stops the index from seeking further right, so ordering (status, created_at) serves status = 'open' AND created_at > ... better than (created_at, status).
- Widen an index you already maintain into a covering index when queries read only a few columns.
- Use a partial index for a hot subset (for example WHERE status = 'open') to keep the index small and fast, and check EXPLAIN QUERY PLAN to confirm a wider composite index is not chosen ahead of it.
- Run ANALYZE after meaningful data changes so the planner has statistics to choose between candidate indexes.

## Common Failure Modes & Practical Fixes

| Failure mode | Symptom in EQP | Practical fix | Source |
|---|---|---|---|
| Range column placed before equality column in the composite index | Index exists but plan shows SCAN or only partial SEARCH use | Reorder the index so equality columns come first: CREATE INDEX i ON t(status, created_at) | This guide |
| Indexed column wrapped in LOWER() with no matching expression index | WHERE LOWER(sku) = ... does not use the plain index on sku | Create the expression index on LOWER(sku) and write the query with the same expression | This guide |
| Partial index ignored because query WHERE does not imply index WHERE | Plan shows SCAN even though the partial index exists | Make query terms match the index WHERE terms exactly (AND in query, OR in index) | This guide |
| USE TEMP B-TREE FOR ORDER BY on a large sort | Detail column shows USE TEMP B-TREE FOR ORDER BY | Add an index on the ORDER BY column(s) so the scan order matches the sort | This guide |

## Sources

- https://www.sqlite.org/queryplanner.html (accessed 2026-12-17)
- https://www.sqlite.org/eqp.html (accessed 2026-12-17)
- https://www.sqlite.org/partialindex.html (accessed 2026-12-17)
- https://www.sqlite.org/expridx.html (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
