---
title: "n8n Schedule Trigger, Wait Node and Loop Over Items Rate-Limiting Guide"
date: "2026-12-17"
lane: "08"
slug: "n8n-schedule-trigger-wait-loop-rate-limiting-guide"
author: "AllieCat Productions"
description: "Run n8n workflows on Schedule Trigger intervals, pace API calls with the Wait node, and batch items with Split in Batches to respect rate limits."
tags: ["n8n", "automation", "schedule-trigger", "rate-limiting", "wait-node", "api-workflows"]
draft: false
categories: ["Workflow Automation"]
review_passes: 3
---

# n8n Schedule Trigger, Wait Node and Loop Over Items Rate-Limiting Guide

Schedule Trigger starts workflows on a fixed schedule, the Wait node pauses an execution until a time passes or an external event arrives, and Split in Batches feeds large item lists through downstream nodes in controlled chunks. Chained together, they form the standard n8n pattern for calling rate-limited APIs: schedule the run, batch the items, call the API, wait between iterations, and collect results.

This guide quotes the documented behavior from the three official n8n node pages: Schedule Trigger, Wait, and Split in Batches.

## Quick Copy-Paste Summary / Deliverable

Base architecture for a rate-limited API poller:

```text
Schedule Trigger (Trigger Interval, or Custom Cron)
  -> Split in Batches (Batch Size)
    -> HTTP Request (call the rate-limited API)
    -> Wait (After Time Interval, e.g. 2 seconds)
    -> wire the Wait output back into the Loop Over Items input
```

Cron and batch-wait checklist:

- Pick one Trigger Interval per Trigger Rule; add multiple Trigger Rules to run the node on different schedules.
- For Custom (Cron) expressions, remember cron uses standard month and weekday numbers, so a month value like 11 means November, not the eleventh day.
- Save and publish the workflow -- Schedule Trigger only fires for published workflows. (Older n8n UIs used Active; the current docs say publish.)
- Set Batch Size to the largest chunk the upstream API tolerates, then tune Wait Amount between iterations when you see HTTP 429 responses. This 429 pacing is practical application of the documented Wait/Batch mechanics, not a verbatim docs quote -- HTTP 429 is the upstream API's rate-limit signal.
- Keep waits under 65 seconds when you want the execution to stay in memory. The docs state the under-65s case verbatim; treating longer waits (>=65s) as offloading execution data to the database is the documented complement, labeled as inference rather than a verbatim quote.
- Use `$execution.resumeUrl` when an external service (for example a webhook sender at `https://example.com`) needs the resume URL: it is generated at runtime while the workflow executes, just before the Wait node pauses, is yet-to-be-generated until that moment, and is unique to each execution.

## Exact Configuration / Step-by-Step Walkthrough

### Step 1: Publish the workflow so the trigger can fire

"Use the Schedule Trigger node to run workflows at fixed intervals and times. This works in a similar way to the Cron software utility in Unix-like systems."

The docs are explicit about the publish requirement: "You must publish the workflow If a workflow uses the Schedule node as a trigger, make sure that you save and publish the workflow." An unpublished workflow is the most common reason a schedule never fires.

### Step 2: Choose the Trigger Interval

"Use the Trigger Interval to select the time interval unit of measure to schedule the trigger for. All other parameters depend on the interval you select."

The documented choices are: "Seconds trigger interval Minutes trigger interval Hours trigger interval Days trigger interval Weeks trigger interval Months trigger interval Custom (Cron) interval"

Multiple rules are supported: "You can add multiple Trigger Rules to run the node on different schedules." One practical convention: use a second Trigger Rule for a catch-up run (for example, a daily rule plus a Monday-morning rule) instead of cramming both into one cron expression.

Two version-specific behaviors are documented:

- "From node version 1.3, a value out of range stops the trigger with an error when you publish the workflow."
- "This page describes node version 1.4, the default for new Schedule Trigger nodes."

For cron specifically, the documented behavior change is: "Cron expressions use standard month and weekday numbers."

### Step 3: Check the timezone the trigger actually uses

"The node relies on the timezone setting. n8n uses either: The workflow timezone, if set."

Falling back to the instance: "The n8n instance timezone, if the workflow timezone isn't set. The default is America/New York for self-hosted instances."

So a self-hosted instance with no workflow-level timezone runs Schedule Trigger on America/New York time. Set the workflow timezone when you need a different reference.

### Step 4: Configure the Wait node resume mode

"The Wait node can Resume on the following conditions: After Time Interval: The node waits for a certain amount of time. At Specified Time: The node waits until a specific time. On Webhook Call: The node waits until it receives an HTTP call. On Form Submitted: The node waits until it receives a form submission."

For After Time Interval, the documented fields are: "Wait Amount: Enter the amount of time to wait. The default is 5." and "Wait Unit: Select the unit of measure for the Wait Amount" -- the docs note the current node's default is "because its default is 5 seconds" (older setups defaulted to 1 hour).

Offloading behavior: "For wait times less than 65 seconds, the workflow doesn't offload execution data to the database. Instead, the process continues to run and the execution resumes after the specified interval passes." The >=65s half -- waits of 65 seconds or more persist execution state in the database, which is what lets long pauses survive server activity -- is inferred from that documented under-65s rule, not a separate verbatim quote.

Time behavior: "The n8n server time is always used regardless of the timezone setting." Workflow timezone changes do not shift Wait intervals.

For webhook-based resume: "The Wait node provides the $execution.resumeUrl variable so that you can reference and send the yet-to-be-generated URL wherever needed, for example to a third-party service or in an email." And: "This generated URL is unique to each execution" -- so a workflow can contain multiple Wait nodes without collisions.

### Step 5: Batch the items with Split in Batches

The core parameter: "Batch Size Enter the number of items to return with each call."

The Reset option: "Reset If turned on, the node will reset with the current input-data newly initialized with each loop. Use this when you want the Loop Over Items node to treat incoming data as a new set of data instead of a continuation of previous items."

The output structure: "with each iteration, returns a predefined amount of data through the loop output. When the node execution completes, it combines all of the processed data and returns it through the done output."

Practical reading: the `loop` output carries one batch at a time (wire your API-calling node and the Wait node into it), while the `done` output carries the combined result when every batch has been processed.

### Step 6: Wire the rate-limit pacing loop

1. Connect Split in Batches `loop` output to your HTTP Request node.
2. Connect the HTTP Request output to a Wait node set to After Time Interval (for example, Wait Amount 2, Wait Unit Seconds).
3. Wire the Wait output back into the Loop Over Items input so the next batch starts.
4. Connect the `done` output to whatever consolidates results (for example, a response or storage node).

This is the standard pairing: loop the final node back into the loop, and let Wait enforce the gap between API calls.

## Nodes & Parameters Reference Table

| Node | Parameter / behavior | Documented value or action |
| --- | --- | --- |
| Schedule Trigger | Trigger Interval | Seconds, Minutes, Hours, Days, Weeks, Months, Custom (Cron) |
| Schedule Trigger | Trigger Rules | Add multiple rules to run the node on different schedules |
| Schedule Trigger | Timezone | Workflow timezone if set, else instance timezone; self-hosted default is America/New York |
| Schedule Trigger | Publish requirement | Save and publish the workflow for the trigger to fire |
| Schedule Trigger | Out-of-range values | From node version 1.3, stops the trigger with an error when you publish |
| Schedule Trigger | Node version | New workflows use node version 1.4 |
| Wait | Resume modes | After Time Interval, At Specified Time, On Webhook Call, On Form Submitted |
| Wait | Wait Amount | Default is 5 |
| Wait | Wait Unit | Unit of measure for Wait Amount; current node default is seconds |
| Wait | Execution offload | Waits under 65 seconds do not offload execution data to the database |
| Wait | Time reference | n8n server time is always used regardless of the timezone setting |
| Wait | $execution.resumeUrl | Unique per execution; usable in emails or third-party services |
| Split in Batches | Batch Size | Number of items to return with each call |
| Split in Batches | Reset | Re-initializes input data with each loop; treats incoming data as a new set |
| Split in Batches | loop output | Predefined amount of data per iteration |
| Split in Batches | done output | Combined processed data returned when execution completes |

## Common Failure Modes & Practical Fixes

| Failure mode | Practical fix |
| --- | --- |
| Schedule Trigger never fires | Save and publish the workflow; unpublished schedules stay silent |
| Trigger fires at the wrong local time | Check workflow timezone vs instance timezone; self-hosted default is America/New York |
| Trigger errors on publish | Out-of-range interval values stop the trigger with an error from node version 1.3; fix the range |
| Cron fires on the wrong day or month | Cron uses standard month and weekday numbers; month 11 is November |
| Wait seems to ignore timezone changes | Wait always uses n8n server time regardless of the timezone setting |
| Webhook resume never arrives | Send `$execution.resumeUrl` to the external service; the URL is unique to each execution |
| Upstream API returns HTTP 429 | Lower Batch Size and/or raise Wait Amount between iterations |
| Loop state mixes old and new data | Turn on Reset to treat incoming data as a new set each loop |
| Only partial results appear | Read the `done` output for the combined result; the `loop` output only carries per-iteration batches |

The HTTP 429 row above is practical application: HTTP 429 is the upstream API's rate-limit signal, and lowering Batch Size / raising Wait Amount is the practical response -- not a verbatim n8n docs quote.

## Sources

- [Schedule Trigger -- n8n docs](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.scheduletrigger) -- accessed 2026-12-17
- [Wait -- n8n docs](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.wait) -- accessed 2026-12-17
- [Split in Batches -- n8n docs](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.splitinbatches) -- accessed 2026-12-17

*Published by AllieCat Productions (online digital publishing & tools).*
