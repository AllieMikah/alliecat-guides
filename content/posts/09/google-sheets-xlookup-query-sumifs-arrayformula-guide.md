---
title: "Google Sheets XLOOKUP, QUERY, SUMIFS & ARRAYFORMULA Guide: Exact Syntax & Copy-Paste Formulas"
date: "2026-12-17"
lane: "09"
slug: "google-sheets-xlookup-query-sumifs-arrayformula-guide"
author: "AllieCat Productions"
description: "Copy-paste Google Sheets formulas for XLOOKUP, QUERY, SUMIFS, and ARRAYFORMULA: exact syntax, match/search modes, headers, and common error fixes."
tags: ["google-sheets", "spreadsheets", "xlookup", "query", "sumifs", "arrayformula"]
draft: false
categories: ["Budgeting & Spreadsheets"]
review_passes: 3
---

# Google Sheets XLOOKUP, QUERY, SUMIFS & ARRAYFORMULA Guide: Exact Syntax & Copy-Paste Formulas

Four functions handle the majority of day-to-day budget, tracker, and ledger spreadsheets in Google Sheets without fragile `VLOOKUP` column-index math or dragging formulas down 500 rows. Every function signature, default, and edge-case rule below is checked directly against official Google Docs Editors Help pages (`support.google.com/docs/answer/*`) and the Google Visualization API Query Language reference (`developers.google.com/chart/interactive/docs/querylanguage`), all accessed 2026-12-17 with HTTP 200; generic ledger column layouts (`A:E`) are labeled as practical spreadsheet conventions, not Google Sheets requirements.

## Quick Copy-Paste Summary / Deliverable

Assume a generic `Expenses` tab with headers in Row 1 (`A` Date, `B` Category, `C` Vendor, `D` Amount, `E` Status):

### 1. Exact lookup with fallback (`XLOOKUP`)

Look up a category budget from a `Budgets` tab (even if the lookup column is to the right of the result column) and return `0` instead of `#N/A` when missing:

```text
=XLOOKUP(B2, Budgets!A$2:A$50, Budgets!B$2:B$50, 0, 0)
```

Return the **most recent** (bottom-most) matching entry by setting `search_mode` to `-1`:

```text
=XLOOKUP("Groceries", Expenses!B$2:B, Expenses!D$2:D, 0, 0, -1)
```

### 2. Multi-condition total (`SUMIFS`)

Sum `Amount` (Column D) where `Category` (Column B) is `"Groceries"` AND `Amount` is greater than `20`:

```text
=SUMIFS(Expenses!D$2:D$500, Expenses!B$2:B$500, "Groceries", Expenses!D$2:D$500, ">20")
```

### 3. Filter, group, and sort in one formula (`QUERY`)

Group all `"Paid"` rows by `Category`, sum `Amount`, and sort highest spend first with 1 explicit header row:

```text
=QUERY(Expenses!A1:E500, "select B, sum(D) where E = 'Paid' group by B order by sum(D) desc", 1)
```

### 4. Auto-fill a calculated column from one cell (`ARRAYFORMULA`)

Put this once in Row 2 of a helper column (`F2`) to flag every populated row automatically without dragging down:

```text
=ARRAYFORMULA(IF(A2:A="", "", IF(D2:D>100, "Review", "OK")))
```

## Exact Configuration / Step-by-Step Walkthrough

### 1. `XLOOKUP` syntax, `match_mode`, and `search_mode`

Documented Google Sheets syntax (`support.google.com/docs/answer/12405947`):

```text
XLOOKUP(search_key, lookup_range, result_range, [missing_value], [match_mode], [search_mode])
```

- **`lookup_range`:** Must be a single row or single column; unlike `VLOOKUP`, it can sit to the right of `result_range`.
- **`result_range`:** Must match the row or column size of `lookup_range`. If `result_range` spans multiple rows or columns, `XLOOKUP` returns the entire matching row or column.
- **`missing_value`:** Optional; defaults to `#N/A` when no match is found.
- **`match_mode`** (optional, default `0`):
  - `0`: exact match
  - `1`: exact match or next value greater than `search_key`
  - `-1`: exact match or next value lesser than `search_key`
  - `2`: wildcard match
- **`search_mode`** (optional, default `1`; not supported in XLOOKUP for BigQuery):
  - `1`: search first entry to last
  - `-1`: search last entry to first
  - `2`: binary search (requires `lookup_range` sorted ascending)
  - `-2`: binary search (requires `lookup_range` sorted descending)
- **Open-ended ranges:** the docs' own sample usage uses open-ended ranges (for example `XLOOKUP("Apple", A2:A, E2:E)`), so forms like `B$2:B` are documented practice; just keep `lookup_range` and `result_range` as single rows or columns of matching size.

### 2. `SUMIFS` argument order (differs from `SUMIF`)

Documented Google Sheets syntax (`support.google.com/docs/answer/3238496`):

```text
SUMIFS(sum_range, criteria_range1, criterion1, [criteria_range2, criterion2, ...])
```

- **Key rule:** `sum_range` comes **first** in `SUMIFS` (the opposite of `SUMIF`, where the sum range is optional and last). Every row must satisfy **all** criteria to be included in the sum, and returning a sum across multiple columns in one `SUMIFS` call is not supported.
- **Comparison operators:** Quote operators like `">20"` or `"<30"`; concatenate cell references like `">"&G1` (practical spreadsheet convention).

### 3. `QUERY` data-type rule and `headers` parameter

Documented Google Sheets syntax (`support.google.com/docs/answer/3093343`):

```text
QUERY(data, query, [headers])
```

- **Single data type per column (most common trap):** Each column in `data` can hold only boolean, numeric (including date/time), or string values. When a column mixes types, the **majority data type** determines the column's type for `QUERY`, and **minority-type cells are silently treated as null**!
- **Column notation:** `QUERY` accepts either spreadsheet letters (`A, B, D`) when `data` is a direct range or `Col1, Col2, Col4` notation (needed when `data` is a computed array expression).
- **`headers` argument:** Optional number of header rows at the top of `data`. If omitted or set to `-1`, Google Sheets guesses based on cell contents -- pass `1` explicitly on standard tables so the header row is never mistaken for data (practical spreadsheet convention, not a Sheets requirement).
- **Case sensitivity and labels** (Google Visualization API Query Language reference, linked from the QUERY docs): identifiers and string literals are case-sensitive, while all other language elements are case-insensitive -- so `where E = 'Paid'` matches only cells whose string is exactly `Paid`. String matching is case sensitive, and the reference notes you can use the `upper()` or `lower()` scalar functions to work around that. Equality is written `=` (not `==`), and strings are compared by lexicographic value. The optional `label` clause sets the label for one or more columns; the reference notes that you cannot use a label value in place of an ID in a query.

### 4. `ARRAYFORMULA` expansion and caveats

Documented Google Sheets syntax (`support.google.com/docs/answer/3093275`):

```text
ARRAYFORMULA(array_formula)
```

- Enables non-array functions and range arithmetic (for example `ARRAYFORMULA(A1:C1+A2:C2)` or `ARRAYFORMULA(SUM(IF(A1:A10>5, A1:A10, 0)))`) across equal-sized ranges.
- Pressing `Ctrl+Shift+Enter` while editing wraps the formula in `ARRAYFORMULA(`.
- **Documented caveat:** Google's docs note that many array formulas will be automatically expanded into neighboring cells, and the export note reads verbatim: "Note that array formulas cannot be exported." (For example when exporting to formats that do not support Google's `ARRAYFORMULA` wrapper, keep a backup value copy if sharing outside Google Sheets -- practical convention, not documented.)

### 5. Quick function chooser

| Goal | Best function | Why |
|---|---|---|
| Look up a value left, right, or bottom-up with a clean fallback | `XLOOKUP` | Built-in `missing_value`, no column-number counting, `search_mode = -1` for latest entry |
| Sum one numeric column using 2+ conditions | `SUMIFS` | Fast, explicit AND logic across `criteria_range`/`criterion` pairs |
| Filter, group, pivot, and sort a summary table dynamically | `QUERY` | Single SQL-like string (`select`, `where`, `group by`, `pivot`, `order by`) |
| Apply a row-by-row formula down a growing table from one top cell | `ARRAYFORMULA` | Zero formula dragging; guard blank rows with `IF(A2:A="", "", ...)` |

## Common Failure Modes & Practical Fixes

| Failure mode | Practical fix | Source |
|---|---|---|
| `XLOOKUP` returns `#N/A` on valid-looking keys | Pass a 4th `missing_value` argument (for example `0` or `"Missing"`), check for stray spaces or text-vs-number mismatches, and confirm `match_mode` is `0` for exact matches | support.google.com/docs/answer/12405947 |
| `XLOOKUP` with `search_mode` `2` or `-2` returns wrong rows | Binary search requires `lookup_range` to be sorted ascending (`2`) or descending (`-2`); use `1` or `-1` on unsorted tables | support.google.com/docs/answer/12405947 |
| `QUERY` silently drops numbers or text inside a column | Mixed types in one column cause `QUERY` to treat minority-type cells as null; normalize the entire column to one type (all numbers or all strings) | support.google.com/docs/answer/3093343 |
| `QUERY` merges Row 1 header into Row 2 or loses headers | Do not omit the 3rd `headers` parameter (or `-1` auto-guess); pass `1` explicitly for single-row headers | support.google.com/docs/answer/3093343 |
| `SUMIFS` throws `#VALUE!` or sums the wrong column | The docs' rules: `sum_range` is the FIRST argument, every row must meet **all** criteria to be counted, and returning a sum across multiple columns is not supported. Keeping `sum_range` and every `criteria_range` the same row count is practical spreadsheet convention that avoids mismatch errors (practical convention, not a documented requirement) | support.google.com/docs/answer/3238496 |
| `ARRAYFORMULA` shows `#REF! Array result was not expanded` | Clear any manually typed values or stray spaces in the cells below/right of the `ARRAYFORMULA` cell so it has room to spill | This guide; support.google.com/docs/answer/3093275 |
| `ARRAYFORMULA` inside a column breaks when exported to another format | Google's docs note array formulas cannot be exported; copy and paste values (or keep formulas native to Google Sheets) before exporting | support.google.com/docs/answer/3093275 |

## Sources (accessed 2026-12-17, all HTTP 200)

- https://support.google.com/docs/answer/12405947 -- `XLOOKUP` syntax, `missing_value`, `match_mode` (`0`/`1`/`-1`/`2`), `search_mode` (`1`/`-1`/`2`/`-2`), multi-column `result_range`
- https://support.google.com/docs/answer/3093343 -- `QUERY` syntax, single-type-per-column majority rule (minority types as null), `Col` vs letter notation, `headers` parameter
- https://support.google.com/docs/answer/3238496 -- `SUMIFS` argument order, multi-criteria AND behavior, single-column sum constraint
- https://support.google.com/docs/answer/3093275 -- `ARRAYFORMULA` syntax, `Ctrl+Shift+Enter`, auto-expansion, non-export caveat
- https://developers.google.com/chart/interactive/docs/querylanguage -- Google Visualization API Query Language reference (linked from answer/3093343): case sensitivity (identifiers and string literals are case-sensitive), `where` clause comparison operators, `label` clause

*Published by AllieCat Productions (online digital publishing & tools).*
