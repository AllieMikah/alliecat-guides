---
title: "Google Sheets BYROW, BYCOL, REDUCE, SCAN and MAKEARRAY: Shape-Accurate LAMBDA Helper Guide"
date: "2026-12-18"
lane: "09"
slug: "google-sheets-byrow-bycol-reduce-scan-makearray-lambda-helpers-guide"
author: "AllieCat Productions"
description: "Google Sheets BYROW, BYCOL, REDUCE, SCAN and MAKEARRAY explained with exact syntax, argument rules, output shapes, and non-colliding sample formulas."
tags: ["google-sheets", "lambda", "byrow", "bycol", "reduce", "scan", "makearray", "spreadsheet-formulas"]
draft: false
categories: ["Budgeting & Spreadsheets"]
review_passes: 3
---

# Google Sheets BYROW, BYCOL, REDUCE, SCAN and MAKEARRAY: Shape-Accurate LAMBDA Helper Guide

> *Educational checklists and templates only -- not licensed financial advice.*

Google Sheets ships five core LAMBDA helper functions covered in this guide that turn a range into grouped values, accumulated results, or whole generated grids -- the wider LAMBDA family also includes MAP and ISOMITTED. Per the official Google Docs Editors Help: BYROW "groups an array by rows by application of a LAMBDA function to each row", BYCOL does the same per column, REDUCE "reduces an array to an accumulated result", SCAN "produces intermediate values... Returns an array of the intermediate values obtained at each step", and MAKEARRAY "returns an array of specified dimensions with values calculated by application of a LAMBDA function". This guide walks each one with its exact documented syntax, argument requirements, output shape, and a single sample sheet layout where every formula spills without colliding.

## Quick Copy-Paste Summary

```text
=BYROW(A1:C3,LAMBDA(row,SUM(row)))
=BYCOL(A1:C3,LAMBDA(column,MAX(column)))
=REDUCE(5,A1:A3,LAMBDA(accumulator,current_value,accumulator*current_value))
=SCAN(5,A1:A3,LAMBDA(accumulator,current_value,accumulator+current_value))
=MAKEARRAY(2,3,LAMBDA(row_index,column_index,row_index*column_index))
```

## Output Shapes at a Glance

| Function | Syntax | LAMBDA arguments | Output shape |
|----------|--------|------------------|--------------|
| BYROW | `BYROW(array_or_range,LAMBDA)` | exactly 1 name | one value per row, spills as a single column |
| BYCOL | `BYCOL(array_or_range,LAMBDA)` | exactly 1 name | one value per column, spills as a single row |
| REDUCE | `REDUCE(initial_value, array_or_range, LAMBDA)` | exactly 2 names | one accumulated cell |
| SCAN | `SCAN(initial_value, array_or_range, LAMBDA)` | exactly 2 names | array of intermediate values, one per step |
| MAKEARRAY | `MAKEARRAY(rows, columns, LAMBDA)` | exactly 2 names | rows-by-columns grid |

## BYROW: one value per row

Per the documentation, `BYROW(array_or_range,LAMBDA)` takes the array or range to group by rows and a LAMBDA "that's applied to each row in the given array or range to obtain its grouped value". The LAMBDA must have exactly 1 name argument along with a formula_expression which uses that name, and the name resolves to the current row being grouped when the LAMBDA is applied.

Documented notes:

- The passed LAMBDA should accept exactly 1 name argument, otherwise an #N/A error is returned.
- Every row should be grouped to a single value. Array results for grouped values aren't supported.
- A named function can be passed for the LAMBDA parameter and behaves like a LAMBDA in this case. There should be exactly 1 argument placeholder defined for it. Parenthesis shouldn't follow the named function.

Worked example from the docs. Data in A1:C3:

```text
3 5 7
4 3 5
1 2 4
```

```text
=BYROW(A1:C3,LAMBDA(row,SUM(row)))
```

Result: 15 12 7 -- three rows in, one value per row out, spilling down a single column (3+5+7=15, 4+3+5=12, 1+2+4=7).

## BYCOL: one value per column

`BYCOL(array_or_range,LAMBDA)` groups an array by columns: the LAMBDA is "applied to each column in the given array or range to obtain its grouped value", and the name resolves to the current column being grouped. The same rules apply: exactly 1 name argument or you get #N/A, each column must resolve to a single value, array results for grouped values aren't supported, and a named function can be passed with exactly 1 argument placeholder (no parenthesis after the named function).

Worked example from the docs. Same A1:C3 data as above:

```text
=BYCOL(A1:C3,LAMBDA(column,MAX(column)))
```

Result: 4 5 7 -- documented as "Returns a 1x3 row-array with max of each column" (max of column A = max(3,4,1) = 4, column B = max(5,3,2) = 5, column C = max(7,5,4) = 7).

The docs also pair BYCOL with FILTER. In the help page's sample table, the names Ally, Brian, and Lily sit in B1:D1, with sales values in B2:D4: 20/10/20, 50/15/30, and 30/30/15. `=FILTER(B1:D1,BYCOL(B2:D4,LAMBDA(col,AVERAGE(col)>=30)))` returns Ally -- the one column whose average (100/3 = 33.3) is at least 30, while Brian (55/3 = 18.3) and Lily (65/3 = 21.7) fall short. BYCOL's single-row output is exactly the shape FILTER needs for its condition.

## REDUCE: one accumulated cell

`REDUCE(initial_value, array_or_range, LAMBDA)` reduces an array to an accumulated result. The initial_value is the initial accumulator value. The LAMBDA takes exactly 2 name arguments: name1 "resolves to the current value in the accumulator" and name2 "resolves to the current_value in array_or_range". The accumulator is initialized by initial_value and updated in each step to the intermediate value obtained in the previous step. Per the docs, "The current_value in the input array are found row by row, while the LAMBDA is being applied."

Documented notes:

- The passed LAMBDA should accept exactly 2 name arguments, otherwise an #N/A error is returned. The arguments correspond to accumulator and current_value, in order.
- A named function can be passed for the LAMBDA parameter and must follow the LAMBDA syntax for REDUCE with exactly 2 argument placeholders defined for it. Parenthesis shouldn't follow the named function.

Worked example from the docs. Data in A1:A3: 3, 2, 4.

```text
=REDUCE(5,A1:A3,LAMBDA(accumulator,current_value,accumulator*current_value))
```

Step by step, per the documentation: initially accumulator = 5; processing A1 gives 5*3 = 15; processing A2 gives 15*2 = 30; processing A3 gives 30*4 = 120. Result: 120.

A second documented example sums prices only when they clear a threshold. With $50, $10, $30, $20 in A1:A4:

```text
=REDUCE(0,A1:A4,LAMBDA(accumulator,price,if(price>=20,accumulator+price,accumulator)))
```

Result: $100 (the $10 is skipped; 50+30+20 accumulate).

## SCAN: the intermediate values, kept

`SCAN(initial_value, array_or_range, LAMBDA)` scans an array and produces intermediate values by application of a LAMBDA function to each value -- and, unlike REDUCE, it "Returns an array of the intermediate values obtained at each step". The argument rules match REDUCE: exactly 2 name arguments (name1 = accumulator value, name2 = current_value), otherwise #N/A, and the accumulator is updated each step to the previous intermediate value.

Worked example 1 from the docs -- running total. Data in A1:A3: 4, 2, 1.

```text
=SCAN(5,A1:A3,LAMBDA(accumulator,current_value,accumulator+current_value))
```

Result: 9 11 12 (5+4=9, 9+2=11, 11+1=12 -- one intermediate value per step).

Worked example 2 from the docs -- cumulative percentage of total. Same data:

```text
=SCAN(0,A1:A3,LAMBDA(accumulator,current_value,accumulator+current_value/sum(A1:A3)))
```

Result: the live help page displays 0.57, 0.85, 1. The exact cumulative values are 4/7 = 0.5714..., then 6/7 = 0.8571..., then 7/7 = 1 (note: 0.8571... rounds to 0.86 at two decimal places, whereas the help page example shows 0.85 without stating a rounding rule).

The docs also show a named function as LAMBDA that restarts the calculation when the current value is 0, with the definition `=if(current_value=0,current_value,accumulator+current_value)`.

## MAKEARRAY: build the grid itself

`MAKEARRAY(rows, columns, LAMBDA)` returns an array of the specified dimensions: rows is "the number of rows to return" and columns is "the number of columns to return". The LAMBDA takes exactly 2 name arguments: name1 "resolves to the current row_index for which value is created" and name2 "resolves to the current column_index for which value is created". Per the docs, row_index and column_index start from 1.

Documented notes:

- The passed LAMBDA function should accept exactly 2 name arguments, otherwise an #N/A error is returned.
- Every value created by the LAMBDA function applied on indices should be a single value. Array results for created values aren't supported.
- A named function can be passed for the LAMBDA parameter and must follow the LAMBDA syntax for MAKEARRAY with exactly 2 argument placeholders defined for it. The named function shouldn't be followed by parenthesis.

Worked example 1 from the docs -- a multiplication grid:

```text
=MAKEARRAY(2,3,LAMBDA(row_index,column_index,row_index*column_index))
```

Result:

```text
1 2 3
2 4 6
```

Worked example 2 from the docs -- randomized values between 1 and 100:

```text
=MAKEARRAY(2,3,LAMBDA(row_index,column_index,RANDBETWEEN(1,100)))
```

The docs' example result is 53 70 38 over 6 47 78; your sheet will roll different numbers each recalculation. The docs also show a named function as LAMBDA that returns a 4 by 4 array with data in waterfall format.

## One Sample Sheet, Zero Spill Collisions

Put all five examples on a single sheet using disjoint columns. Input block and outputs never overlap, so every formula spills cleanly:

| Range | Content | Formula |
|-------|---------|---------|
| A1:C3 | input data: rows of 3 5 7 / 4 3 5 / 1 2 4 | static values |
| E1 | BYROW result (spills E1:E3 = 15 12 7) | `=BYROW(A1:C3,LAMBDA(row,SUM(row)))` |
| G1 | BYCOL result (spills G1:I1 = 4 5 7) | `=BYCOL(A1:C3,LAMBDA(column,MAX(column)))` |
| K1:K3 | second input block: 3 / 2 / 4 | static values |
| M1 | REDUCE result (single cell = 120) | `=REDUCE(5,K1:K3,LAMBDA(accumulator,current_value,accumulator*current_value))` |
| Q1:Q3 | third input block: 4 / 2 / 1 | static values |
| S1 | SCAN result (spills S1:S3 = 9 11 12) | `=SCAN(5,Q1:Q3,LAMBDA(accumulator,current_value,accumulator+current_value))` |
| U1 | MAKEARRAY result (spills U1:W2) | `=MAKEARRAY(2,3,LAMBDA(row_index,column_index,row_index*column_index))` |

Column gaps D, F, J, L, N-P, R, and T stay empty, so no two outputs ever share a cell.

## Failure Modes and Fixes

| Symptom | Cause (per docs) | Fix |
|---------|------------------|-----|
| #N/A from BYROW or BYCOL | LAMBDA does not accept exactly 1 name argument | Give the LAMBDA exactly 1 name argument |
| #N/A from REDUCE, SCAN, or MAKEARRAY | LAMBDA does not accept exactly 2 name arguments | Give the LAMBDA exactly 2 name arguments |
| Grouped values come back as arrays | Array results for grouped values aren't supported | Make each row/column produce one scalar value |
| MAKEARRAY cells fail | Array results for created values aren't supported | Make each created cell a single value |
| Named function errors in the LAMBDA slot | Wrong placeholder count, or parenthesis placed after the named function | Define exactly 1 placeholder for BYROW/BYCOL, exactly 2 for REDUCE/SCAN/MAKEARRAY, and do not follow the named function with parenthesis |

## Sources

- [BYROW function](https://support.google.com/docs/answer/12570930) -- accessed 2026-12-18
- [BYCOL function](https://support.google.com/docs/answer/12571032) -- accessed 2026-12-18
- [REDUCE function](https://support.google.com/docs/answer/12568597) -- accessed 2026-12-18
- [SCAN function](https://support.google.com/docs/answer/12569094) -- accessed 2026-12-18
- [MAKEARRAY function](https://support.google.com/docs/answer/12569202) -- accessed 2026-12-18

*Published by AllieCat Productions (online digital publishing & tools).*
