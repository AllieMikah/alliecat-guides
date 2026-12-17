---
title: "n8n Expressions, Code Node & Data Structure Cookbook: $json, $input & Safe Item Transforms"
date: "2026-12-17"
lane: "08"
slug: "n8n-expressions-code-node-data-structure-cookbook"
author: "AllieCat Productions"
description: "Copy-paste n8n cookbook: item array structure, $json, $input.all(), Code node execution modes, and safe transforms with fixes for common failure modes."
tags: ["n8n", "automation", "expressions", "code-node", "data-transforms"]
draft: false
categories: ["Workflow Automation"]
review_passes: 3
---

# n8n Expressions, Code Node & Data Structure Cookbook: $json, $input & Safe Item Transforms

n8n moves data between nodes as an array of items. Once you can picture that array, expressions, the Code node, and the visual transformation nodes all snap into place. This guide quotes the canonical n8n documentation directly, separates documented behavior from practical workflow conventions, and ends with copy-paste recipes plus a failure-mode table.

## Quick Copy-Paste Summary / Deliverable

- Data between nodes is an array of objects; each item wraps its payload under the key `json`, and optional binary data under `binary` (n8n docs, "Understand n8n's data structure").
- In expressions, `{{ $json.field }}` reads the current item; `$input.all()`, `$input.first()`, `$input.item`, `$input.last()`, and `$input.params` read the current node's input; `$('Node Name').all()` and `$('Node Name').first()` read another node's output.
- The Code node has two modes: `Run Once for All Items` (the default) and `Run Once for Each Item`.
- In Code node JavaScript, return an array of items shaped `{ json: { ... } }` (wrap every item).
- Practical convention: dedupe with a `Set`, flatten nested arrays by pushing one item per row, and merge earlier-node fields with `$('Node Name').first().json`.

Minimal working example (Code node, Run Once for All Items):

```javascript
const out = [];
for (const item of $input.all()) {
  out.push({ json: { id: item.json.id, name: item.json.name } });
}
return out;
```

## Exact Configuration / Step-by-Step Walkthrough

### Step 1: Learn the item shape

The n8n data structure documentation states: "In n8n, all data passed between nodes is an array of objects." Each item wraps its payload in another object:

```javascript
[
  {
    // For most data: wrap each item in another object, with the key 'json'
    json: {
      apple: "beets",
      carrot: { dill: 1 }
    },
    // For binary data: wrap each item in another object, with the key 'binary'
    binary: {
      "apple-picture": {
        data: "....",        // Base64 encoded binary data (required)
        mimeType: "image/png" // Best practice to set if possible (optional)
      }
    }
  }
]
```

Documented behavior: the `json` key carries most data; the `binary` key carries binary data, where `data` is base64 encoded and required, and `mimeType` is optional but best practice to set when possible.

The same page documents the Code-node return shape in its "Skipping the json key and array syntax" section: "From 0.166.0 on, when using the Function node or Code node, n8n automatically adds the json key if it's missing. It also automatically wraps your items in an array ([]) if needed." Code-node returns therefore follow the documented item structure -- an array of `{ json: ... }` objects -- and n8n backfills the `json` key and the array wrapper when they are missing.

### Step 2: Choose Expressions, a transformation node, or the Code node

The n8n "Expressions versus data nodes" page describes the split:

- Expressions: "Expressions are small pieces of JavaScript-like code you put directly into node parameters using n8n's {{ ... }} syntax." The comparison grid's "Use when you need to..." cell for Expressions reads "Set a single parameter value using existing data", with examples "Pull {{$json.city}}, format dates, simple math".
- Other data transformation nodes: "Perform common operations with a visual interface" -- "Aggregate items, split arrays, sort data, remove duplicates."
- Code node: "Write full JavaScript/Python for complex transformations" -- "Restructure data, loop through items, use external libraries."
- AI Transform node: "Generate transformation code from natural language" -- examples "Group by user and sum totals, categorize by sentiment".

The page's comparison grid carries an "Available on" column: Expressions, Code node, and Other data transformation nodes are each listed as "Cloud and Self-hosted"; the AI Transform node is listed as "Cloud only". Practical convention: use an expression for a one-field pull, a visual node for aggregate/split/sort/dedupe, and the Code node when you need loops, restructuring, or libraries.

### Step 3: Read the current node's input in expressions

The expression reference page for node input data documents these methods verbatim:

- `$input.all()` -- "Returns an array of the current node's input items." Syntax: `$input.all(branchIndex?, runIndex?)`. Returns: Array. Parameters: `branchIndex` (Number, optional) -- "The output branch index of the node to use. Defaults to the first branch (index 0)"; `runIndex` (Number, optional) -- "The run of the node to use. Defaults to the first run (index 0)."
- `$input.first()` -- "Returns the current node's first input item." Syntax: `$input.first(branchIndex?, runIndex?)`. Returns: Item, with the same optional parameters.
- `$input.item` -- "Returns the input item currently being processed." Syntax: `$input.item`. Returns: Item.
- `$input.last()` -- "Returns the current node's last input item." Syntax: `$input.last(branchIndex?, runIndex?)`. Returns: Item.
- `$input.params` -- "The configuration settings of the current node. These are the parameters you fill out within the node when configuring it (e.g. its operation)." Syntax: `$input.params`. Returns: NodeParams.

### Step 4: Read another node's output in expressions

The expression reference page for node output data documents:

- `$('Node Name').all()` -- "Returns an array of the node's output items." Syntax: `$('Node Name').all(branchIndex?, runIndex?)`. Returns: Array. `branchIndex` defaults to the first branch (index 0); `runIndex` defaults to the first run (index 0).
- `$('Node Name').first()` -- "Returns the first item output by the node." Syntax: `$('Node Name').first(branchIndex?, runIndex?)`. Returns: Item, with the same optional parameters.
- `$('Node Name').item` -- "Returns the matching item, i.e. the one used to produce the current item in the current node." Syntax: `$('Node Name').item`. Returns: Item.

The same page also documents `$('Node Name').itemMatching()` -- "Returns the matching item, i.e. the one used to produce the item in the current node at the specified index." (syntax `$('Node Name').itemMatching(currentItemIndex?)`), `$('Node Name').last()` -- "Returns the last item output by the node", `$('Node Name').params` -- "The configuration settings of the given node. These are the parameters you fill out within the node's UI (e.g. its operation)", and `$('Node Name').isExecuted` -- "Is true if the node has executed, false otherwise". Practical convention: reach back with `$('Node Name').first().json` for single-row lookups, and use `.all()` with an index map when both sides have multiple items.

### Step 5: Use the Code node's execution modes

The Code node documentation states:

- "Mode Run Once for All Items: the default. The code runs once, no matter how many input items there are."
- "Run Once for Each Item: the code runs once for every input item."
- "Language From node version 2, choose JavaScript or Python. Node version 1 always runs JavaScript."
- "The Code node supports Node.js." Supported JavaScript features include "Promises. Instead of returning the items directly, you can return a promise which resolves accordingly." and "Writing to your browser console using console.log. This is useful for debugging and troubleshooting your workflows."
- "The Code node replaces the Function and Function Item nodes from n8n 0.198.0."

Practical convention: in `Run Once for All Items`, loop over `$input.all()` and return the full array; in `Run Once for Each Item`, work with `$input.item` (the item currently being processed) and return one item-shaped object per run. The mode restriction to state clearly: `$input.item` is the per-item accessor -- in `Run Once for Each Item` it resolves to the item currently being processed in that run, while in the default `Run Once for All Items` mode the code runs once for all items and `$input.item` resolves to the first input item (index 0), so loop over `$input.all()` there. The Code node reference marks `$json` (the shorthand for `$input.item.json`) as available "when running once for each item", and marks `$binary` as not available in the Code node at all.

## Expression vs Code Node Lookup Table

| Need | Expression syntax | Code node equivalent | Documented source |
| --- | --- | --- | --- |
| Current field | `{{ $json.city }}` | `item.json.city` inside an `$input.all()` loop | n8n expressions page shows `{{$json.city}}`; Code node loops over input items (convention) |
| All input items | `$input.all()` | `$input.all()` | Node input data reference: "Returns an array of the current node's input items" |
| First input item | `$input.first()` | `$input.first()` | Node input data reference: "Returns the current node's first input item" |
| Item being processed | `$input.item` | `$input.item` | Node input data reference: "Returns the input item currently being processed" |
| Last input item | `$input.last()` | `$input.last()` | Node input data reference: "Returns the current node's last input item" |
| Node configuration | `$input.params` | `$input.params` | Node input data reference: "The configuration settings of the current node" |
| Another node's output | `$('Node Name').all()` / `$('Node Name').first()` | `$('Node Name').all()` / `$('Node Name').first()` | Node output data reference documents both call shapes |

## Copy-Paste Code Node Recipes

All recipes below assume the Code node in `Run Once for All Items` mode, JavaScript, and node version 2. They are practical conventions built on the documented methods above.

Recipe 1 -- dedupe items by full JSON payload:

```javascript
const seen = new Set();
const out = [];
for (const item of $input.all()) {
  const key = JSON.stringify(item.json);
  if (!seen.has(key)) {
    seen.add(key);
    out.push(item);
  }
}
return out;
```

Recipe 2 -- flatten a nested array into multiple items:

```javascript
const out = [];
for (const item of $input.all()) {
  // Assumes each row is an object; spread merges its fields over the parent item.
  const { rows = [], ...parent } = item.json;
  for (const row of rows) {
    out.push({ json: { ...parent, ...row } });
  }
}
return out;
```

Recipe 3 -- merge fields from an earlier node into every current item:

```javascript
const lookup = $('Webhook').first().json;
return $input.all().map(item => ({
  json: { ...item.json, orderId: lookup.orderId, region: lookup.region }
}));
```

Recipe 4 -- guard against empty input before transforming:

```javascript
const items = $input.all();
if (items.length === 0) {
  console.log("No input items; nothing to transform.");
  return [];
}
return items.map(item => ({ json: { total: item.json.amount * 1.0 } }));
```

## Common Failure Modes & Practical Fixes

| Failure mode | Symptom | Practical fix | Source |
| --- | --- | --- | --- |
| Returning raw objects without the `{ json: ... }` wrapper | Pre-0.166.0 builds lack auto-backfill, and mixed payloads (e.g. `json` + `binary`) can mis-shape items if left implicit | Wrap every returned item explicitly: `return items.map(i => ({ json: i.json }))` | This guide |
| Item pairing mismatch | `$('Node Name').first()` silently pairs with the wrong row when the referenced node emitted multiple items | Use `.all()` on both sides and zip by index, or pin the single-row source first | This guide |
| Mode confusion between Run Once for All Items and Run Once for Each Item | Code written for one mode returns nested or duplicated items in the other | In Each Item mode, `$input.item` resolves to the item currently being processed -- return one `{ json: ... }` object per run; in All Items mode, `$input.item` resolves to the first input item (index 0), so loop over `$input.all()` and return the full array | This guide |
| Empty input array | Transform throws on `item.json` access or returns nothing silently | Guard with `if (items.length === 0) return [];` before looping | This guide |
| Assuming expression variables exist inside Code node code | `$json` referenced in Code node JavaScript behaves differently than in expression fields | Use `$input.item.json` / `$input.all()` inside Code node; keep `$json` for expression fields | This guide |
| Branch or run ambiguity | `branchIndex` / `runIndex` default to index 0, so a multi-branch node returns the first branch unexpectedly | Pass the documented optional `branchIndex` / `runIndex` arguments when the node has multiple branches or runs | This guide |

## Sources

All pages accessed 2026-12-17:

- https://docs.n8n.io/build/work-with-data/understand-n8ns-data-structure
- https://docs.n8n.io/build/work-with-data/expressions-versus-data-nodes
- https://docs.n8n.io/build/work-with-data/transform-data/expression-reference/nodeinputdata
- https://docs.n8n.io/build/work-with-data/transform-data/expression-reference/nodeoutputdata
- https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.code

*Published by AllieCat Productions (online digital publishing & tools).*
