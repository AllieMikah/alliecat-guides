---
title: "Google Sheets Array Guide: ARRAYFORMULA, VSTACK, TOCOL & FLATTEN"
date: "2026-12-18"
lane: "09"
slug: "google-sheets-arrayformula-vstack-tocol-flatten-array-guide"
author: "AllieCat Productions"
description: "Google Sheets array functions explained: ARRAYFORMULA spill behavior, VSTACK stacking, TOCOL ignore options, and FLATTEN ordering, with examples."
tags: ["google-sheets", "spreadsheets", "array-formulas", "arrayformula", "vstack", "tocol", "flatten"]
draft: false
categories: ["Budgeting & Spreadsheets"]
review_passes: 3
---

# Google Sheets Array Guide: ARRAYFORMULA, VSTACK, TOCOL & FLATTEN

Google Sheets grew a family of functions that let one formula work on whole
ranges instead of one cell at a time. This guide covers the four core reshaping
tools: `ARRAYFORMULA` (spill results across neighboring cells), `VSTACK`
(stack ranges vertically), `TOCOL` (squeeze an array into one column with
control over blanks, errors, and scan direction), and `FLATTEN` (merge
multiple ranges into a single column in a documented order). Every example
below uses the same sample sheet, so you can copy the formulas straight in.

> *Educational checklists and templates only -- not licensed financial advice.*

## The four functions at a glance

| Function | What it does | Key control |
|---|---|---|
| `ARRAYFORMULA` | Runs a formula across ranges so results spill into neighboring cells | Wrapping rule for non-array functions |
| `VSTACK` | Appends ranges vertically, in sequence, into a larger array | Repeatable range arguments stacked top to bottom |
| `TOCOL` | Returns an array or range as a single column | `ignore` values 0/1/2/3 and scan direction |
| `FLATTEN` | Merges one or more ranges into a single column | Argument order, then row, then column |

## The sample sheet used in every example

All examples below assume this exact layout. Column letters do not collide
between examples, so every formula can be pasted anywhere without overlap.

```text
A        B   C
1 North  10  20
2 South  30  40
3 East   50  60
4
5 West   70  80
6 Central 90 100
```

Row 4 is deliberately left empty -- it is the blank-row case used by the
`TOCOL` and `FLATTEN` examples.

## ARRAYFORMULA: spill without the wrapper

The documented syntax is:

```text
ARRAYFORMULA(array_formula)
```

where `array_formula` is documented as:

> A range, mathematical expression using one cell range or multiple ranges of the same size, or a function that returns a result greater than one cell.

The published sample usage shows two forms:

```text
ARRAYFORMULA(SUM(IF(A1:A10>5, A1:A10, 0)))
ARRAYFORMULA(A1:C1+A2:C2)
```

The documented Notes are the part most people miss:

> Many array formulas will be automatically expanded into neighboring cells, obviating the explicit use of ARRAYFORMULA.

> Pressing Ctrl+Shift+Enter while editing a formula will automatically add ARRAYFORMULA( to the beginning of the formula.

> Note that array formulas cannot be exported.

The same page lists `ARRAY_CONSTRAIN` as a related function, described as one
that "Constrains an array result to a specified size."

Example on the sample sheet -- paste this in cell E1:

```text
=ARRAYFORMULA(B1:C3*2)
```

The multiplication applies to every cell in B1:C3 and the results spill
automatically into E1:F3.

## VSTACK: stack ranges vertically

The documented description:

> This function appends ranges vertically and in sequence to return a larger array.

The documented syntax is:

```text
VSTACK(range1; [range2, ...])
```

(The published syntax prints the repeatable argument with a Unicode ellipsis;
it is shown here with plain ASCII dots.) The parts are documented as:

> range1 : The first range to append.

> range2, ... : [ OPTIONAL ] Additional ranges to add to range1.

The published sample usage is `VSTACK(A2:C4; A6:C8)`, and the worked example
on the page is `=VSTACK(A2:C4;A6:C8)`. The Help page prints the semicolon `;`
in both the syntax and the sample usage. Practical convention (not a
documented rule): US-locale Sheets uses commas `,` to separate function
arguments -- matching the other formulas in this guide, e.g.
`=VSTACK(A1:C3, A5:C6)` -- while comma-decimal locales use `;`. Do not assume
commas and semicolons mix inside `VSTACK`; pick the separator your locale
uses and stay consistent.

Scope note: the live page documents stacking "vertically and in sequence" but
does not spell out what happens when stacked ranges have unequal column
widths. Practical convention (not a documented rule): pad narrower ranges with
blank cells so all stacked ranges share the same width before you stack them.

Example on the sample sheet -- paste this in cell A8:

```text
=VSTACK(A1:C3, A5:C6)
```

Result: the North/South/East block stacks directly on top of the West/Central
block, in sequence, as one taller range -- and because the stack pulls from
column A, the region names (North, South, East, West, Central) appear in the
stacked output alongside their numbers.

## TOCOL: flatten to one column with control

The documented syntax is:

```text
TOCOL(array_or_range, [ignore], [scan_by_column])
```

The parts are documented as:

> array_or_range : The array or range of cells to return as a column.

> [ignore] : By default, no values are ignored. Specify one of these values: 0: Keep all values 1: Ignore blanks 2: Ignore errors 3: Ignore blanks and errors

> [scan_by_column] : The boolean value of scan_by_column determines how the array is scanned. By default, the TOCOL function scans the array by row. True: Scans the array by column False: Scans the array by row

The page also states that `TOCOL` can scan values by column, top to bottom, or
by row, left to right, with these published sample usages:

```text
TOCOL(A1:C3) : A TOCOL function that keeps all values and scans by row.
TOCOL(A1:C3, 1, TRUE) : A TOCOL function that ignores blanks and scans by column.
```

Two examples on the sample sheet:

```text
=TOCOL(A1:C6, 1, FALSE)
```

Paste in cell D1. Scans by row (the default) and ignores blanks, so the empty
row 4 drops out of the output column entirely.

```text
=TOCOL(B1:C3, 1, TRUE)
```

Paste in cell G1. Scans by column: B1, B2, B3, then C1, C2, C3.

## FLATTEN: merge ranges in order

`FLATTEN` takes one or more ranges and returns their values as a single
column. The documented parts are:

> range1 The first range to flatten.

> range2 [optional] repeatable Additional ranges to flatten.

The documented Notes explain the ordering:

> Values are ordered by argument, then row, then column. So, the entire first row of an input is added before the second row (also known as row-major order ).

> Empty values are not skipped; the FILTER function can be used to remove those.

The published sample formulas are `=FLATTEN(A1:B2)` and
`=FLATTEN("top", A1:B2, "middle", B3:B4, "bottom")` -- literal strings can be
mixed in as arguments and are appended in the order included in the formula.

Examples on the sample sheet:

```text
=FLATTEN(B1:C3, B5:C6)
```

Paste in cell H1. Row-major order means the output is B1, C1, B2, C2, B3, C3,
then B5, C5, B6, C6 -- the first row of each input goes in before the second
row, so all four cells of `B5:C6` appear.

```text
=FILTER(FLATTEN(B1:C6), FLATTEN(B1:C6)<>"")
```

Paste in cell I1. The empty row 4 would normally stay in the output; wrapping
in `FILTER` with the documented empty-value note removes it.

## TOCOL vs FLATTEN

| Aspect | TOCOL | FLATTEN |
|---|---|---|
| Ignore control | Documented: values 0/1/2/3 for blanks and errors | Not documented as an argument; empties are kept unless you wrap in FILTER |
| Scan direction | Documented: by row (default) or by column via TRUE/FALSE | Documented: argument order, then row, then column (row-major) |
| Extra arguments | Single array or range | Repeatable arguments, including literal strings |

The pairing guidance below is practical convention, not a documented rule:
reach for `TOCOL` when you need blank/error filtering or a column-first scan,
and reach for `FLATTEN` when you are merging several ranges (or literals) and
want their natural order preserved.

## When to use which

| Situation | Use | Why |
|---|---|---|
| One formula should fill many cells | `ARRAYFORMULA` (or plain spill) | Results expand into neighboring cells automatically |
| Two or more blocks joined top to bottom | `VSTACK` | Ranges append vertically, in sequence |
| Need one column with blanks or errors dropped | `TOCOL` with `ignore` 1/2/3 | Documented ignore values |
| Need one column from several ranges or literals | `FLATTEN` | Arguments append in order, row-major |
| Array result must be capped in size | `ARRAY_CONSTRAIN` | Listed on the ARRAYFORMULA page as constraining an array result to a specified size |

## Troubleshooting

| Symptom | Fix | Basis |
|---|---|---|
| Formula fills only one cell | When a non-array expression over a range returns only one cell, wrap it in `ARRAYFORMULA(...)` (or press `Ctrl+Shift+Enter`); functions that already return arrays expand automatically without the wrapper | Documented Note on the ARRAYFORMULA page |
| Used to press Ctrl+Shift+Enter | Pressing it while editing now automatically adds `ARRAYFORMULA(` to the start | Documented Note |
| Output order looks scrambled in FLATTEN | Expected: values are ordered by argument, then row, then column | Documented Note |
| Empty rows survive FLATTEN | Wrap in `FILTER` to drop them | Documented Note |
| Stacked ranges of unequal width misalign | Practical convention: pad narrower ranges with blanks to equal width before stacking | Practical convention (not documented) |
| TOCOL order surprises you | Default scan is by row; pass `TRUE` to scan by column | Documented parameter |
| Need to export an array formula result | Documented Note: array formulas cannot be exported; practical convention is to paste the spilled values as plain values | Documented Note plus practical convention |

## Sources

- [ARRAYFORMULA - Google Docs Editors Help](https://support.google.com/docs/answer/3093275) (accessed 2026-12-18)
- [VSTACK function - Google Docs Editors Help](https://support.google.com/docs/answer/13191461) (accessed 2026-12-18)
- [TOCOL function - Google Docs Editors Help](https://support.google.com/docs/answer/13187258) (accessed 2026-12-18)
- [FLATTEN - Google Docs Editors Help](https://support.google.com/docs/answer/10307761) (accessed 2026-12-18)

*Published by AllieCat Productions (online digital publishing & tools).*
