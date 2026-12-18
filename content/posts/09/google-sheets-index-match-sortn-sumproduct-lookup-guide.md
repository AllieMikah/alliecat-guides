---
title: "Google Sheets INDEX, MATCH, SORTN & SUMPRODUCT Guide: Exact Syntax & Copy-Paste Formulas"
date: "2026-12-17"
lane: "09"
slug: "google-sheets-index-match-sortn-sumproduct-lookup-guide"
author: "AllieCat Productions"
description: "Copy-paste Google Sheets formulas for INDEX, MATCH, SORTN, and SUMPRODUCT: exact syntax, search modes, tie handling, and weighted totals for budget sheets."
tags: ["google-sheets", "spreadsheets", "index", "match", "sortn", "sumproduct"]
draft: false
categories: ["Budgeting & Spreadsheets"]
review_passes: 3
---

# Google Sheets INDEX, MATCH, SORTN & SUMPRODUCT Guide: Exact Syntax & Copy-Paste Formulas

These four functions cover most lookup, top-N, and weighted-total work in a Google Sheets budget or tracker without dragging formulas down hundreds of rows or counting columns by hand. Every signature, default, and edge-case rule below is checked against the official Google Docs Editors Help page for each function, and generic column layouts are labeled as practical spreadsheet conventions, not Google Sheets requirements.

> *Educational checklists and templates only -- not licensed financial advice.*

## Quick Copy-Paste Summary / Deliverable

Assume a generic `Expenses` tab with headers in Row 1 (`A` Date, `B` Category, `C` Vendor, `D` Amount):

### 1. Pull a value by position (`INDEX`)

Return the Amount from the 3rd data row of the range:

```text
=INDEX(D2:D500, 3)
```

Return the entire 2nd row across columns A to D (a `0` argument returns the full row or column):

```text
=INDEX(A2:D500, 2, 0)
```

### 2. Find a position (`MATCH`)

Locate the row position of `"Groceries"` inside `B2:B500` with exact match on unsorted data:

```text
=MATCH("Groceries", B2:B500, 0)
```

### 3. The classic MATCH + INDEX lookup

Return the Amount for the first `"Groceries"` row without counting columns:

```text
=INDEX(D2:D500, MATCH("Groceries", B2:B500, 0))
```

### 4. Top-N rows with ties under control (`SORTN`)

Top 3 rows by Amount, highest first, showing at most the first 3 sorted rows:

```text
=SORTN(A2:D500, 3, 0, D2:D500, FALSE)
```

### 5. Multiply-and-sum paired arrays (`SUMPRODUCT`)

Sum Amount only where Category is `"Groceries"`:

```text
=SUMPRODUCT(D2:D500, (B2:B500="Groceries")*1)
```

Weighted average of unit prices using quantity weights -- a practical convention pattern beyond the doc examples. Run this on a separate price-and-quantity sheet where column `B` holds unit prices and column `C` holds quantity weights; on the `Expenses` tab above, `B` is Category text and `C` is Vendor text, so the same formula there would divide by a text-column `SUM` of 0 and return `#DIV/0!`:

```text
=SUMPRODUCT(B2:B500, C2:C500)/SUM(C2:C500)
```

## Exact Configuration / Step-by-Step Walkthrough

### 1. `INDEX(reference, [row], [column])`

Documented parameter behavior, quoted from the official page:

- `reference` -- "The range of cells from which the values are returned."
- `row` -- "[ OPTIONAL - 0 by default ] - The index of the row to be returned from within the reference range of cells."
- `column` -- "[ OPTIONAL - 0 by default ] - The index of the column to be returned from within the reference range of cells."
- Notes rule, verbatim: "If you set row or column to 0, INDEX returns the array of values for the entire column or row, respectively."

The 1-based offset behavior is an illustration read from the documented parameters, not a separately documented rule: offsets count from 1 inside the reference range, so `INDEX(A2:D500, 1, 1)` is cell A2 and `INDEX(A2:D500, 2, 3)` is cell C3 -- the same range, counted from its top-left corner.

### 2. `MATCH(search_key, range, [search_type])`

Documented parameter behavior, quoted from the official page:

- `search_key` -- "The value to search for. For example, 42, "Cats", or I24."
- `range` -- "The one-dimensional array to be searched. If a range with both height and width greater than 1 is used, MATCH will return #N/A!."
- `search_type` -- "[ OPTIONAL - 1 by default ] - The manner in which to search."
  - `1`, the default: "causes MATCH to assume that the range is sorted in ascending order and return the largest value less than or equal to search_key."
  - `0`: "indicates exact match, and is required in situations where range is not sorted."
  - `-1`: "causes MATCH to assume that the range is sorted in descending order and return the smallest value greater than or equal to search_key."

The official MATCH page does not discuss wildcards; using `*` and `?` for partial text matches under `search_type` `0` is a practical convention, not a documented rule on that page.

### 3. `SORTN(range, [n], [display_ties_mode], [sort_column1, is_ascending1], ...)`

Documented parameter behavior, quoted from the official page:

- `range` -- "The data to be sorted to find the first n items."
- `n` -- "[OPTIONAL - 1 by default] The number of items to return. Must be greater than 0."
- `display_ties_mode` -- "[OPTIONAL - 0 by default] A number representing the way to display ties." All four documented modes, verbatim:
  - `0`: "Show at most the first n rows in the sorted range."
  - `1`: "Show at most the first n rows, plus any additional rows that are identical to the nth row."
  - `2`: "Show at most the first n rows after removing duplicate rows."
  - `3`: "Show at most the first n unique rows, but show every duplicate of these rows."
- `sort_column1` -- "The index of the column in range or a range outside of range containing the values to sort by. A range specified as a sort_column1 must be a single column with the same number of rows as range.", paired with `is_ascending1` (`TRUE`/`FALSE`); extra sort columns can be appended as further pairs.

The page's own examples, verbatim: `SORTN(A1:A10, 2)`, `SORTN(A2:C20, 2, 2, B2:B20, TRUE)`, and `SORTN(A2:C20, 2, 3, B2:B20, TRUE, 3, FALSE)`.

### 4. `SUMPRODUCT(array1, [array2, ...])`

Documented parameter behavior, quoted from the official page:

- `array1` -- "The first array or range whose entries will be multiplied with corresponding entries in the second such array or range."
- `array2, ...` -- "[ OPTIONAL - {1,1,1,...} with same length as array1 by default ] - The second array or range whose entries will be multiplied with corresponding entries in the first such array or range."
- Notes, verbatim: "Matrix multiplication, MMULT, can also be accomplished using a combination of TRANSPOSE and SUMPRODUCT functions."

Because paired entries are multiplied "corresponding" to each other and omitted arrays default to the same length as `array1`, the safe working rule is that every array argument keeps the same shape (practical reading of the parameter docs). Text or blank entries inside a numeric array are treated as 0 in the product and sum -- a practical convention the page does not spell out. The weighted-average and condition-style sums in the Quick Copy-Paste section are practical convention patterns built on these documented rules, not separate documented features.

## Common Failure Modes & Practical Fixes

Six failure modes and the fixes for each:

| Failure mode | Practical fix | Source |
|---|---|---|
| `INDEX` is off by one row or column | Offsets are 1-based inside the reference range: `INDEX(A2:D500, 1, 1)` is cell A2, not A1 | support.google.com/docs/answer/3098242 |
| `INDEX` returns one value when you wanted a full row or column | Set the `row` or `column` argument to `0` to get the array of values for the entire column or row | support.google.com/docs/answer/3098242 |
| `MATCH` returns `#N/A!` on an unsorted lookup column | Pass `search_type` `0` for exact match; `1` and `-1` assume ascending or descending sorted data | support.google.com/docs/answer/3093378 |
| `MATCH` returns `#N/A!` on a multi-column lookup range | The searched range must be one-dimensional; a range with both height and width greater than 1 returns `#N/A!` | support.google.com/docs/answer/3093378 |
| `SORTN` results look wrong when values tie at the cut line | Choose the right `display_ties_mode`: `2` removes duplicate rows, `3` shows every duplicate of the `n` unique rows | support.google.com/docs/answer/7354624 |
| `SUMPRODUCT` misbehaves when ranges differ in size | Keep every array argument the same shape; corresponding entries are what get multiplied (practical convention from the parameter docs) | support.google.com/docs/answer/3094294 |

## When to Use Which

The four functions split the work like this:

| Job | Function | Why it fits |
|---|---|---|
| Pull a value by row/column position | `INDEX` | No column counting; returns full rows or columns with a `0` argument |
| Find the position of a value in a list | `MATCH` | Exact (`0`) or sorted (`1`/`-1`) position lookup in one dimension |
| Return the top N rows with controlled ties | `SORTN` | One formula with four documented tie modes |
| Multiply and sum paired arrays | `SUMPRODUCT` | Weighted totals and condition-style sums in a single formula |

## Sources

- https://support.google.com/docs/answer/3098242 (accessed 2026-12-17) -- `INDEX` syntax, optional `row`/`column` defaults (`0`), full row/column return rule
- https://support.google.com/docs/answer/3093378 (accessed 2026-12-17) -- `MATCH` syntax, one-dimensional range rule, `search_type` `1`/`0`/`-1` semantics
- https://support.google.com/docs/answer/7354624 (accessed 2026-12-17) -- `SORTN` syntax, `n` rule, all four `display_ties_mode` values, page examples
- https://support.google.com/docs/answer/3094294 (accessed 2026-12-17) -- `SUMPRODUCT` syntax, corresponding-entries multiplication, `{1,1,1,...}` default-length rule, MMULT note

*Published by AllieCat Productions (online digital publishing & tools).*
