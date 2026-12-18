---
title: "n8n Filter, Sort, Limit & Compare Datasets: Data-Shaping Guide"
date: "2026-12-17"
lane: "08"
slug: "n8n-filter-sort-limit-compare-datasets-data-shaping-guide"
author: "AllieCat Productions"
description: "Shape n8n items with the four core data-shaping nodes: Filter conditions, Sort types, Limit max-items behavior, and Compare Datasets branches."
tags: ["n8n", "workflow-automation", "data-shaping", "filter", "sort", "limit", "compare-datasets"]
draft: false
categories: ["Workflow Automation"]
review_passes: 3
---

# n8n Filter, Sort, Limit & Compare Datasets: Data-Shaping Guide

Every n8n workflow moves items from triggers into actions, and the four core data-shaping nodes -- Filter, Sort, Limit, and Compare Datasets -- are how you reshape that item stream in between. Per the official n8n docs, Filter passes matching items on and omits the rest, Sort organizes lists in a desired ordering, Limit removes items beyond a defined maximum, and Compare Datasets compares data from two input streams. This guide walks through each node's documented parameters and options, with verbatim quotes from the official documentation, plus the failure modes the docs themselves call out.

## Quick Copy-Paste Summary

A typical shaping pipeline: keep only the items you care about, order them, trim to what fits downstream, and diff two data streams when you need to reconcile them.

```text
Trigger -> Filter (keep matching items) -> Sort (order by field) -> Limit (keep first N) -> action node
```

Sample order data used in the examples below:

```json
[
  {"id": 1, "status": "shipped", "total": 120.5},
  {"id": 2, "status": "pending", "total": 45.0},
  {"id": 3, "status": "shipped", "total": 89.99}
]
```

## Filter: Conditions, Type Handling, and Case Control

The docs define the node's core behavior like this: "Filter items based on a condition. If the item meets the condition, the Filter node passes it on to the next node in the Filter node output. If the item doesn't meet the condition, the Filter node omits the item from its output."

Build the filter with **Conditions**. Per the docs: "Use the data type dropdown to select the data type and comparison operation type for your condition. For example, to filter for dates after a particular date, select Date & Time > is after." The fields and values you enter change based on the data type and comparison you select, and you use **Add condition** to create more conditions.

Combining conditions works one of two ways:

- Keep items when they meet **all** conditions: create two or more conditions and select **AND** in the dropdown between them.
- Keep items when they meet **any** of the conditions: create two or more conditions and select **OR** in the dropdown between them.

One documented constraint: "You can't create a mix of AND and OR rules."

Illustrative walkthrough with the sample order data above: a Filter condition matching `status` against `shipped` keeps ids 1 and 3 and omits id 2.

The docs list two node options:

| Option | Documented behavior |
|---|---|
| Ignore Case | "Whether to ignore letter case (turned on) or be case sensitive (turned off)." |
| Less Strict Type Validation | "Whether you want n8n to attempt to convert value types based on the operator you choose (turned on) or not (turned off). Turn this on when facing a "wrong type:" error in your node." |

Less Strict Type Validation is the documented mechanism for type conversion between your data's types and the operator's expected type -- turn it on when a condition rejects items that only differ in how the value is typed. As a practical convention (not a documented rule): when a Filter condition misbehaves, check the data type dropdown selection first, then reach for Less Strict Type Validation before rewriting upstream data.

## Sort: Simple, Random, and Code

The docs introduce the node like this: "Use the Sort node to organize lists of items in a desired ordering, or generate a random selection."

One documented behavior matters before you sort anything: "The Sort operation uses the default JavaScript operation where the elements to be sorted are converted into strings and their values compared." That means a column of numbers can sort the way strings sort (10 before 9) unless you handle it -- the docs point to Mozilla's guide to Array sort for the underlying behavior.

Illustrative walkthrough with the sample order data above: sorting by `total` with Simple ascending compares the values as strings, so id 1's `120.5` lands before id 3's `89.99` (and before id 2's `45.0`); numeric ascending order would be 45.0, 89.99, 120.5.

There are three sort types:

| Type | Documented behavior |
|---|---|
| Simple | "Performs an ascending or descending sort using the selected fields." |
| Random | "Creates a random order in the list." |
| Code | "Input custom JavaScript code to perform the sort operation. This is a good option if a simple sort won't meet your needs." |

With **Simple** selected, you use the **Add Field To Sort By** button to input the **Field Name**, and select whether to use **Ascending** or **Descending** order.

Simple also has a **Disable Dot Notation** option. Per the docs: "By default, n8n enables dot notation to reference child fields in the format parent.child. Use this option to disable dot notation (turned on) or to continue using dot (turned off)." Keep it off (the default) when sorting by nested fields like `order.total`; turn it on only if a field name legitimately contains a dot.

With **Code** selected, you enter custom JavaScript in the **Code** input field. As a practical convention (not a documented rule): numeric sorting that the string-based default gets wrong is the classic case for switching Sort to Code and comparing numbers explicitly.

## Limit: Max Items, First or Last

The docs introduce the node like this: "Use the Limit node to remove items beyond a defined maximum number. You can choose whether n8n takes the items from the beginning or end of the input data."

**Max Items**: "Enter the maximum number of items that n8n should keep. If the input data contains more than this value, n8n removes the items."

The **Keep** parameter has two options:

| Option | Documented behavior |
|---|---|
| First Items | "Keeps the Max Items number of items from the beginning of the input data." |
| Last Items | "Keeps the Max Items number of items from the end of the input data." |

Use **Last Items** when the input stream is ordered oldest-to-newest and you want the most recent N items rather than the first N.

Illustrative walkthrough with the sample order data above: Max Items = 1 with Keep set to First Items keeps only id 1.

## Compare Datasets: Two Inputs, Four Branches

The docs introduce the node like this: "The Compare Datasets node helps you compare data from two input streams."

Set up the comparison with these documented parameters:

1. Decide which fields to compare. In **Input A Field**, enter the name of the field you want to use from input stream A. In **Input B Field**, enter the name of the field you want to use from input stream B.
2. Optional: you can compare by multiple fields. Select **Add Fields to Match** to set up more comparisons.
3. Choose how to handle differences in **When There Are Differences**, which offers four modes:

| Mode | Documented behavior |
|---|---|
| Use Input A Version | "treat input stream A as the source of truth" |
| Use Input B Version | "treat input stream B as the source of truth" |
| Use a Mix of Versions | Use **Prefer** to select either Input A Version or Input B Version as the main source of truth; enter exception fields under **For Everything Except** to pull from the other input source, as a comma-separated list |
| Include Both Versions | "include both input streams in the output, which may make the structure more complex" |

4. Decide whether to use **Fuzzy Compare**. Per the docs: "When turned on, the comparison will tolerate small type differences when comparing fields. For example, the number 3 and the string 3 are treated as the same with Fuzzy Compare turned on, but wouldn't be treated the same with it turned off."

Item comparison is a two stage process, per the docs:

1. n8n checks if the values of the fields you selected to compare match across both inputs.
2. If the fields to compare match, n8n then compares all fields within the items, to determine if the items are the same or different.

Three node options refine the comparison. **Fields to Skip Comparing**: enter field names to ignore in the comparison. The docs' example: if you compare two datasets using `person.language` as the fields to match, items come back as different when the names differ; add `person.name` to **Fields to Skip Comparing** and they come back as matching. **Disable Dot Notation**: whether to disallow referencing child fields using `parent.child` in the field name (turned on) or allow it (turned off, default). **Multiple Matches**: choose how to handle duplicate data -- the default is **Include All Matches**, or you can choose **Include First Match Only**. In the docs' duplicate example, the default returns three items in the Same Branch tab; Include First Match Only returns two, keeping only the first occurrence of each matching item.

There are four output options:

| Branch | Documented behavior |
|---|---|
| In A only Branch | "Contains data that occurs only in the first input." |
| Same Branch | "Contains data that's the same in both inputs." |
| Different Branch | "Contains data that's different between inputs." |
| In B only Branch | Contains data that occurs only in the second input (Input B). |

As a practical convention (not a documented rule): a reconciliation workflow typically drops the In A only and In B only branches into separate cleanup paths and sends the Same and Different branches onward for merging or review.

## Common Failure Modes & Practical Fixes

- **"wrong type:" errors in Filter.** The docs' fix is direct: turn on Less Strict Type Validation so n8n attempts to convert value types based on the operator you choose.
- **Numbers sorting like strings.** The documented default converts elements to strings before comparing. Switch Sort to the Code type and compare numbers explicitly when the default ordering is wrong. As a practical convention: sort after filtering so you only order the items you actually keep.
- **Compare Datasets flagging whole datasets as different.** Check the two stage comparison: if the match fields align but other fields differ, items land in Different. Use Fields to Skip Comparing for fields that should not participate, exactly as in the docs' person.language example.
- **Type mismatches between inputs (3 vs "3").** Turn on Fuzzy Compare so the comparison tolerates small type differences.
- **Duplicate keys producing noisy output.** Use the Multiple Matches option: Include All Matches (default) keeps every occurrence; Include First Match Only keeps just the first.

## Sources

The guide quotes the official n8n documentation (accessed 2026-12-17):

- Filter: https://raw.githubusercontent.com/n8n-io/n8n-docs/main/docs/integrations/builtin/core-nodes/n8n-nodes-base.filter.md
- Sort: https://raw.githubusercontent.com/n8n-io/n8n-docs/main/docs/integrations/builtin/core-nodes/n8n-nodes-base.sort.md
- Limit: https://raw.githubusercontent.com/n8n-io/n8n-docs/main/docs/integrations/builtin/core-nodes/n8n-nodes-base.limit.md
- Compare Datasets: https://raw.githubusercontent.com/n8n-io/n8n-docs/main/docs/integrations/builtin/core-nodes/n8n-nodes-base.comparedatasets.md

*Published by AllieCat Productions (online digital publishing & tools).*
