---
title: "SQLite FTS5 Full-Text Search & BM25 Ranking: Copy-Paste Schema, Sync Triggers & Query Recipes"
date: "2026-12-16"
lane: "06"
slug: "sqlite-fts5-bm25-search-guide"
author: "AllieCat Productions"
description: "Copy-paste SQLite FTS5 schema with external content sync triggers, tokenizer comparison, BM25 ranking recipes, snippet() and rebuild commands."
tags: ["sqlite", "fts5", "full-text-search", "bm25"]
draft: false
categories: ["Local Agent Stacks"]
review_passes: 3
---

# SQLite FTS5 Full-Text Search & BM25 Ranking: Copy-Paste Schema, Sync Triggers & Query Recipes

FTS5 is SQLite's built-in full-text search extension. It indexes your existing tables, ranks matches with BM25, and hands you excerpts you can drop straight into a UI. This guide builds the whole thing from the official SQLite FTS5 documentation only (https://www.sqlite.org/fts5.html, accessed 2026-12-16), with one generic schema you can rename and reuse.

## Quick Copy-Paste Summary / Deliverable

The complete setup in one block: a content table, an external-content FTS5 virtual table, and the three sync triggers that keep the index honest.

```sql
CREATE TABLE docs (
  id INTEGER PRIMARY KEY,
  title TEXT,
  body TEXT,
  tags TEXT
);

CREATE VIRTUAL TABLE docs_fts USING fts5(
  title,
  body,
  tags,
  content='docs',
  content_rowid='id'
);

-- Triggers to keep the FTS index up to date.
CREATE TRIGGER docs_ai AFTER INSERT ON docs BEGIN
  INSERT INTO docs_fts(rowid, title, body, tags)
  VALUES (new.id, new.title, new.body, new.tags);
END;

CREATE TRIGGER docs_ad AFTER DELETE ON docs BEGIN
  INSERT INTO docs_fts(docs_fts, rowid, title, body, tags)
  VALUES('delete', old.id, old.title, old.body, old.tags);
END;

CREATE TRIGGER docs_au AFTER UPDATE ON docs BEGIN
  INSERT INTO docs_fts(docs_fts, rowid, title, body, tags)
  VALUES('delete', old.id, old.title, old.body, old.tags);
  INSERT INTO docs_fts(rowid, title, body, tags)
  VALUES (new.id, new.title, new.body, new.tags);
END;

INSERT INTO docs (title, body, tags)
VALUES ('Getting started', 'FTS5 makes full-text search fast', 'sqlite,search');
```

The `content='docs'` option makes `docs_fts` an external content table: it indexes rows that live in `docs` instead of storing its own copy, and `content_rowid='id'` maps index rows to your primary key. The DELETE trigger uses the official `'delete'` special command -- `INSERT INTO fts(fts, rowid, ...) VALUES('delete', old...)` -- which is what actually removes a row from the index. The UPDATE trigger deletes the old row, then inserts the new one.

Search and rank:

```sql
SELECT rowid,
       title,
       snippet(docs_fts, -1, '[', ']', '...', 15) AS excerpt
FROM docs_fts
WHERE docs_fts MATCH 'search'
ORDER BY bm25(docs_fts, 10.0, 1.0);
```

## Exact Configuration / Step-by-Step Walkthrough

### Step 1: Create the external content table

Two options do all the work here:

- `content='docs'` -- the FTS5 table becomes an external content table. The index reads its text from `docs`; no duplicate storage.
- `content_rowid='id'` -- tells the index which column of `docs` holds the rowid, so index rows line up with your primary keys.

There is also a contentless variant (`content=''`), which stores no text at all and only works with the `contentless_delete=1` option if you need DELETE support. For most apps that keep their own tables, external content is the right shape.

### Step 2: Add the three sync triggers

External content tables do not update themselves. Three triggers keep them in sync:

1. `AFTER INSERT` -- plain insert of the new row into the index.
2. `AFTER DELETE` -- the `'delete'` command, passing the old values.
3. `AFTER UPDATE` -- run the `'delete'` command on the old row, then insert the new one.

Without these, rows edited directly in `docs` silently drift out of the index -- see the failure table below.

### Step 3: Pick a tokenizer

FTS5 ships four built-in tokenizers; these three cover almost every case:

| Tokenizer | What it does | Use it when |
|-----------|--------------|-------------|
| `unicode61` | The default. Splits text into tokens based on the Unicode 6.1 standard. | Most cases; sensible default tokenization for any language. |
| `porter` | Implements the Porter stemming algorithm. | You want `run`, `running`, and `runs` to match each other. |
| `trigram` | Treats each contiguous sequence of three characters as a token. | Substring matching and partial-word search; also supports LIKE-style queries efficiently. |

Tokenizers combine in the `tokenize` option, e.g. `tokenize = 'porter ascii'` (a fourth tokenizer, `ascii`, treats everything outside the ASCII range as token characters). Trigram is the one to reach for when users type fragments like `par` and expect to find `partial`.

### Step 4: Rank with bm25() and column weights

The `bm25()` function returns a real value indicating how well the current row matches the query. The better the match, the numerically smaller the value -- in practice these scores are negative numbers, so more-negative means better. Sort ascending to get best-first:

```sql
-- title weighted 10x; body weighted 1x; tags gets the default weight of 1.0
SELECT rowid, title
FROM docs_fts
WHERE docs_fts MATCH 'sqlite'
ORDER BY bm25(docs_fts, 10.0, 1.0);
```

Weights are positional: the first argument after the table name weights the leftmost column, the second weights the next, and so on. Columns you do not weight get 1.0 automatically.

For large result sets, the `rank` column is logically equivalent to `bm25()` and can be faster when sorting, particularly if the caller abandons the query before all rows are returned:

```sql
SELECT rowid, rank FROM docs_fts WHERE docs_fts MATCH 'sqlite' ORDER BY rank;
```

### Step 5: Write MATCH queries

These three forms are equivalent:

```sql
SELECT * FROM docs_fts WHERE docs_fts MATCH 'fts5';
SELECT * FROM docs_fts WHERE docs_fts = 'fts5';
SELECT * FROM docs_fts('fts5');
```

Searches are case-independent by default. The query language adds:

- Column filters: `title : sqlite` searches only the title column; `{title body} : sqlite` searches both.
- Boolean operators: `AND`, `OR`, `NOT`.
- Phrases: `"exact phrase"` in double quotes.
- NEAR groups: `NEAR (sqlite search, 5)` matches rows where both terms appear within 5 tokens.

### Step 6: Excerpts with snippet() and highlight()

`highlight()` returns the full column value with each queried term wrapped in your chosen strings:

```sql
SELECT rowid, highlight(docs_fts, 1, '<b>', '</b>') AS marked_body
FROM docs_fts WHERE docs_fts MATCH 'search';
```

`snippet()` does the same but automatically extracts a short fragment around the matches. It takes five parameters after the table name:

1. Column index to select from (numbered from zero; a negative value selects the column automatically).
2. Text to insert before each phrase match.
3. Text to insert after each phrase match.
4. Text added to the start or end of the excerpt to show it is not the full column.
5. Maximum number of tokens in the result (must be greater than zero and at most 64).

```sql
SELECT rowid, snippet(docs_fts, -1, '[', ']', '...', 15) AS excerpt
FROM docs_fts WHERE docs_fts MATCH 'search';
```

### Step 7: Maintain the index

Two special commands keep things healthy:

```sql
-- Discard the index entirely and rebuild it from the content table.
INSERT INTO docs_fts(docs_fts) VALUES('rebuild');

-- Merge the b-trees into one structure: minimum space, fastest query form.
INSERT INTO docs_fts(docs_fts) VALUES('optimize');
```

Use `rebuild` after bulk loads that bypassed the triggers, or after any direct edits to `docs`. Use `optimize` periodically to compact the index.

## Common Failure Modes & Practical Fixes

| Failure mode | Symptom | Fix | Source |
|--------------|---------|-----|--------|
| Index drift after direct edits | Rows edited in `docs` vanish from results | Run `INSERT INTO docs_fts(docs_fts) VALUES('rebuild')`; route every write path through the triggers | This guide; sqlite.org/fts5.html#external_content_table_pitfalls |
| DELETE without the 'delete' command | Old rows linger and show up as phantom results | Use `INSERT INTO docs_fts(docs_fts, rowid, ...) VALUES('delete', old...)` in the DELETE trigger | sqlite.org/fts5.html |
| bm25() sorted the wrong way | Worst matches come first | Docs state better matches return numerically smaller values; in practice SQLite bm25() scores are negative, so `ORDER BY bm25(...)` ascending puts best matches first | sqlite.org/fts5.html#the_bm25_function |
| Weights not landing where expected | Title matches do not outrank body matches | Weights are positional from the leftmost column; unweighted columns default to 1.0 | sqlite.org/fts5.html#the_bm25_function |
| Substring search misses fragments | `par` does not find `partial` | Switch to the trigram tokenizer | sqlite.org/fts5.html#the_trigram_tokenizer |
| snippet() arguments in the wrong order | Errors or mangled excerpts | Five parameters after the table name: column index, before-text, after-text, wrap text, max tokens | sqlite.org/fts5.html#the_snippet_function |

## Canonical Sources

- https://www.sqlite.org/fts5.html -- SQLite FTS5 Extension (accessed 2026-12-16)
- Section anchors used by this guide: #external_content_tables, #tokenizers, #the_bm25_function, #the_highlight_function, #the_snippet_function, #full_text_query_syntax, #the_rebuild_command, #the_optimize_command

*Published by AllieCat Productions (online digital publishing & tools).*
