---
title: "n8n Data Shaping Guide: Edit Fields (Set), Summarize and Date & Time Nodes"
date: "2026-12-18"
lane: "08"
slug: "n8n-edit-fields-set-summarize-datetime-data-transform-guide"
author: "AllieCat Productions"
description: "n8n data shaping guide: Edit Fields modes and dot notation, Summarize aggregations and split fields, and Date & Time operations with timezone control."
tags: ["n8n", "data-shaping", "edit-fields", "summarize", "date-and-time", "workflow-automation"]
draft: false
categories: ["Workflow Automation"]
review_passes: 3
---

# n8n Data Shaping Guide: Edit Fields (Set), Summarize and Date & Time Nodes

Every workflow that pulls data from somewhere and feeds it to something else ends up with a reshaping problem: fields with the wrong names, rows that need grouping, timestamps in a format nobody asked for. n8n ships three core nodes in the `n8n-nodes-base` package that cover most of that ground: Edit Fields (Set) for renaming and recasting fields, Summarize for aggregating items, and Date & Time for moving dates around. This guide walks through all three using the official n8n documentation (accessed 2026-12-18), including the parameters, modes, and caveats that actually bite you in real workflows.

## Edit Fields (Set)

The Edit Fields node creates and updates fields on incoming items. The first decision is the **Mode** parameter. From the official docs: "You can either use **Manual Mapping** to edit fields using the GUI or **JSON** to write JSON that n8n adds to the input data." Manual Mapping is the point-and-click route; JSON mode lets you define the whole output shape as JSON with expressions inside it.

In Manual Mapping, you configure fields by dragging and dropping values from **INPUT** into the **Fields to Set** area. The default behavior when you drag a value is that n8n sets the value's name as the field name, and the field value contains an expression which accesses the value. If you would rather pin literal values, hover over a field and n8n displays the **Fixed | Expressions** toggle; you can do this for both the name and the value of the field.

One caveat worth knowing: if a value is empty (`null` or undefined), the node sets the field to `null` rather than dropping it or leaving it unset. From node version 3.5, the node also writes date and time values as text in ISO 8601 format, including inside objects and arrays.

### Include Other Input Fields

By default, Edit Fields (Set) outputs only the fields you define. Turn on **Include Other Input Fields** to keep input fields that you don't set in **Fields to Set**. When you turn it on, you choose which input fields to keep in **Input Fields to Include** with one of three options:

- **All**: keep every input field.
- **Selected**: keep only the fields you list in **Fields to Include**.
- **All Except**: keep every field except the ones you list in **Fields to Exclude**.

If the input data includes binary data, the node keeps it in the output; add the **Strip Binary Data** option and leave it on to remove binary data instead (available from node version 3.4). There is also an **Ignore Type Conversion Errors** option, available in Manual Mapping only, which lets n8n ignore some data type errors when mapping fields.

### Dot notation

By default, n8n supports dot notation for field names, which lets you build nested output objects directly in the Set node. A field named `order.total` lands inside an `order` object instead of becoming a flat key with a dot in it. You can switch the behavior off with **Add Option** > **Support Dot Notation** if you ever need a literal dotted key.

A typical Set configuration looks like this. The block is a conceptual parameter-shape illustration, not pasteable n8n workflow-export JSON -- a real Set node export (node version 3.3+) nests its fields under `assignments.assignments`, with each entry carrying an `id`, `name`, `type`, and `value`:

```json
{
  "mode": "Manual Mapping",
  "fieldsToSet": [
    {
      "name": "full_name",
      "value": "={{$json.first_name + ' ' + $json.last_name}}"
    },
    {
      "name": "order.total_usd",
      "value": "={{$json.total_cents / 100}}"
    }
  ],
  "includeOtherFields": true,
  "includeOtherFieldsMode": "all"
}
```

## Summarize

The Summarize node aggregates items together, in a manner similar to Excel pivot tables. You pick an aggregation per field, optionally group the results, and get one summarized item back out.

### Fields to Summarize

Use the **Fields to Summarize** parameter to define how you want to summarize your input data. The **Aggregation** options include:

- **Append**: append values, with an **Include Empty Values** choice.
- **Average**: calculate the numeric average of your input data.
- **Concatenate**: combine together values in your input data, with an **Include Empty Values** choice and a **Separator** option for what gets inserted between concatenated values.
- **Count**: count the total number of values in your input data.
- **Count Unique**: count the number of unique values in your input data.
- **Max**: find the highest numeric value in your input data.
- **Min**: find the lowest numeric value in your input data.
- **Sum**: add up the numeric values in your input data.

### Fields to Split By

**Fields to Split By** takes the name of the input fields that you want to split the summary by, similar to a group by in a pivot table. To enter multiple fields to split by, enter a comma-separated list. Dot notation is enabled by default for these fields too, so you can split by child fields in the format `parent.child`.

A sales example from the docs: if your input data contains columns for `Sales Rep` and `Deal Amount`, you split by `Sales Rep` and sum `Deal Amount` to get one row per rep. Two node options are worth knowing: **Continue if Field Not Found** keeps the node running with a single empty item when a summarized field is missing from every input item (the default is to throw an error), and **Output Format** -- recommended by the docs when you use **Fields to Split By** -- decides whether each split lands in its own output item (**Each Split in a Separate Item**) or everything lands in a single item listing the splits (**All Splits in a Single Item**).

The block below is a conceptual parameter-shape illustration, not pasteable workflow-export JSON -- a real Summarize node export nests its aggregation rows under `fieldsToSummarize.values`:

```json
{
  "fieldsToSummarize": [
    {
      "fieldToSummarize": "order.total_usd",
      "aggregation": "sum",
      "aggregate": "all"
    },
    {
      "fieldToSummarize": "order.status",
      "aggregation": "concatenate",
      "separator": ", ",
      "includeEmptyValues": false
    }
  ],
  "fieldsToSplitBy": "customer.region"
}
```

## Date & Time

The Date & Time node manipulates date and time data and converts it to different formats. It ships a fixed list of operations, and each operation has its own parameters:

- **Add to a Date**: add a specified amount of time to a date.
- **Subtract From a Date**: subtract a specified amount of time from a date.
- **Extract Part of a Date**: extract part of a date, such as the year, month, or day.
- **Format a Date**: transform a date's format to a new format using preset options or a custom format string.
- **Get Current Date**: get the current date, and choose whether to include the current time.
- **Get Time Between Dates**: calculate the amount of time in specific units between two dates.
- **Round a Date**: round a date up or down to the nearest unit of your choice, such as month or week.

For **Add to a Date**, the parameters are **Date to Add To** (the date you want to change), **Time Unit to Add** (the time unit for the duration), **Duration** (the number of time units to add), and **Output Field Name** (where the new date lands). The operation has one option, **Include Input Fields**, which keeps the original fields in the output alongside the computed date.

### Timezone handling

Timezone control lives in the date operations. The **Use Workflow Timezone** option decides whether the node uses the input's time zone or the workflow's. The **Timezone** parameter sets the timezone to use explicitly; if left blank, the node uses the n8n instance's timezone. For UTC, the docs point out that you can use `GMT` for the +00:00 timezone.

One more route worth knowing: you can also work with date and time in the Code node, and in expressions in any node, so Date & Time is not the only way to do this -- but it is the way that stays visible in the workflow canvas.

The block below is a conceptual parameter-shape illustration, not pasteable workflow-export JSON -- it shows the parameter names of a Format a Date operation:

```json
{
  "operation": "formatDate",
  "date": "={{$json.created_at}}",
  "format": "custom",
  "formatString": "yyyy-MM-dd HH:mm",
  "timezone": "Etc/UTC",
  "outputFieldName": "created_local"
}
```

## Putting the three nodes together

A common shape: a webhook or trigger receives raw JSON, Edit Fields (Set) renames and retypes the fields and keeps anything it does not touch via **Include Other Input Fields**, Summarize groups the result by a child field using dot notation in **Fields to Split By**, and Date & Time converts timestamps to the format your downstream system wants, with the workflow timezone set explicitly so the output does not drift when the n8n instance timezone changes. Chain them in that order and you have a complete reshape pass without leaving the core node set.

## Sources

- [Edit Fields (Set) -- n8n Documentation](https://raw.githubusercontent.com/n8n-io/n8n-docs/main/docs/integrations/builtin/core-nodes/n8n-nodes-base.set.md) (accessed 2026-12-18)
- [Summarize -- n8n Documentation](https://raw.githubusercontent.com/n8n-io/n8n-docs/main/docs/integrations/builtin/core-nodes/n8n-nodes-base.summarize.md) (accessed 2026-12-18)
- [Date & Time -- n8n Documentation](https://raw.githubusercontent.com/n8n-io/n8n-docs/main/docs/integrations/builtin/core-nodes/n8n-nodes-base.datetime.md) (accessed 2026-12-18)

*Published by AllieCat Productions (online digital publishing & tools).*
