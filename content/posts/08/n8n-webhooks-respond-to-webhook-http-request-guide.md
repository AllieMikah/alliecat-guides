---
title: "n8n Webhook, Respond to Webhook & HTTP Request Guide: Sync API Endpoints, Auth & Timeouts"
date: "2026-12-17"
lane: "08"
slug: "n8n-webhooks-respond-to-webhook-http-request-guide"
author: "AllieCat Productions"
description: "n8n Webhook, Respond to Webhook, and HTTP Request nodes: Test vs Production URLs, respond modes, auth options, timeouts, and fixes with curl."
tags: ["n8n", "webhooks", "http-request", "api-integration", "automation"]
draft: false
categories: ["Workflow Automation"]
review_passes: 3
---

# n8n Webhook, Respond to Webhook & HTTP Request Guide: Sync API Endpoints, Auth & Timeouts

This guide covers the three core n8n building blocks for API work: the Webhook node (entry point), the Respond to Webhook node (custom response), and the HTTP Request node (calling out to other services). All behavior below is quoted from the official docs.n8n.io pages for these nodes, accessed 2026-12-17. Practical conventions are labeled as such.

## Quick Copy-Paste Summary / Deliverable

### curl snippets: Test URL vs Production URL

Test URL (works while you are testing the workflow in the editor):

```bash
curl -X POST "https://hooks.example.com/webhook-test/demo" \
  -H "Content-Type: application/json" \
  -d '{"order_id": 42, "status": "new"}'
```

Production URL (works once you publish the workflow):

```bash
curl -X POST "https://hooks.example.com/webhook/demo" \
  -H "Content-Type: application/json" \
  -d '{"order_id": 42, "status": "new"}'
```

n8n generates both URLs for each Webhook node and displays them at the top of the node panel: as shown in the node panel UI, the Test URL uses the `/webhook-test/` path prefix while the Production URL uses `/webhook/` (always copy the exact URL displayed in your own node panel).

### JSON response pattern

The Webhook node supports standard HTTP methods: DELETE GET HEAD PATCH POST PUT. With respond mode "When Last Node Finishes", the caller receives the response code and the data output from the last node executed in the workflow. Example JSON body:

```json
{"order_id": 42, "received": true, "next_step": "fulfillment"}
```

### Calling an external API with the HTTP Request node

```bash
curl "https://api.example.com/v1/items?page=2" \
  -H "Authorization: Bearer your-token-here"
```

Paste any such curl command into the HTTP Request node: from node version 3, you can import a curl command via the Import cURL option on the Parameters tab. n8n loads the request configuration into the node fields, and this overwrites any existing configuration.

## Webhook node: Test URL vs Production URL

Documented behavior (docs.n8n.io, Webhook node): the node panel lets you select Test URL or Production URL to toggle which URL n8n displays.

- Test: "n8n registers a test webhook when you select Listen for Test Event or Execute workflow, if the workflow isn't active. When you call the webhook URL, n8n displays the data in the workflow."
- Production: "n8n registers a production webhook when you publish the workflow. When using the production URL, n8n doesn't display the data in the workflow. You can still view workflow data for a production execution: select the Executions tab in the workflow, then select the workflow execution you want to view."

Practical n8n convention, not an n8n requirement: keep one stable Production URL in your external systems and treat the Test URL as a scratch endpoint for editor debugging.

## Webhook node: Authentication options

Documented authentication methods on the Webhook node: Basic auth, Header auth, JWT auth, n8n User Auth (OAuth2), and None. The docs point to Webhook credentials for setting up the Basic auth, Header auth, and JWT auth credential types. From node version 2.3, the node output shows the value of the header used for authentication.

Practical n8n convention, not an n8n requirement: use Header Auth for service-to-service calls so each caller gets its own named header, and rotate the secret without changing the workflow.

## Webhook respond modes comparison

| Respond mode | What the caller gets | Use it when |
|---|---|---|
| Respond Immediately | The response code and the message "Workflow got started" | Fire-and-forget ingestion; caller does not need results |
| When Last Node Finishes | The response code and the data output from the last node executed in the workflow | Caller needs the processed result synchronously |
| Using 'Respond to Webhook' Node | Responds exactly as defined in the Respond to Webhook node | Caller needs a custom body, status code, headers, or streaming |

On the Webhook node, streaming responses were added in Webhook node version 2.1 (n8n 1.102.0).

## Respond to Webhook node: custom responses

Documented Respond With choices:

- All Incoming Items: respond with all the JSON items from the input.
- Binary File: respond with a binary file defined in Response Data Source.
- First Incoming Item: respond with the first incoming item's JSON.
- JSON: respond with a JSON object defined in Response Body.
- JWT Token: respond with a JSON Web Token (JWT).
- No Data: no response payload.
- Redirect: redirect to a URL set in Redirect URL.
- Text: respond with text set in Response Body. This sends HTML by default (Content-Type: text/html).

Node options (select Add Option to view and set): Response Code sets the response code to use; Response Headers defines the response headers to send; Put Response in Field sets the field name for the field containing the response data (available when responding with All Incoming Items or First Incoming Item); Enable Streaming (on the Respond to Webhook node, from node version 1.5) sends the data back to the user using streaming, requires a trigger configured with the Response mode Streaming, and is on by default. From node version 1.2, you can't set Respond With with an expression. Version 1.1 (n8n 1.36.0): the node stops with an error if the workflow has no Webhook node before it.

Practical n8n convention, not an n8n requirement: pair the node's Response Code option with explicit 2xx/4xx codes so callers can branch on success without parsing the body.

## HTTP Request node: the options that matter

Documented on the HTTP Request node page:

- Method: DELETE GET HEAD OPTIONS PATCH POST PUT. Enable WebDAV methods via Add Option to add COPY MKCOL MOVE PROPFIND REPORT SEARCH (the SEARCH method is available from n8n 2.50.0 and n8n 3.4.0).
- Timeout: sets how long the node should wait for the server to send response headers; the node aborts requests that exceed this value for the initial response. Enter the timeout in milliseconds.
- Redirects: choose whether to follow redirects or not; if turned on, enter the maximum number of redirects in Max Redirects. From node version 4, the node follows redirects by default.
- Ignore SSL: download the response even if SSL certificate validation fails.
- Lowercase Headers: whether to lowercase header names (turned on by default).
- Pagination: paginate results when query results are too big for the API to return in a single call. Set a Pagination Mode to update a parameter on each request, or to follow the next-page URL in the response, so n8n fetches every page instead of just the first.
- Send Query Parameters: filters on HTTP requests; enter Name / Value pairs using Fields Below or another available option.
- Batching: control how to batch large numbers of input items via Items per Batch and Batch Interval (milliseconds; enter 0 for no batch interval).
- Authentication: n8n recommends the Predefined Credential Type option when it's available. From node version 2, Authentication offers Predefined Credential Type and Generic Credential Type; generic credentials support Basic auth, Header auth, OAuth1, OAuth2, and more.

One honest caveat about retries: the HTTP Request node page does not document a retry-on-fail option. The closest documented controls are Timeout, which sets how long the node waits for the server to send response headers, and Redirects, which controls whether and how many redirects the node follows.

Practical n8n convention, not an n8n requirement: set Timeout explicitly on every synchronous chain so a slow downstream API fails fast instead of hanging the caller.

## Common Failure Modes & Practical Fixes

| Failure mode | Practical fix | Source |
|---|---|---|
| Calling the Test URL after leaving the editor returns nothing | Publish the workflow and call the Production URL; production executions are still viewable in the Executions tab | This guide |
| Respond mode left on Immediately while expecting custom Respond to Webhook JSON | Switch the Webhook node respond mode to Using 'Respond to Webhook' Node, then define Response Body and Response Code | This guide |
| Slow downstream HTTP Request timing out synchronous callers | Set Timeout in milliseconds on the HTTP Request node and keep synchronous chains short; move heavy work to a second workflow | This guide |
| Missing auth header returning 401/403 | Configure Header auth, Basic auth, or JWT auth on the Webhook node and send the matching header from the caller | This guide |
| Pagination returning only the first page | Turn on Pagination and set a Pagination Mode (update a parameter per request, or follow the next-page URL) | This guide |

## Sources

- Webhook node: https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.webhook/ (accessed 2026-12-17)
- Respond to Webhook node: https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.respondtowebhook/ (accessed 2026-12-17)
- HTTP Request node: https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.httprequest/ (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
