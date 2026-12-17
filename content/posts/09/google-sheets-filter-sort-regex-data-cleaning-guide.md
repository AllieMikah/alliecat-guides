---
title: "Google Sheets FILTER, SORT & REGEXEXTRACT Cookbook: Dynamic Tables & Clean Text Parsing"
date: "2026-12-17"
lane: "09"
slug: "google-sheets-filter-sort-regex-data-cleaning-guide"
author: "AllieCat Productions"
description: "Copy-paste Google Sheets FILTER, SORT and REGEXEXTRACT recipes: dynamic multi-condition tables, sorted dashboard views, and clean text parsing."
tags: ["google-sheets", "spreadsheets", "formulas", "data-cleaning"]
draft: false
categories: ["Budgeting & Spreadsheets"]
review_passes: 3
---

# Google Sheets FILTER, SORT & REGEXEXTRACT Cookbook: Dynamic Tables & Clean Text Parsing

> *Educational checklists and templates only -- not licensed financial advice.*

This cookbook covers three documented Google Sheets functions: FILTER, SORT, and REGEXEXTRACT. Everything under "Documented syntax" comes from the official Google Docs Editors Help pages, accessed 2026-12-17: FILTER (https://support.google.com/docs/answer/3093197), SORT (https://support.google.com/docs/answer/3093150), and REGEXEXTRACT (https://support.google.com/docs/answer/3098244). Everything under "Practical spreadsheet conventions" is labelled as convention, not a Google requirement.

All examples use strictly generic example tables -- Expenses, Invoices, Clients -- with no real personal names or numbers.

## Quick Copy-Paste Summary / Deliverable

### Recipe 1 -- Multi-condition FILTER (dynamic table)

Set up an `Expenses` table with columns Date, Category, Amount, Vendor in columns A through D. Pull only grocery rows that also have a vendor filled in, into a dynamic table:

```
=FILTER(Expenses!A2:D50, Expenses!B2:B50="Groceries", Expenses!D2:D50<>"")
```

Documented behavior: the signature is `FILTER(range, condition1, [condition2, ...])`, where each condition is "a column or row containing true or false" values, and "If FILTER finds no values which satisfy the provided conditions, #N/A will be returned."

### Recipe 2 -- SORT(FILTER(...)) sorted dashboard view

Filter the `Invoices` table to Open rows, then sort the result by column 4 (Amount in this example table) in descending order:

```
=SORT(FILTER(Invoices!A2:E100, Invoices!C2:C100="Open"), 4, FALSE)
```

Documented behavior: the signature is `SORT(range, sort_column, is_ascending, [sort_column2, is_ascending2, ...])`. `sort_column` is "the index of the column in range or a range outside of range containing the values by which to sort"; `is_ascending` is "TRUE or FALSE indicating whether to sort sort_column in ascending order. FALSE sorts in descending order." Extra columns and flags are "[OPTIONAL] - Additional columns and sort order flags beyond the first, in order of precedence." The SORT help page states no explicit defaults for `sort_column` or `is_ascending`, so this guide asserts none. Documented note: "range is sorted only by the specified columns, other columns are returned in the order they originally appear."

Practical spreadsheet convention, not a Google Sheets requirement: put dashboard formulas at the top-left of a cleared block so the result spill stays clean.

### Recipe 3 -- REGEXEXTRACT SKU / ID / domain extraction wrapped in IFNA

The `Clients` table column B holds mixed strings like `INV-2026-0042`, and column D holds URLs. Extract a matching `PREFIX-YYYY-NNNN` invoice/SKU token (adjust the letter/digit counts if your own IDs use a different shape). REGEXEXTRACT is a scalar function: it evaluates one value at a time, so a range like `B2:B20` needs an explicit `ARRAYFORMULA(...)` wrapper to spill down the column -- without it, only the first cell is evaluated:

```
=ARRAYFORMULA(IFNA(REGEXEXTRACT(B2:B20, "[A-Z]{2,4}-\d{4}-\d{4}"), "no match"))
```

Extract the domain from a URL using a capture group (same scalar/ARRAYFORMULA rule applies to column D):

```
=ARRAYFORMULA(IFNA(REGEXEXTRACT(D2:D20, "https?://([^/]+)"), "no URL"))
```

Documented behavior: REGEXEXTRACT returns "the first part of text that matches this expression." Capture groups: "It is possible to return multiple results with capture groups. A capture group is a part of a pattern that can be enclosed in parentheses. If there are no capture groups, the function returns the whole match." Google products use RE2 for regular expressions, and "Google Sheets supports RE2 except Unicode character class matching."

## Function Syntax Reference Table

| Function | Documented syntax | Documented behavior |
| --- | --- | --- |
| FILTER | FILTER(range, condition1, [condition2, ...]) | Filters rows or columns by TRUE/FALSE conditions; returns #N/A when no values satisfy the conditions |
| SORT | SORT(range, sort_column, is_ascending, [sort_column2, is_ascending2, ...]) | sort_column is the index of the column to sort by; is_ascending TRUE sorts ascending, FALSE descending; further columns and flags act in order of precedence |
| REGEXEXTRACT | REGEXEXTRACT(text, regular_expression) | RE2 syntax, except Unicode character class matching; returns the first matching portion; capture groups return the captured text; with no capture groups, returns the whole match |

Sources: official Google Docs Editors Help pages for FILTER, SORT, and REGEXEXTRACT, accessed 2026-12-17.

## Common Failure Modes & Practical Fixes

| Failure mode | What you see | Practical fix | Source |
| --- | --- | --- | --- |
| Cells below or right of a FILTER/SORT spill are occupied | #REF! "Array result was not expanded" | Clear the cells below and right of the formula, or move the table so the spill area is empty | This guide |
| FILTER condition rows do not match the range | Mismatch error when condition ranges differ in size from the filtered range | Make each condition range the same length as the corresponding dimension of the filtered range | This guide |
| FILTER finds no matches | #N/A | Documented behavior; wrap in IFNA or IFERROR to show a friendly message instead | Google Docs Editors Help |
| REGEXEXTRACT pattern matches nothing | #N/A | Documented behavior; wrap in IFNA with a placeholder string | Google Docs Editors Help |
| Lookahead or backreferences in a REGEXEXTRACT pattern | Pattern fails or misbehaves | RE2 has no lookahead assertions and no backreferences; restructure the pattern using alternation or repeated capture groups | RE2 engine feature set (derived from the RE2 specification, not quoted from the Google Help page) |

## Practical Spreadsheet Conventions (Not Google Sheets Requirements)

- Keep each dynamic formula's spill area empty directly below it. Practical spreadsheet convention, not a Google Sheets requirement.
- Name example tables by role (Expenses, Invoices, Clients) so recipes stay generic and copy-pasteable. Practical spreadsheet convention, not a Google Sheets requirement.
- Wrap array formulas that can legitimately return #N/A in IFNA so dashboards degrade gracefully. Practical spreadsheet convention, not a Google Sheets requirement.

## Sources

All three official Google Docs Editors Help pages were accessed 2026-12-17:

- FILTER: https://support.google.com/docs/answer/3093197
- SORT: https://support.google.com/docs/answer/3093150
- REGEXEXTRACT: https://support.google.com/docs/answer/3098244

*Published by AllieCat Productions (online digital publishing & tools).*
