---
title: "Nginx Rate Limiting, Connection Limits & Upstream Load Balancing Guide"
date: "2026-12-17"
lane: "15"
slug: "nginx-rate-limiting-connection-limits-upstream-load-balancing-guide"
author: "AllieCat Productions"
description: "Nginx traffic-shaping guide: leaky-bucket request rate zones, per-IP connection caps, HTTP/2 counting, upstream weights, backups, and hashing."
tags: ["nginx", "rate-limiting", "load-balancing", "upstream", "homelab"]
draft: false
categories: ["Home-Lab Infrastructure"]
review_passes: 3
---

# Nginx Rate Limiting, Connection Limits & Upstream Load Balancing Guide

Once your reverse proxy is up, the next job is keeping it healthy under load:
throttling flood clients per IP, capping concurrent connections, and spreading
traffic across a pool of upstream servers. This guide covers the three nginx
building blocks for that job -- the request rate limiting module, the
concurrent connection limiting module, and the upstream server groups -- with
copy-paste configurations and the defaults you need to know.

## Request Rate Limiting: Leaky-Bucket Zones

The `ngx_http_limit_req_module` (available since nginx 0.7.21) limits the
request processing rate for a defined key, most commonly one per client IP.
The limitation is done using the leaky bucket method: you set an average rate,
allow a burst, and excess requests are rejected once the burst is exhausted.

Start by declaring the shared zone, then apply it where you want the limit:

```nginx
http {
    limit_req_zone $binary_remote_addr zone=one:10m rate=1r/s;

    server {
        location /search/ {
            limit_req zone=one burst=5;
        }
    }
}
```

The `limit_req_zone` directive takes a key (text, variables, or a combination),
the zone name and size, and a rate written as `r/s` (requests per second) or
`r/m` (requests per minute). States are kept in shared memory -- in the example
above, in a 10 megabyte zone named `one`. Requests with an empty key value are
not accounted. Prior to nginx 1.7.6 a key could contain exactly one variable;
modern nginx accepts combinations.

The `limit_req` directive syntax is `zone = name [ burst = number ] [ nodelay | delay = number ]`.
By default, the maximum burst size is equal to zero, so without `burst` every
request above the average rate is terminated with an error. Excessive requests
are delayed until their number exceeds the maximum burst size, in which case
the request is terminated with an error. With `burst=5` and `rate=1r/s` you
allow not more than one request per second at an average, with bursts not
exceeding 5 requests. If delaying of excessive requests while requests are
being limited is not desired, add `nodelay`; requests then pass through
immediately instead of being paced. The `delay` parameter (nginx 1.15.7)
specifies a limit at which excessive requests become delayed. Default value
is zero, i.e. all excessive requests are delayed.

The module exposes exactly five directives:

| Directive | Purpose | Default |
|-----------|---------|---------|
| `limit_req_zone` | defines the shared zone, key, and rate | -- |
| `limit_req` | applies a zone, with burst, nodelay or delay | burst size 0 |
| `limit_req_status` | status code returned for rejected requests | 503 |
| `limit_req_dry_run` | logs excess requests without rejecting them | off |
| `limit_req_log_level` | log level used when requests are excess | error |

`limit_req_status` appeared in nginx 1.3.15. Keep 503 as the default for
internal API endpoints where you want clients to back off and retry, or set it
to `429` for public endpoints where 429 is the semantically correct signal
(choosing between them is a practical convention, not a documented rule).
`limit_req_dry_run` (nginx 1.17.1) turns on dry run mode: the processing rate
is not limited, but the states are still kept in the shared memory zone, so
you can watch how many requests would be rejected before enforcing anything.

## Concurrent Connection Limits

The `ngx_http_limit_conn_module` limits the number of connections per defined
key -- useful for capping how many sockets one client may hold open at once.
Declare the zone with `limit_conn_zone`, then count with `limit_conn`:

```nginx
http {
    limit_conn_zone $binary_remote_addr zone=addr:10m;

    server {
        location /downloads/ {
            limit_conn addr 1;
        }
    }
}
```

The example above allows only one connection per an IP address at a time. In
HTTP/2 and HTTP/3, each concurrent request is considered a separate connection.
There could be several `limit_conn` directives; each one is evaluated
independently, so you can cap total connections and per-location connections
at the same time.

`limit_conn_status` appeared in nginx 1.3.15 and defaults to 503: it sets the
status code returned in response to rejected requests. `limit_conn_dry_run`
mirrors the request-limiting dry run (log without rejecting), and
`limit_conn_log_level` sets the log level for rejected connections. The older
`limit_zone` directive was made obsolete in nginx 1.1.8 and removed in 1.7.6;
an equivalent `limit_conn_zone` directive with a changed syntax should be used
instead.

## Upstream Server Groups and Load-Balancing Methods

The `ngx_http_upstream_module` defines groups of servers that can be referenced
by `proxy_pass` and the other pass directives. A basic weighted group looks
like this:

```nginx
upstream backend {
    server backend1.example.com weight=5;
    server backend2.example.com:8080;
    server backend3.example.com:8080;
    server backup1.example.com:8080 backup;
}

server {
    location / {
        proxy_pass http://backend;
    }
}
```

With the weighted round-robin above, each 7 requests are distributed as
follows: 5 requests go to backend1.example.com and one request to each of the
second and third servers. If a server fails, nginx marks it unavailable for
the `fail_timeout` window and retries against the remaining servers according
to `proxy_next_upstream`.

Each `server` line accepts these parameters:

| Parameter | Effect | Default |
|-----------|--------|---------|
| `weight` | weight of the server in weighted balancing | 1 |
| `max_fails` | unsuccessful attempts that mark the server unavailable; zero disables accounting | 1 |
| `fail_timeout` | window for counting failures, and how long the server stays marked unavailable | 10 seconds |
| `backup` | server receives requests only when all primary servers are unavailable | not set |
| `down` | server is manually excluded from the group | not set |
| `max_conns` | maximum simultaneous active connections (nginx 1.11.5) | zero, meaning no limit |

By default, the number of unsuccessful attempts is set to 1. By default, the
parameter is set to 10 seconds. Note that `fail_timeout` does double duty: it
is both the window in which failures are counted and the duration the server
stays considered unavailable. This is passive health checking, and it works in
open-source nginx.

Five load-balancing methods ship with the open-source module:

- Round-robin is the default method, optionally weighted as shown above.
- `least_conn` (nginx 1.3.1 and 1.2.2) passes a request to the server with the
  least number of active connections, which helps when requests vary wildly in
  duration.
- `ip_hash` maps each client IP to a server, giving session persistence without
  application-level cookies.
- `hash` (nginx 1.7.2) hashes a chosen key; the `consistent` option uses a
  consistent hashing ring so adding or removing a server only remaps a small
  fraction of keys.
- `random` (nginx 1.15.1) passes a request to a randomly selected server,
  taking into account weights of servers; the optional `two` parameter
  randomly selects two servers and then chooses between them using the
  specified method, defaulting to `least_conn`.

The upstream page also documents `zone` (nginx 1.9.0), which defines the name
and size of the shared memory zone that keeps the group's configuration and
run-time state shared between worker processes, and `sticky`, which the docs
note is available as part of the commercial subscription -- the NGINX Plus
area, alongside active health checks. For open-source deployments, the
`max_fails`/`fail_timeout` passive machinery plus `backup` servers is the
standard resilience pattern.

## Timeouts and Persistent Connections to Upstreams

Three proxy timeouts control how long nginx waits on each stage of an upstream
exchange. All three default to 60 seconds:

```nginx
upstream backend {
    server backend1.example.com;
    server backend2.example.com;
    keepalive 32;
}

server {
    location / {
        proxy_pass http://backend;
        proxy_connect_timeout 60s;
        proxy_read_timeout 60s;
        proxy_send_timeout 60s;

        proxy_http_version 1.1;
        proxy_set_header Connection "";
    }
}
```

For HTTP, the `proxy_http_version` directive should be "1.1" (by default since
nginx 1.29.7) or set to "2", and the "Connection" header field should be
cleared. Clearing the `Connection` header is what enables upstream keepalive
pools: without it, every proxied request opens a fresh connection. The
`keepalive` directive inside the `upstream` block then caches idle connections
to each server, with `keepalive_requests` and `keepalive_timeout` tuning how
long a cached connection survives. Since 1.29.7, keepalive connections are
enabled by default, with a default limit of 32 connections per each worker
process; note that `keepalive` does not limit the total number of connections
to upstream servers that an nginx worker process can open. One ordering note
from the docs: before 1.29.7, when using load balancing methods other than the
default round-robin method, it was necessary to activate them before the
`keepalive` directive.

## Common Failure Modes and Practical Fixes

- **Everything gets 503 under a small burst.** Your `burst` is too small or
  missing. With `rate=1r/s` and no `burst`, a client that legitimately fires
  two requests in the same second gets an error. Raise `burst`, or add
  `nodelay` if pacing is the problem rather than volume.
- **Rate limiting works but you cannot see the impact.** Turn on
  `limit_req_dry_run on;` first, watch the log level output, then flip to
  enforcement once the numbers look right.
- **A slow backend hogs connections.** Set `max_conns` on the `server` lines
  so one slow server cannot absorb all traffic, and use `least_conn` so new
  requests avoid servers that already have deep queues.
- **Clients lose sessions behind a pool.** Use `ip_hash` or `hash ...
  consistent` for stickiness, or move sessions to a shared store and stay on
  weighted round-robin.
- **Upstream connections churn.** Add `proxy_http_version 1.1;` with a cleared
  `Connection` header and the `keepalive` directive in the upstream block.

## Sources

- [ngx_http_limit_req_module](https://nginx.org/en/docs/http/ngx_http_limit_req_module.html) (accessed 2026-12-17)
- [ngx_http_limit_conn_module](https://nginx.org/en/docs/http/ngx_http_limit_conn_module.html) (accessed 2026-12-17)
- [ngx_http_upstream_module](https://nginx.org/en/docs/http/ngx_http_upstream_module.html) (accessed 2026-12-17)
- [ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html) (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
