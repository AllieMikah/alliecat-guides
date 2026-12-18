---
title: "Google Sheets Financial Math Guide: PMT, FV, PV, RATE & NPER"
date: "2026-12-18"
lane: "09"
slug: "google-sheets-financial-math-pmt-fv-pv-rate-nper-guide"
author: "AllieCat Productions"
description: "Google Sheets financial math guide: PMT, FV, PV, RATE and NPER syntax, defaults, unit rules and sign conventions for loans and savings planning."
tags: ["google-sheets", "financial-functions", "pmt", "fv-pv", "rate-nper", "loan-calculator"]
draft: false
categories: ["Budgeting & Spreadsheets"]
review_passes: 3
---

# Google Sheets Financial Math Guide: PMT, FV, PV, RATE & NPER

Five functions cover almost every loan and savings question you will ever ask a spreadsheet: what the payment is, what a payment stream grows to, what it is worth today, what interest rate a payment stream implies, and how many periods it takes. This guide walks through all five exactly as the official Google Docs Editors Help pages describe them, including the argument defaults, the unit rule that bites people constantly, and the sign convention that decides whether your answer comes back positive or negative. Everything here is doc-grounded from the official Google Docs Editors Help pages as of 2026-12-18; not runtime-tested.

> *Educational spreadsheet reference only -- not licensed financial advice.*

## Quick Copy-Paste Summary

```text
PMT(rate, number_of_periods, present_value, [future_value, end_or_beginning])
FV(rate, number_of_periods, payment_amount, [present_value], [end_or_beginning])
PV(rate, number_of_periods, payment_amount, [future_value], [end_or_beginning])
RATE(number_of_periods, payment_per_period, present_value, [future_value, end_or_beginning, rate_guess])
NPER(rate, payment_amount, present_value, [future_value, end_or_beginning])
```

> *Reader note on notation: Google Help renders consecutive optional arguments inside a single bracket pair -- for example `[future_value, end_or_beginning]` on PMT and NPER, or `[future_value, end_or_beginning, rate_guess]` on RATE. Those are separate comma-delimited optional arguments, not one combined argument.*

## PMT: the payment amount

Syntax, verbatim: "PMT(rate, number_of_periods, present_value, [future_value, end_or_beginning])".

- rate - "The interest rate."
- number_of_periods - "The number of payments to be made."
- present_value - "The current value of the annuity."
- future_value - "[ OPTIONAL ] - The future value remaining after the final payment has been made."
- end_or_beginning - "[ OPTIONAL - 0 by default ] - Whether payments are due at the end ( 0 ) or beginning ( 1 ) of each period."

Docs examples: `PMT(0.05/12, 30*12, 100000)`, `PMT(2,12,100)`, `PMT(A2,B2,C2,D2,1)`. The first is the classic 30-year, 5 percent, $100,000 loan written out in monthly units.

## FV: what a payment stream grows to

Syntax, verbatim: "FV(rate, number_of_periods, payment_amount, [present_value], [end_or_beginning])".

- rate - "The interest rate."
- number_of_periods - "The number of payments to be made."
- payment_amount - "The amount per period to be paid."
- present_value - "[ OPTIONAL - 0 by default ]" -- a starting balance you already hold.
- end_or_beginning - "[ OPTIONAL - 0 by default ] - Whether payments are due at the end ( 0 ) or beginning ( 1 ) of each period."

Docs example: `FV(2,12,100,400)` -- twelve periods, 100 per period, starting from a present value of 400.

## PV: what a payment stream is worth today

Syntax, verbatim: "PV(rate, number_of_periods, payment_amount, [future_value], [end_or_beginning])".

- rate - "The interest rate."
- number_of_periods - "The number of payments to be made."
- payment_amount - "The amount per period to be paid."
- future_value - "[ OPTIONAL ] - The future value remaining after the final payment has been made."
- end_or_beginning - "[ OPTIONAL - 0 by default ] - Whether payments are due at the end ( 0 ) or beginning ( 1 ) of each period."

Docs example: `PV(2,12,100)`. PV is the mirror of FV: FV asks what the stream grows to, PV asks what it is worth discounted at the same rate.

## RATE: the interest rate a payment stream implies

Syntax, verbatim: "RATE(number_of_periods, payment_per_period, present_value, [future_value, end_or_beginning, rate_guess])".

- number_of_periods - "The number of payments to be made."
- payment_per_period - "The amount per period to be paid."
- present_value - "The current value of the annuity."
- future_value - "[ OPTIONAL ] - The future value remaining after the final payment has been made."
- end_or_beginning - "[ OPTIONAL - 0 by default ] - Whether payments are due at the end ( 0 ) or beginning ( 1 ) of each period."
- rate_guess - "[ OPTIONAL - 0.1 by default ] - An estimate for what the interest rate will be."

RATE is the odd one out on argument order: it starts with number_of_periods, not rate, because rate is the thing being solved for. The guess default of 0.1 matters on hard problems: RATE iterates, and a bad guess can make it fail or converge somewhere unexpected. Docs example: `RATE(12,-100,400,0,0,0.1)`.

## NPER: how many periods it takes

Syntax, verbatim: "NPER(rate, payment_amount, present_value, [future_value, end_or_beginning])".

- rate - "The interest rate."
- payment_amount - "The amount of each payment made."
- present_value - "The current value of the annuity."
- future_value - "[ OPTIONAL ] - The future value remaining after the final payment has been made."
- end_or_beginning - "[ OPTIONAL - 0 by default ] - Whether payments are due at the end ( 0 ) or beginning ( 1 ) of each period."

Docs example: `NPER(2,500,40000)`.

## The Unit Rule: rate and periods must agree

The docs are blunt about this: "Ensure that consistent units are used for rate and number_of_periods." Their example: a car loan for 36 months paid monthly means "the annual percentage rate should be divided by 12 and the number of payments is 36." The same loan paid quarterly would divide the annual rate by 4 instead. The failure mode is real: put an annual rate against a monthly period count and the payment comes back wrong by a factor of roughly twelve, silently.

## The Sign Convention: money flow direction

Sheets treats the five functions as one cash-flow picture, so the sign of each input decides the sign of the answer. Sourcing note: the money-in-positive / money-out-negative rule stated here is a derived reading of the docs' cash-flow framing -- it is supported by the docs' own examples, such as `RATE(12,-100,400,0,0,0.1)`, but it is not a verbatim Google Docs Help quote. Money you receive counts positive; money you pay out counts negative. For a loan, enter the loan amount as a positive present value and PMT returns a negative payment -- the cash leaving your account every month. Flip the loan amount to negative and the payment comes back positive. For savings, enter each contribution as a negative payment and FV returns a positive balance. The docs' own RATE example, `RATE(12,-100,400,0,0,0.1)`, shows the pattern: a negative payment against a positive present value.

## Copy-Paste Sample Sheet: loan and savings, zero cell collisions

Enter the loan block into `A2:B9` (labels in column A, values/formulas in column B) and the savings block into `D2:E10` (labels in column D, values/formulas in column E):

```text
Cells   Label               Value or formula
A2/B2   Annual rate         0.05
A3/B3   Years               30
A4/B4   Loan amount         250000
A5/B5   Monthly rate        =B2/12
A6/B6   Number of months    =B3*12
A7/B7   Monthly payment     =PMT(B5,B6,B4)
A8/B8   Total paid          =-B7*B6
A9/B9   Total interest      =B8-B4
D2/E2   Monthly savings     200
D3/E3   Savings years       10
D4/E4   Starting balance    5000
D5/E5   Annual rate         0.05
D6/E6   Monthly rate        =E5/12
D7/E7   Number of months    =E3*12
D8/E8   Future value        =FV(E6,E7,-E2,-E4)
D9/E9   Total contributed   =E2*E7+E4
D10/E10 Interest earned     =E8-E9
```

The loan block lives in A2:B9 (labels in column A, values in column B); the savings block lives in D2:E10 (labels in column D, values in column E). The two blocks are disjoint, so no formula cell collides with another block's data. For the loan, a positive loan amount in B4 makes PMT return a negative payment -- the cash leaving your account every month -- so total paid in B8 comes back positive and total interest in B9 comes back positive. For savings, each contribution is entered as a negative payment (-E2) and the starting balance as a negative present value (-E4), so the future value in E8 comes back positive.

## Sources

- [PMT -- Google Docs Editors Help](https://support.google.com/docs/answer/3093185) (accessed 2026-12-18)
- [FV -- Google Docs Editors Help](https://support.google.com/docs/answer/3093224) (accessed 2026-12-18)
- [PV -- Google Docs Editors Help](https://support.google.com/docs/answer/3093243) (accessed 2026-12-18)
- [RATE -- Google Docs Editors Help](https://support.google.com/docs/answer/3093257) (accessed 2026-12-18)
- [NPER -- Google Docs Editors Help](https://support.google.com/docs/answer/3093183) (accessed 2026-12-18)

*Published by AllieCat Productions (online digital publishing & tools).*
