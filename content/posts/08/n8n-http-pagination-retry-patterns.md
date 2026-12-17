---
title: "n8n HTTP Request Pagination, Rate-Limit Retries & Error Handling: Copy-Paste Settings & Patterns"
date: "2026-12-16"
lane: "08"
slug: "n8n-http-pagination-retry-patterns"
author: "AllieCat Productions"
description: "Copy-paste n8n HTTP Request settings for pagination, rate-limit retries, and error handling: tables, Error Trigger wiring, and practical fixes."
tags: ["n8n", "HTTP Request node", "pagination", "rate limits", "error handling", "workflow automation"]
draft: false
categories: ["Workflow Automation"]
review_passes: 3
---

# n8n HTTP Request Pagination, Rate-Limit Retries & Error Handling: Copy-Paste Settings & Patterns

Every setting below comes from the official n8n documentation, live-checked with HTTP 200 on 2026-12-16 (access date). Canonical URLs used:

- HTTP Request node reference: `https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.httprequest` (the trailing-slash form 308-redirects to this canonical no-slash URL; the `#pagination` anchor points to the same page)
- Common issues page: `https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.httprequest/common-issues`
- Pagination cookbook: `https://docs.n8n.io/build/code-in-n8n/cookbook/http-request-node/pagination`
- Handle errors gracefully: `https://docs.n8n.io/build/flow-logic/handle-errors-gracefully`
- Node source (raw files pinned to commit `5169fc5901abb699c03070cafcd2b480bf922811`, live-checked HTTP 200 on 2026-12-16): `https://raw.githubusercontent.com/n8n-io/n8n/5169fc5901abb699c03070cafcd2b480bf922811/packages/nodes-base/nodes/HttpRequest/V3/Description.ts` (pagination + batching field definitions), `https://raw.githubusercontent.com/n8n-io/n8n/5169fc5901abb699c03070cafcd2b480bf922811/packages/nodes-base/nodes/HttpRequest/V3/HttpRequestV3.node.ts` (batching execution + pagination wiring), and `https://raw.githubusercontent.com/n8n-io/n8n/5169fc5901abb699c03070cafcd2b480bf922811/packages/core/src/execution-engine/node-execution-context/utils/request-helpers/pagination.ts` (`$pageCount` initialization/increment + max-requests stop)

The node parameters on these pages apply to node version 4.5. The running example API throughout is the generic RFC 2606 endpoint `https://api.example.com/v1/orders`, authenticated with the placeholder header `Authorization: Bearer <API_TOKEN>`.

## Quick Copy-Paste Summary / Deliverable

### Pagination settings (copy-paste table)

| Setting | Pattern A: cursor / next-URL | Pattern B: offset / page-number |
|---|---|---|
| Where to find it | HTTP Request node, Add Option, Pagination | HTTP Request node, Add Option, Pagination |
| Pagination Mode | `Response Contains Next URL` | `Update a Parameter in Each Request` |
| Key field | `Next URL`: expression, e.g. `{{ $response.body["next-page"] }}` | `Type`: `Query`; `Name`: your API's page parameter (e.g. `page`); `Value`: `{{ $pageCount + 1 }}` for a 1-indexed API (the cookbook's example), `{{ $pageCount }}` for a 0-indexed one |
| Page tracking variable | `$pageCount` tracks how many pages the node has fetched; it starts at `0`, so the first request runs with `$pageCount = 0` | same |
| Page size | set via a query parameter if the API supports it (practical convention, not an n8n requirement) | set via a query parameter if the API supports it (practical convention, not an n8n requirement) |

### Rate-limit and retry settings (copy-paste table)

| Setting | What it does (documented) | Example copy-paste value | Source |
|---|---|---|---|
| Retry on Fail | retries the node after a failed attempt; enabled in the node's Settings | on | n8n common-issues page (docs.n8n.io) |
| Max Tries | maximum number of times n8n should retry the node | `5` | n8n common-issues page (docs.n8n.io) |
| Wait Between Tries (ms) | delay in milliseconds between retries | `1000` | n8n common-issues page (docs.n8n.io) |
| Batching, Items per Batch | number of input items to include in each batch; each input item generates a separate HTTP request (node source default `50`; `Description.ts` states `-1` disables and `0` is treated as `1`, while `HttpRequestV3.node.ts` maps `batchSize <= 0` to `1` - test in your n8n version before relying on `-1`) | `1` | n8n HTTP Request node reference page + `HttpRequestV3.node.ts` source |
| Batching, Batch Interval (ms) | delay between batches in milliseconds; enter `0` for no batch interval (node source default `1000`) | `1000` (one request per second) | n8n HTTP Request node reference page + `HttpRequestV3.node.ts` source |
| Timeout | how long the node waits for the server to send response headers, in milliseconds | `30000` | n8n HTTP Request node reference page + `Description.ts` source |

The 1 req/s pairing is `Items per Batch = 1` + `Batch Interval (ms) = 1000`: the node sleeps `1000 ms` at every batch boundary, so exactly one request goes out each second. With `Items per Batch = 10` + `Batch Interval (ms) = 1000` you instead get a burst of `10` requests followed by a `1000 ms` pause - roughly `10` requests per second in bursts, not `1`. (Batching execution, `HttpRequestV3.node.ts`: the node awaits `sleepUnlessExecutionCancelled(this, batchInterval)` whenever `itemIndex % batchSize === 0`.)

### Error Trigger wiring (documented)

1. Create a new workflow with the Error Trigger as the first node.
2. In each workflow you want to protect, open workflow settings and set the Error workflow to this error workflow (for example, if you named it `Error Handler`, select `Error Handler`).
3. The error workflow runs if an execution fails, so you can send email or Slack alerts, log to a sheet, or page yourself.
4. The Error Trigger receives default error data, including `execution.retryOf`, which is only present when the execution is a retry of a failed execution.

The same error workflow can be used for multiple workflows.

## Exact Configuration / Step-by-Step Walkthrough

### 1. Documented n8n HTTP Request node options

These are the options the node actually ships with, as documented on the node reference page:

- Pagination Mode has three documented values: `Off` (turn off pagination), `Update a Parameter in Each Request` (use when you need to dynamically set parameters for each request), and `Response Contains Next URL` (use when the API response includes the URL of the next page; you use an expression to set `Next URL`).
- Built-in variables: `$pageCount` (the pagination count; tracks how many pages the node has fetched; it starts at `0`, so the first request runs with `$pageCount = 0` - the pagination helper source initializes `$pageCount: 0` and increments it after each response), `$request` (the request object sent by the HTTP node), and `$response` (the response object from the HTTP call; includes `$response.body`, `$response.headers`, and `$response.statusCode`).
- Pagination controls in the node source (present in `Description.ts`, omitted from the docs page HTML - a docs omission, not missing fields): `Pagination Complete When` (options: `Response Is Empty` [default], `Receive Specific Status Code(s)` with `Status Code(s) when Complete`, and `Other` with `Complete Expression`), `Limit Pages Fetched` (boolean, off by default; turning it on reveals `Max Pages`, default `100`), and `Interval Between Requests (ms)` (default `0`; "Time in milliseconds to wait between requests"; at `0` no delay is added). Source: `https://raw.githubusercontent.com/n8n-io/n8n/5169fc5901abb699c03070cafcd2b480bf922811/packages/nodes-base/nodes/HttpRequest/V3/Description.ts`. Practical note from the source's own builder hint: the default `Response Is Empty` only stops pagination on a bare JSON array or an empty body - a last page like `{ "items": [] }` never stops it, and the node then halts with "The returned response was identical 5x"; for any other response shape use `Other` with a `Complete Expression` such as `{{ $response.body.items.length === 0 }}`.
- Batching: `Items per Batch` (number of input items to include in each batch) and `Batch Interval` (time to wait between each batch of requests in milliseconds; enter `0` for no batch interval).
- Redirects: choose whether to follow redirects; if on, `Max Redirects` sets the maximum number. From node version 4, the node follows redirects by default.
- Response options: `Include Response Headers and Status` (by default the node returns only the body; turn this on to return the full response with headers and status code), `Never Error` (by default only a 2xx code counts as success; turn this on to return success regardless of the code), and `Response Format` (Autodetect is the default; File and JSON also available).
- Timeout: milliseconds the node waits for the server to send response headers; the node aborts requests that exceed this value for the initial response.
- Error output: when `On Error` in the node Settings is set to `Continue` or `Continue (using error output)`, the node returns an item for each failed request instead of stopping the workflow. The item has an `error` field. From node version 4.5, the item also has a `details` object with the error message, the `httpCode`, and the response body; if the response body is JSON, `body` is an object, so you can read its fields in later nodes. The documented `On Error` values are Stop Workflow (the default behavior the docs contrast against), `Continue`, and `Continue (using error output)`.
- Also available: Ignore SSL Issues, Lowercase Headers, and Send Credentials on Cross-Origin Redirect (from node version 4.4, credentials are not sent to another domain unless this option is on).

### 2. Pattern A: cursor / next-URL (`Response Contains Next URL`)

Use this when the API returns the URL (or cursor) of the next page in the response body.

Example: `GET https://api.example.com/v1/orders` with `Authorization: Bearer <API_TOKEN>`.

1. In the HTTP Request node, select Add Option, Pagination.
2. Set Pagination Mode to `Response Contains Next URL`. n8n displays the parameters for this option.
3. In `Next URL`, use an expression. The exact expression depends on the data returned by your API. For example, if the API includes a parameter `next-page` in the response body, use `{{ $response.body["next-page"] }}`.
4. Practical API integration convention, not an n8n requirement: add a query parameter for page size (for example `limit=20`) if your API supports it.

### 3. Pattern B: offset / page-number (`Update a Parameter in Each Request`)

Use this when the API supports targeting a specific page by number.

1. In the HTTP Request node, select Add Option, Pagination.
2. Set Pagination Mode to `Update a Parameter in Each Request`.
3. Set `Type` to `Query`.
4. Enter the `Name` of the query parameter. This depends on your API and is usually described in its documentation. For example, some APIs use `page` to set the page, so `Name` would be `page`.
5. Hover over `Value` and toggle Expression on, then enter `{{ $pageCount + 1 }}`. `$pageCount` starts at `0` and counts the pages the node has fetched, so adding `+1` makes the first request target page one, the second request page two, and so on - this is the pagination cookbook's own example expression, and it fits the 1-indexed `page` parameter most APIs use. For an API whose first page is `0`, use `{{ $pageCount }}` instead.
6. Practical API integration convention, not an n8n requirement: set the initial page value and page size through query parameters as your API's docs describe.

### 4. Rate-limit handling for 429 errors

Documented on the common issues page: a `429` error means "the service is receiving too many requests from you", which often means you have hit the rate limits of that service.

Documented fixes, using built-in node options:

- Batching: select Add Option, Batching. Set `Items per Batch` to the number of input items to process in each batch (each input item generates a separate HTTP request). Set `Batch Interval (ms)` to introduce a delay between requests in milliseconds; for example, to send one request to an API per second, set `Items per Batch` to `1` and `Batch Interval (ms)` to `1000` - the node sleeps `1000 ms` at every batch boundary, so one request goes out each second. With `Items per Batch` set to `10`, the same `1000 ms` interval instead sends a burst of `10` requests per batch cycle (roughly `10` requests per second in bursts).
- Retry on Fail: use this option to retry the node after a failed attempt. Set `Max Tries` to the maximum number of times n8n should retry the node, and `Wait Between Tries (ms)` to the desired delay in milliseconds between retries; for example, wait one second before retrying by setting it to `1000`.

Practical API integration conventions, not n8n requirements: honor a `Retry-After` response header when your API sends one, and treat exponential backoff as a general strategy for stubborn endpoints.

### 5. Error Trigger wiring, step by step

1. Create a new workflow and add the Error Trigger as its first node.
2. In the workflow that can fail, open workflow settings and select the Error workflow (the one you just created, for example `Error Handler`).
3. Now, when this workflow errors, the related error workflow runs. Add alerting nodes (email, Slack, a logging sheet) after the Error Trigger.
4. Inspect the default error data the Error Trigger receives; note that `execution.retryOf` is only present when the execution is a retry of a failed execution.

## Common Failure Modes & Practical Fixes

| Failure mode | Practical fix | Source |
|---|---|---|
| `429` Too Many Requests | Enable Batching: `Items per Batch = 1` with `Batch Interval (ms) = 1000` for a steady 1 request per second (or any batch size with a matching interval for faster rates); enable Retry on Fail with `Max Tries` and `Wait Between Tries (ms)` | n8n common issues page on docs.n8n.io |
| Pagination stops after the first page | Check the `Next URL` expression against the actual response field; confirm the mode you chose matches how your API paginates | This guide, plus the n8n pagination cookbook on docs.n8n.io |
| Wrong page parameter name sent to the API | Set `Type` to `Query` and `Name` to the exact parameter your API documents (for example `page`) | n8n pagination cookbook on docs.n8n.io |
| A failed request kills the whole workflow | Set `On Error` to `Continue` or `Continue (using error output)` so each failed request returns an item with an `error` field instead of stopping the workflow | n8n HTTP Request node page on docs.n8n.io (Error output) |
| No alert when a workflow fails | Wire an Error Trigger workflow and set it as the Error workflow in workflow settings | n8n handle-errors-gracefully page on docs.n8n.io |
| Credentials sent to a different domain on redirect | Turn on Send Credentials on Cross-Origin Redirect deliberately; since node version 4.4 they are not sent unless you turn it on | n8n HTTP Request node page on docs.n8n.io |
| Response fields not readable in later nodes | Turn on `Include Response Headers and Status` or set Response Format to JSON so the body is an object you can read downstream | n8n HTTP Request node page on docs.n8n.io |

*Published by AllieCat Productions (online digital publishing & tools).*
