---
title: "SQLite Transactions, Savepoints, Triggers and Views: A Practical Cookbook"
date: "2026-12-17"
lane: "06"
slug: "sqlite-transactions-savepoints-triggers-views-cookbook"
author: "AllieCat Productions"
description: "A hands-on SQLite cookbook: BEGIN transactions, nested SAVEPOINTs, trigger timing with RAISE codes, and read-only views with INSTEAD OF triggers."
tags: ["sqlite", "database", "sql", "transactions", "triggers", "views"]
draft: false
categories: ["Local Agent Stacks"]
review_passes: 3
---

# SQLite Transactions, Savepoints, Triggers and Views: A Practical Cookbook

SQLite packs four data-integrity and abstraction pillars into one small engine: transactions, savepoints for nesting, triggers, and views. This cookbook walks through each pillar with runnable snippets pulled straight from the official sqlite.org language reference. Everything below is grounded in those pages; where a note goes beyond the documented text, it is labelled as a practical convention.

## Transactions: BEGIN, COMMIT, END, and ROLLBACK

SQLite treats all work as transactions. From the transaction reference page: "No reads or writes occur except within a transaction." You start one with BEGIN and end it with COMMIT (or its synonym END), or throw it away with ROLLBACK:

```sql
BEGIN;
INSERT INTO logs (event) VALUES ('nightly job started');
UPDATE jobs SET status = 'running' WHERE id = 1;
COMMIT;
```

BEGIN accepts three type keywords that control how locks are acquired:

- DEFERRED (the default) starts as a read transaction and upgrades lazily when a write happens.
- IMMEDIATE grabs the write lock right away.
- EXCLUSIVE and IMMEDIATE are the same in WAL mode, but in other journaling modes, EXCLUSIVE prevents other database connections from reading the database while the transaction is underway.

The upgrade path is where BEGIN IMMEDIATE earns its keep. The reference explains it directly: "If a write statement occurs while a read transaction is active, then the read transaction is upgraded to a write transaction if possible. If some other database connection has already modified the database or is already in the process of modifying the database, then upgrading to a write transaction is not possible and the write statement will fail with SQLITE_BUSY." Starting with BEGIN IMMEDIATE means you find out about lock contention at the BEGIN line instead of halfway through a batch of writes -- practical convention, not a verbatim SQLite phrase. The cost of that eagerness: "The BEGIN IMMEDIATE might fail with SQLITE_BUSY if another write transaction is already active on another database connection."

One structural rule from the same page: "Transactions created using BEGIN...COMMIT do not nest. For nested transactions, use the SAVEPOINT and RELEASE commands."

## Nested Transactions with SAVEPOINT

Savepoints are SQLite's named, nestable transactions. The savepoint page puts it plainly: "SAVEPOINTs are a method of creating transactions, similar to BEGIN and COMMIT, except that the SAVEPOINT and RELEASE commands are named and may be nested." Two more documented facts: "The SAVEPOINT command starts a new transaction with a name." and "The transaction names need not be unique."

The three commands you need:

```sql
BEGIN;
SAVEPOINT before_batch;
INSERT INTO rows VALUES (1);
SAVEPOINT inner;
INSERT INTO rows VALUES (2);
ROLLBACK TO inner;      -- revert to inner; inner stays active
RELEASE before_batch;   -- commit everything since before_batch
COMMIT;
```

The detail that trips people up is what ROLLBACK TO leaves behind. The docs are explicit: "Note that unlike that plain ROLLBACK command (without the TO keyword) the ROLLBACK TO command does not cancel the transaction. Instead of cancelling the transaction, the ROLLBACK TO command restarts the transaction again at the beginning." In other words, after ROLLBACK TO inner the savepoint inner is still active and can be rolled back to again or released later. Plain ROLLBACK, by contrast, ends the whole transaction.

Practical convention (not a documented rule): think of each SAVEPOINT as a checkpoint you can jump back to without leaving the outer transaction, and of RELEASE as cashing in the work up to that point while the transaction keeps running.

## Triggers: BEFORE, AFTER, and INSTEAD OF

A trigger is SQL that fires automatically on a table event. The syntax assembled from the trigger reference page:

```sql
CREATE TRIGGER audit_price
AFTER UPDATE OF price ON products
FOR EACH ROW WHEN NEW.price <> OLD.price
BEGIN
  INSERT INTO price_history (product_id, old_price, new_price, changed_at)
  VALUES (OLD.id, OLD.price, NEW.price, datetime('now'));
END;
```

The timing keyword can be BEFORE, AFTER, or INSTEAD OF, and the event can be DELETE, INSERT, or UPDATE (UPDATE can name specific columns with OF column-name). Row-by-row firing comes from FOR EACH ROW. The reference defines it this way: "FOR EACH ROW implies that the SQL statements specified in the trigger may be executed (depending on the WHEN clause) for each database row being inserted, updated or deleted by the statement causing the trigger to fire."

Inside the trigger body, OLD and NEW give you access to the row: "Both the WHEN clause and the trigger actions may access elements of the row being inserted, deleted or updated using references of the form "NEW. column-name" and "OLD. column-name", where column-name is the name of a column from the table that the trigger is associated with."

UPDATE, DELETE, and INSERT statements inside trigger bodies are not full-strength SQL. The page lists the restrictions: "The UPDATE, DELETE, and INSERT statements within triggers do not support the full syntax for UPDATE, DELETE, and INSERT statements." The name of the table being modified "must be an unqualified table name" -- just tablename, not database.tablename -- and for non-TEMP triggers, "the table to be modified or queried must exist in the same database as the table or view to which the trigger is attached."

BEFORE triggers carry a documented warning: "If a BEFORE UPDATE or BEFORE DELETE trigger modifies or deletes a row that was to have been updated or deleted, then the result of the subsequent update or delete operation is undefined."

Recursive firing is opt-in. The pragma reference describes it this way: PRAGMA recursive_triggers can "Query, set, or clear the recursive trigger capability. Changing the recursive_triggers setting affects the execution of all statements prepared using the database connection, including those prepared before the setting was changed." As for CTEs inside trigger bodies, the trigger reference page is explicit: "Common table expressions are not supported directly by statements inside of triggers but may be embedded within sub-selects used by statements inside of triggers."

## The RAISE() Conflict Codes

RAISE() lets a trigger bail out with a specific conflict-handling behaviour. The documented mechanics: "When one of RAISE(ROLLBACK,...), RAISE(ABORT,...) or RAISE(FAIL,...) is called during trigger-program execution, the specified ON CONFLICT processing is performed and the current query terminates. An error code of SQLITE_CONSTRAINT is returned to the application, along with the specified error message."

Four codes appear in the RAISE syntax, so here is what each one carries:

| Code | Behaviour when raised inside a trigger |
| --- | --- |
| ROLLBACK | ON CONFLICT processing runs, the current query terminates, SQLITE_CONSTRAINT plus the message is returned |
| ABORT | ON CONFLICT processing runs, the current query terminates, SQLITE_CONSTRAINT plus the message is returned |
| FAIL | ON CONFLICT processing runs, the current query terminates, SQLITE_CONSTRAINT plus the message is returned |
| IGNORE | The remainder of the current trigger program, the statement that caused the trigger program to execute and any subsequent trigger programs that would have been executed are abandoned; no database changes are rolled back |

## Views: Read-Only by Design

A view is a named SELECT. The syntax from the view reference page is `CREATE [TEMP | TEMPORARY] VIEW [IF NOT EXISTS] [schema-name.]view-name [(column-name, ...)] AS select-stmt` -- note that the parenthesized list after the view name is a column-name list, not a parameter list; SQLite views take no parameters.

The core constraint is quoted straight from the page: "Views are read-only in SQLite. However, in many cases you can use an INSTEAD OF trigger on the view to accomplish the same thing." Put another way on the same page: "You cannot DELETE, INSERT, or UPDATE a view."

The standard pattern is to pair a view with INSTEAD OF triggers that write through to the underlying table:

```sql
CREATE VIEW active_products AS
SELECT id, name, price FROM products WHERE discontinued = 0;

CREATE TRIGGER active_products_insert
INSTEAD OF INSERT ON active_products
BEGIN
  INSERT INTO products (id, name, price, discontinued)
  VALUES (NEW.id, NEW.name, NEW.price, 0);
END;
```

TEMP views work exactly like main views but live for the connection only, which makes them handy for throwaway reporting queries that should not pollute the schema.

## Quick Reference

Eleven constructs, one line each:

| Construct | What it does |
| --- | --- |
| BEGIN [DEFERRED \| IMMEDIATE \| EXCLUSIVE] | Starts a transaction; the keyword picks how locks are taken |
| COMMIT | Ends the transaction and makes it permanent |
| END | Synonym for COMMIT |
| ROLLBACK | Throws the transaction away |
| SAVEPOINT name | Opens a named, nestable transaction |
| RELEASE SAVEPOINT name | Commits work back to the named savepoint |
| ROLLBACK TO SAVEPOINT name | Reverts to the savepoint and keeps it active |
| CREATE TRIGGER ... BEFORE/AFTER/INSTEAD OF | Runs SQL automatically on a table event |
| CREATE TEMP TRIGGER | Trigger scoped to the current connection |
| CREATE VIEW | Named, read-only query |
| CREATE TEMP VIEW | Connection-scoped view |

## Sources

- [Transaction Control](https://www.sqlite.org/lang_transaction.html) (accessed 2026-12-18)
- [Savepoints](https://www.sqlite.org/lang_savepoint.html) (accessed 2026-12-18)
- [CREATE TRIGGER](https://www.sqlite.org/lang_createtrigger.html) (accessed 2026-12-18)
- [CREATE VIEW](https://www.sqlite.org/lang_createview.html) (accessed 2026-12-18)
- [PRAGMA](https://www.sqlite.org/pragma.html) (accessed 2026-12-18)

*Published by AllieCat Productions (online digital publishing & tools).*
