---
title: "n8n Error Workflows, Execution Data Pruning & Alert Routing Guide: Stop Silent Failures & DB Bloat"
date: "2026-12-17"
lane: "08"
slug: "n8n-error-workflows-execution-pruning-reliability-guide"
author: "AllieCat Productions"
description: "Stop silent n8n failures and database bloat: wire error workflows, route alerts, prune execution data with env vars, and fix common failures."
tags: ["n8n", "error-handling", "workflow-automation", "execution-data", "pruning", "alerts", "devops"]
draft: false
categories: ["Workflow Automation"]
review_passes: 3
---

# n8n Error Workflows, Execution Data Pruning & Alert Routing Guide: Stop Silent Failures & DB Bloat

n8n ships with a complete failure-routing system: an Error Trigger node, a per-workflow Error Workflow setting, a Stop And Error node, and a family of pruning environment variables that keep your execution database from swallowing the disk. This guide wires all of it together, based only on the official docs.n8n.io pages cited at the end (accessed 2026-12-17), with practical ops conventions clearly labeled where they are conventions rather than documented n8n behavior.

## Quick Copy-Paste Summary / Deliverable

### Execution-pruning block (.env)

Drop this into your n8n `.env` file (bare `KEY=value` lines -- Docker Compose `.env` syntax, no `export`). These are the documented variables from the "Manage execution data" page; defaults are called out in the reference table below.

```bash
# Enable execution pruning (n8n enables pruning by default)
EXECUTIONS_DATA_PRUNE=true
# A finished execution must be at least this many hours old to qualify for soft-deletion
EXECUTIONS_DATA_MAX_AGE=336
# Prune once the total number of executions exceeds this count (oldest deleted first)
EXECUTIONS_DATA_PRUNE_MAX_COUNT=10000
# Save options for execution data
EXECUTIONS_DATA_SAVE_ON_ERROR=all
EXECUTIONS_DATA_SAVE_ON_SUCCESS=none
EXECUTIONS_DATA_SAVE_MANUAL_EXECUTIONS=false
```

### Execution-pruning block (Docker Compose)

The documented Docker Compose pattern, trimmed to the pruning-relevant variables:

```yaml
services:
  n8n:
    image: n8nio/n8n
    environment:
      - EXECUTIONS_DATA_PRUNE=true
      - EXECUTIONS_DATA_MAX_AGE=168
      - EXECUTIONS_DATA_PRUNE_MAX_COUNT=50000
```

### Error Trigger alert expression template

Create a dedicated error workflow. Per the docs, the error workflow must start with the Error Trigger as its first node; you can reuse the same error workflow for multiple workflows. A minimal alert path: Error Trigger -> HTTP Request (or your email/Slack node) pointing at your own endpoint, for example `https://hooks.example.com/n8n-alerts`.

```json
{
  "workflow_execution_id": "={{ $json.execution.id }}",
  "execution_url": "={{ $json.execution.url }}",
  "is_retry": "={{ $json.execution.retryOf }}",
  "workflow_name": "={{ $json.workflow.name }}",
  "error_message": "={{ $json.execution.error.message }}",
  "message": "n8n execution failed. Open the execution URL to inspect the node-level error."
}
```

Documented payload caveats for the Error Trigger's default error data:

- `execution.id` -- requires the execution to be saved in the database. Not present if the error is in the trigger node of the main workflow, because the workflow doesn't execute.
- `execution.url` -- requires the execution to be saved in the database. Same caveat as `execution.id`.
- `execution.retryOf` -- only present when the execution is a retry of a failed execution.
- If the error is caused by the trigger node of the main workflow rather than a later stage, the data sent to the error workflow is different: there is less information in `execution{}` and more in `trigger{}`. Because of that trigger-node path, `error_message` (`$json.execution.error.message`) and `workflow_name` (`$json.workflow.name`) in the alert template above may arrive empty or undefined alongside `execution.id` / `execution.url` -- guard or fall back cleanly in your alert node.

The docs' example payload also shows these fields (live-checked on the Error Trigger node page, 2026-12-17): `execution.error.message` and `execution.error.stack` (the node-level error detail), `execution.lastNodeExecuted` (the node that errored), `execution.mode` (e.g. `manual`), and `workflow.id` / `workflow.name` for the failed workflow (remember the trigger-node caveat above when errors occur before normal execution starts). One documented testing caveat: you can't test error workflows when running workflows manually -- the Error Trigger only runs when an automatic workflow errors.

The Stop And Error node forces an execution to fail under your chosen circumstances and triggers the error workflow -- useful for failing fast on your own validation rules, and for sending custom messages into the error trigger.

## Exact Configuration / Step-by-Step Walkthrough

1. Create your error workflow. Create a new workflow with the Error Trigger as the first node. Give the workflow a name, for example `Error Handler`. Select Save. (Documented setup path from the "Handle errors gracefully" page.)
2. Link the error workflow. In each workflow where you want failure routing, open Workflow Settings and set the Error Workflow. It runs if an execution fails -- this is how you send email or Slack alerts when a workflow execution errors. (Documented.)
3. Tune pruning. Set the `EXECUTIONS_DATA_*` variables from the block above. Documented defaults: `EXECUTIONS_DATA_MAX_AGE` defaults to 336 hours (14 days); `EXECUTIONS_DATA_PRUNE_MAX_COUNT` defaults to 10,000; pruning is enabled by default. When the total number of executions exceeds `EXECUTIONS_DATA_PRUNE_MAX_COUNT`, n8n deletes executions from oldest to newest.
4. Note the pruning eligibility rules. Executions with the `new`, `running`, or `waiting` status aren't eligible for pruning. Annotated executions are protected: per the "Manage execution data" page (live-checked 2026-12-17), "Annotated executions (for example, executions with tags or ratings) are never pruned." Pruning also honors a safety buffer of `EXECUTIONS_DATA_HARD_DELETE_BUFFER` hours (default: 1h), so recent data stays available while you build or debug a workflow.
5. Use Stop And Error where you control the failure. Add the Stop And Error node to a workflow to force executions to fail under your chosen circumstances (for example, node settings errors or memory limits), which triggers the error workflow.
6. Point alerts at your own endpoint. Wire the Error Trigger output into an HTTP Request node targeting a generic endpoint such as `https://hooks.example.com/n8n-alerts`, or into your email/Slack node. Practical n8n ops convention, not an n8n requirement: keep the alert payload small (execution id + execution URL) and let the operator open the execution URL for the full node-level detail.

## Env-Var Reference Table

| Variable | Documented behavior / default | Notes |
|---|---|---|
| `EXECUTIONS_DATA_PRUNE` | Enables execution pruning; n8n enables pruning by default | Pruning deletes finished executions along with their execution data and binary data on a regular schedule |
| `EXECUTIONS_DATA_MAX_AGE` | Default: 336 hours (14 days) | How old (hours) a finished execution must be to qualify for soft-deletion |
| `EXECUTIONS_DATA_PRUNE_MAX_COUNT` | Default: 10,000 | When total executions exceed this count, n8n deletes from oldest to newest |
| `EXECUTIONS_DATA_SAVE_ON_ERROR` | Controls execution data saved for failed executions; documented example sets `all` | Keeps error detail available for the error workflow to inspect |
| `EXECUTIONS_DATA_SAVE_ON_SUCCESS` | Controls execution data saved for successful executions; documented example sets `none` | `none` skips saving node progress for each execution -- the main lever against database bloat |
| `EXECUTIONS_DATA_SAVE_MANUAL_EXECUTIONS` | Controls whether manual executions are saved; documented example sets `false` | Reduces stored data from test runs |
| `EXECUTIONS_DATA_HARD_DELETE_BUFFER` | Safety buffer period in hours; default: 1h | Recent data remains available while you build or debug a workflow; pruning honors this buffer |

Documented eligibility detail: executions with the `new`, `running`, or `waiting` status aren't eligible for pruning. Annotated executions (for example, executions with tags or ratings) are never pruned.

### SQLite Disk Reclamation (Separate Database Subsystem -- Not an `EXECUTIONS_DATA_*` Variable)

The `EXECUTIONS_DATA_*` variables above control execution pruning. Reclaiming disk space from the default SQLite file is a separate database-subsystem setting:

| Database Variable | Documented behavior | Notes |
|---|---|---|
| `DB_SQLITE_VACUUM_ON_STARTUP` | SQLite-only: frees disk space reclaimed by pruning on startup | On the default SQLite database, pruned data's disk space isn't automatically freed -- it is reused for future execution data. Configure this database variable or run `VACUUM` manually to return space to the OS |

## Common Failure Modes & Practical Fixes

| Failure mode | Fix | Source |
|---|---|---|
| Error Trigger not firing on manual test runs | Documented behavior: you can't test error workflows when running workflows manually -- the Error Trigger only runs when an automatic workflow errors. Set `EXECUTIONS_DATA_SAVE_MANUAL_EXECUTIONS=false` deliberately, then trigger a real scheduled failure once to confirm the Error Workflow link is wired. If nothing fires, re-check Workflow Settings -> Error Workflow on that specific workflow -- each workflow carries its own link. | This guide |
| SQLite/Postgres disk fills from saving every successful execution payload | Set `EXECUTIONS_DATA_SAVE_ON_SUCCESS=none`, keep `EXECUTIONS_DATA_SAVE_ON_ERROR=all`, and enable pruning with sensible `EXECUTIONS_DATA_MAX_AGE` and `EXECUTIONS_DATA_PRUNE_MAX_COUNT` values. On the default SQLite database, pruning reuses freed disk space but doesn't automatically return it to the OS -- set `DB_SQLITE_VACUUM_ON_STARTUP` or run `VACUUM` manually to actually free the space. | This guide |
| Infinite alert loop when the error workflow itself fails | Practical n8n ops convention, not an n8n requirement: keep the error workflow minimal (Error Trigger -> one alert node), give the alert node its own error handling or a dead-simple target, and never chain the error workflow into another workflow's Error Workflow setting. Test the alert path once with Stop And Error so the loop risk shows up during setup, not at 3am. | This guide |
| Missing error-workflow link on new workflows | Workflow Settings -> Error Workflow is per-workflow. A brand-new workflow inherits nothing. Practical convention: clone a known-good workflow that already has the Error Workflow set, or add the link as part of your workflow template checklist. | This guide |

## Sources

All URLs live-checked HTTP 200 on 2026-12-17:

- Handle errors gracefully -- https://docs.n8n.io/flow-logic/error-handling/
- Manage execution data -- https://docs.n8n.io/hosting/scaling/execution-data/
- Error Trigger node -- https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.errortrigger/

*Published by AllieCat Productions (online digital publishing & tools).*
