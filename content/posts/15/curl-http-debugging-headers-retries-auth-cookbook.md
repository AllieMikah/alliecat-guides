---
title: "curl HTTP Debugging, Headers, Retries & Timing Cookbook: Production-Safe API Triage"
date: "2026-12-17"
lane: "15"
slug: "curl-http-debugging-headers-retries-auth-cookbook"
author: "AllieCat Productions"
description: "Debug HTTP APIs with curl: response headers, redirects, retries, timeouts, and timing variables, with copy-paste triage blocks and failure tables."
tags: ["curl", "http", "api", "debugging", "cli"]
draft: false
categories: ["Home-Lab Infrastructure"]
review_passes: 3
---

# curl HTTP Debugging, Headers, Retries & Timing Cookbook: Production-Safe API Triage

curl is the fastest way to see exactly what an HTTP API does to you: status codes, headers, redirect chains, transport errors, and a stopwatch split into DNS, connect, and server-thinking time. Everything below is quoted from the official curl man page (curl 8.24.1 documentation) and works against any real endpoint -- just swap in your own URL.

## Quick Copy-Paste Summary / Deliverable

Full triage one-liner -- headers, redirect following, bounded waits, retries, and timing in one shot:

```bash
curl -sS -L -i --connect-timeout 5 --max-time 20 --retry 3 --retry-delay 1 \
  -H "Accept: application/json" \
  -w "\nhttp_code=%{http_code} total=%{time_total}s\n" \
  https://api.example.com/v1/status
```

Timeline breakdown (body discarded, numbers kept):

```bash
curl -sS -o /dev/null -L \
  -w "dns=%{time_namelookup}s connect=%{time_connect}s ttfb=%{time_starttransfer}s total=%{time_total}s code=%{http_code}\n" \
  https://api.example.com/health
```

Headers-only probe (HEAD request):

```bash
curl -sS -I -L https://api.example.com/v1/status
```

JSON POST (--json is a shortcut that sets both Content-Type and Accept JSON headers):

```bash
curl -sS --json '{"name":"widget","qty":2}' https://api.example.com/v1/widgets
```

Form-style post without the @ special case:

```bash
curl -sS --data-raw "name=widget&qty=2" https://api.example.com/v1/widgets
```

## Exact Configuration / Step-by-Step Walkthrough

**Step 1 -- silence the meter, keep the errors.** The man page documents `-s, --silent` as: "Silent or quiet mode. Do not show progress meter, note messages, warning messages or error messages. Makes curl mute." That last part is the trap: silent mode also mutes errors. Pair it with `-S, --show-error`, which the man page describes as being used "in addition to this option to disable progress meter but still show error messages." The idiomatic combo is `-sS`.

**Step 2 -- show what the server said before the body.** `-i` is documented as: "Show response headers in the output. HTTP response headers can include things like server name, cookies, date of the document, HTTP version and more." If you only want the headers, use `-I, --head`: "Fetch the headers only. HTTP-servers feature the command HEAD which this uses to get nothing but the header of a document." (The man page's write-out section also references the `--include` name alongside the size variables; the option entry itself is listed as `-i, --show-headers`.)

**Step 3 -- follow redirects deliberately.** `-L, --location`: "If the server reports that the requested page has moved to a different location (indicated with a Location: header and a 3XX response code), this option makes curl redo the request to the new place." It also notes: "If used together with --show-headers or --head, headers from all requested pages are shown." The man page's own example for combining an explicit method with redirect following is `-X POST --follow https://example.com` (added in 8.16.0). Practical convention: with `-X`, the method string you pass is carried verbatim to every hop, so `-X POST` stays POST across 301/302 even where a browser would switch to GET.

**Step 4 -- fail loudly, but keep the error body.** `-f, --fail`: "Fail with error code 22 and with no response body output at all for HTTP transfers returning HTTP response codes at 400 or greater." The exit-code section confirms: "HTTP error code being 400 or above. This return code only appears if --fail is used." If your API returns a JSON error body you actually want to log, use `--fail-with-body`: "Return an error on server errors where the HTTP response code is 400 or greater" -- and note "This option is mutually exclusive with --fail. Added in 7.76.0."

**Step 5 -- split the timeline.** `-w` / `--write-out` variables, verbatim: `http_code` is "The numerical response code that was found in the last retrieved HTTP(S) or FTP(s) transfer." `time_namelookup` is "The time, in seconds, it took from the start until the name resolving was completed." `time_connect` is "The time, in seconds, it took from the start until the TCP connect to the remote host (or proxy) was completed." `time_appconnect` is "The time, in seconds, it took from the start until the SSL/SSH/etc connect/handshake to the remote host was completed." `time_pretransfer` is "The time, in seconds, it took from the start until immediately before the file transfer was about to begin. This includes all pre-transfer commands and negotiations that are specific to the particular protocol(s) involved." `time_starttransfer` is "The time, in seconds, it took from the start until the first byte was received. This includes time_pretransfer and also the time the server needed to calculate the result." `time_total` is "The total time, in seconds, that the full operation lasted." Derived arithmetic from those documented timestamps (not manpage quotes): true server-think time is `time_starttransfer` minus `time_pretransfer` -- the manpage says `time_starttransfer` 'includes time_pretransfer and also the time the server needed to calculate the result' -- and TCP connect overhead is `time_connect` minus `time_namelookup`. On HTTPS, `time_starttransfer` minus `time_connect` spans the TLS handshake plus pretransfer plus server think, so read it as the whole pre-first-byte span, not server think alone; the handshake itself is `time_appconnect` minus `time_connect`.

**Step 6 -- bound the wait, then retry.** `--connect-timeout <seconds>`: "Maximum time in seconds that you allow curl's connection to take. This only limits the connection phase, so if curl connects within the given period it continues - if not it exits." `-m, --max-time <seconds>`: "Set the maximum time in seconds that you allow each transfer to take. Prevents your batch jobs from hanging for hours due to slow networks or links going down." `--retry`: "If a transient error is returned when curl tries to perform a transfer, it retries this number of times before giving up. Setting the number to 0 makes curl do no retries (which is the default). Transient error means either: a timeout, an FTP 4xx response code or an HTTP 408, 429, 500, 502, 503, 504, 522 or 524 response code." Backoff is documented too: "When curl is about to retry a transfer, it first waits one second and then for all forthcoming retries it doubles the waiting time until it reaches 10 minutes, which then remains the set fixed delay time between the rest of the retries." Pin the spacing with `--retry-delay <seconds>`: "Make curl sleep this amount of time before each retry when a transfer has failed with a transient error (it changes the default backoff time algorithm between retries)." To cap the total retry budget, `--retry-max-time <seconds>`: "The retry timer is reset before the first transfer attempt. Retries are done as usual (see --retry) as long as the timer has not reached this given limit." Notice that if the timer has not reached the limit, the request is made and while performing, it may take longer than this given time period. When even non-standard failures should be retried, `--retry-all-errors` is the manpage's "sledgehammer" of retrying -- "Retry on any error. This option is used together with --retry." Example from the man page: `curl --retry 5 --retry-all-errors https://example.com`.

**Step 7 -- headers and payloads.** `-H, --header <header/@file>`: "Extra header to include in information sent. When used within an HTTP request, it is added to the regular request headers." `--json <data>`: "Send the specified JSON data in a POST request to the HTTP server. --json works as a shortcut for passing on these three options: --data-binary [arg] --header "Content-Type: application/json" --header "Accept: application/json"" It also warns: "There is no verification that the passed in data is actual JSON or that the syntax is correct." `--data-raw <data>`: "Post data similarly to --data but without the special interpretation of the @ character." Plain `--data` is documented as passing data "using the content-type application/x-www-form-urlencoded"; to send arbitrary binary, set the content-type to octet-stream with `-H`.

**Step 8 -- when nothing else explains it, go verbose.** `-v, --verbose`: "Make curl output verbose information during the operation. Useful for debugging and seeing what's going on under the hood." The man page documents the line prefixes: `>` header sent by curl, `<` header received by curl, `}` data sent by curl, `*` additional info provided by curl.

## Core curl Debugging Flag Reference Table

| Flag | Documented behavior (curl man page) | Typical triage use |
| --- | --- | --- |
| `-i` / `--show-headers` | "Show response headers in the output." | See the status line and headers before reading the body |
| `-I` / `--head` | "Fetch the headers only." (uses HTTP HEAD) | Cheap probe for redirects, caching, and server identity |
| `-v` / `--verbose` | "Make curl output verbose information during the operation." | Full wire-level narrative with `>` `<` `}` `*` prefixes |
| `-L` / `--location` | "makes curl redo the request to the new place" on a 3XX + Location | Follow redirect chains to the final payload |
| `-f` / `--fail` | "Fail with error code 22 and with no response body output at all" for 400+ | Exit non-zero on HTTP errors in scripts |
| `--fail-with-body` | "Return an error on server errors where the HTTP response code is 400 or greater"; mutually exclusive with `--fail` | Keep the API's JSON error body while still failing |
| `-s` + `-S` | silent mutes meter and errors; `--show-error` restores error messages | Quiet scripts that still report transport failures |
| `--connect-timeout` | "only limits the connection phase" | Fail fast on dead IPs or blocked ports |
| `-m` / `--max-time` | "maximum time ... that you allow each transfer to take"; with `--retry` the counter resets on each attempt | Cap each transfer attempt; add `--retry-max-time` to limit total retry time |
| `--retry` | retries transient errors (timeout, HTTP 408/429/5xx, FTP 4xx) | Survive brief backend hiccups |
| `--retry-delay` | "sleep this amount of time before each retry" | Predictable spacing instead of doubling backoff |
| `--retry-all-errors` | "Retry on any error"; the manpage's "sledgehammer" of retrying | Retry even non-standard failures |
| `-H` / `--header` | "added to the regular request headers" | Auth, Accept, content-type overrides |
| `--json` | shortcut for `--data-binary` plus Content-Type and Accept JSON headers | POST clean JSON without three separate flags |
| `--data-raw` | "Post data similarly to --data but without the special interpretation of the @ character" | Send payloads that literally start with @ |
| `-w` / `--write-out` | template output incl. `http_code`, `time_namelookup`, `time_connect`, `time_starttransfer`, `time_total` | One-line latency and status reporting |

## Common Failure Modes & Practical Fixes

| Failure mode | What happens | Fix |
| --- | --- | --- |
| Forgetting `-L` on a 301/302 | curl prints the 3xx response and stops; the final payload never arrives | Add `-L`, and `--max-redirs` if you need a cap |
| Using `-s` without `-S` | "Do not show progress meter, note messages, warning messages or error messages" -- transport errors vanish silently | Use `-sS` |
| Using `-f` when you need the error body | "no response body output at all" -- the API's JSON error explanation is thrown away | Use `--fail-with-body` instead |
| `-X POST` combined with `-L` | the verbatim method is carried to every redirect hop; a 301 that browsers turn into GET stays POST | Practical fix: omit `-X POST` when using `--data`/`--data-raw`/`--json` -- they already send POST on hop 1, and redirect hops follow the standard 301/302/303-to-GET rules instead of forcing POST everywhere. Documented example: `-X POST --follow https://example.com` |
| No `--connect-timeout` | a dead or filtered IP stalls the connect phase indefinitely | Set `--connect-timeout 5` (or similar) |
| No `-m` | batch jobs hang "for hours due to slow networks or links going down" | Set `-m 20` to bound each transfer attempt (add `--retry-max-time` when retrying) |
| Default retry spacing | first retry waits 1 second, then doubling "until it reaches 10 minutes" | Add `--retry-delay 1` for predictable spacing |
| `--retry` on permanent errors | only transient errors are retried by default (408, 429, 5xx, timeouts) | A 401/403 will not retry; add `--retry-all-errors` only if you truly mean it |

## Sources

- curl man page (documents curl 8.24.1): https://curl.se/docs/manpage.html (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
