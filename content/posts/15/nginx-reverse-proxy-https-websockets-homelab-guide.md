---
title: "Nginx Reverse Proxy, HTTPS & WebSocket Setup Guide: Clean Homelab Routing Without 502 Errors"
date: "2026-12-17"
lane: "15"
slug: "nginx-reverse-proxy-https-websockets-homelab-guide"
author: "AllieCat Productions"
description: "Nginx reverse proxy guide: copy-paste proxy_pass rules, header forwarding, the WebSocket map pattern, HTTPS server blocks, and 502/504 fixes."
tags: ["nginx", "reverse-proxy", "https", "websocket", "homelab"]
draft: false
categories: ["Home-Lab Infrastructure"]
review_passes: 3
---

# Nginx Reverse Proxy, HTTPS & WebSocket Setup Guide: Clean Homelab Routing Without 502 Errors

One nginx box in front of your homelab apps solves three problems at once: clean
per-app hostnames, valid HTTPS, and WebSockets that survive the proxy. This guide
quotes the official nginx.org directive docs directly, marks every practical
convention as a convention, and ends with copy-paste server blocks plus the
502/504/WebSocket failure table that covers the mistakes people actually hit.

## Quick Copy-Paste Summary / Deliverables

You end up with one server block that terminates HTTPS, forwards the real client
identity, and tunnels WebSockets. Paste it, replace the certificate paths and
`app.example.com`, and reload:

```nginx
# /etc/nginx/conf.d/app.conf  (practical convention: one file per app)
# `map` lives in the http context; this works in conf.d/*.conf because the default
# nginx.conf includes conf.d inside http {}
map $http_upgrade $connection_upgrade {
    default upgrade;
    ''      close;
}

server {
    listen 80;
    listen 443 ssl;
    server_name app.example.com;

    ssl_certificate     /etc/ssl/certs/example.crt;
    ssl_certificate_key /etc/ssl/private/example.key;
    ssl_protocols       TLSv1.2 TLSv1.3;
    ssl_session_cache   shared:SSL:10m;
    ssl_session_timeout 10m;

    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_http_version 1.1;  # required before nginx 1.29.7; default from 1.29.7 onward
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection $connection_upgrade;
        # practical choice for long-lived WebSocket connections (not a documented
        # recommendation); documented default is 60s; a 24h read timeout can delay
        # detecting a dead upstream
        proxy_read_timeout 86400;
    }
}
```

The `map` block is the official WebSocket pattern from the nginx.org websocket
doc; everything inside `location /` is quoted or labeled below.

## Exact Configuration / Step-by-Step Walkthrough

### Step 1: point a location at your app with proxy_pass

From the proxy module doc: `proxy_pass` "Sets the protocol and address of a
proxied server and an optional URI to which a location should be mapped." The
address can be a domain name or IP with an optional port (`proxy_pass
http://127.0.0.1:8080/uri/;`), or a UNIX-domain socket path.

The URI argument decides how the request path is rewritten. Documented
behavior, verbatim:

> If the proxy_pass directive is specified with a URI, then when a request is
> passed to the server, the part of a normalized request URI matching the
> location is replaced by a URI specified in the directive: `location /name/ {
> proxy_pass http://127.0.0.1/remote/; }`
>
> If proxy_pass is specified without a URI, the request URI is passed to the
> server in the same form as sent by a client when the original request is
> processed, or the full normalized request URI is passed when processing the
> changed URI: `location /some/path/ { proxy_pass http://127.0.0.1; }`

Practical convention (not a requirement): treat the trailing slash as the knob
for prefix stripping. With a URI, the location prefix is replaced; without one,
the client's path rides through unchanged.

```nginx
# /name/foo arrives upstream as /remote/foo  (URI given -> prefix replaced)
location /name/ {
    proxy_pass http://127.0.0.1/remote/;
}

# /some/path/foo arrives upstream exactly as the client sent it
location /some/path/ {
    proxy_pass http://127.0.0.1;
}
```

### Step 2: forward the real client identity with proxy_set_header

Documented: `proxy_set_header` "Allows redefining or appending fields to the
request header passed to the proxied server." Defaults, verbatim:

> Default: `proxy_set_header Host $proxy_host; proxy_set_header Connection
> close;` ... By default, the header fields "Host" and "Connection" from the
> original request are not passed to the proxied server.

So the four lines below are practical convention -- standard forwarding lines,
not something nginx adds by itself:

```nginx
proxy_set_header Host $host;                  # keep the hostname the client asked for
proxy_set_header X-Real-IP $remote_addr;      # real client IP (convention)
proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;  # chain (convention)
proxy_set_header X-Forwarded-Proto $scheme;   # http vs https at the edge (convention)
```

### Step 3: make WebSockets survive the proxy

From the websocket doc: "To turn a connection between a client and server from
HTTP/1.1 into WebSocket, the protocol switch mechanism available in HTTP/1.1 is
used." The subtlety, verbatim: "since the 'Upgrade' is a hop-by-hop header, it
is not passed from a client to proxied server." And: "Since version 1.3.13,
nginx implements special mode of operation that allows setting up a tunnel
between a client and proxied server if the proxied server returned a response
with the code 101 (Switching Protocols), and the client asked for a protocol
switch via the 'Upgrade' header in a request."

The doc's sophisticated example, verbatim -- this is the official pattern:

```nginx
http {
    map $http_upgrade $connection_upgrade {
        default upgrade;
        ''      close;
    }
    server {
        ...
        location /chat/ {
            proxy_pass http://backend;
            # proxy_http_version 1.1; # before version 1.29.7
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection $connection_upgrade;
        }
    }
}
```

`proxy_http_version` documented behavior: "Sets the HTTP protocol version for
proxying. Since 1.29.7, version 1.1 is used by default. Before 1.29.7, version
1.0 was used by default. Version 1.1 or 2 (1.29.4) is recommended for use with
keepalive connections and NTLM authentication." On older nginx, keep the
explicit `proxy_http_version 1.1;` line from the example -- required before version 1.29.7, and the default from 1.29.7 onward, matching the doc's own comment.

Idle timeout, verbatim: "By default, the connection will be closed if the
proxied server does not transmit any data within 60 seconds. This timeout can be
increased with the proxy_read_timeout directive."

### Step 4: set timeouts and buffering deliberately

Documented defaults and behavior:

- `proxy_read_timeout` -- "Default: proxy_read_timeout 60s". It "Defines a
  timeout for reading a response from the proxied server. The timeout is set
  only between two successive read operations, not for the transmission of the
  whole response. If the proxied server does not transmit anything within this
  time, the connection is closed."
- `proxy_connect_timeout` -- "Default: proxy_connect_timeout 60s". It "Defines
  a timeout for establishing a connection with a proxied server. It should be
  noted that this timeout cannot usually exceed 75 seconds."
- `proxy_buffering` -- "Default: proxy_buffering on". It "Enables or disables
  buffering of responses from the proxied server."

Practical convention (not a documented recommendation): raise
`proxy_read_timeout` for long-lived WebSocket connections -- the documented
default is 60s, and the Quick Copy-Paste block uses 86400 (24h) because
WebSocket connections idle between messages. The tradeoff: a 24h read timeout
can delay detecting a dead upstream, because nginx only closes the connection
after that window passes with no data. Turn buffering off only for streaming
endpoints.

### Step 5: terminate HTTPS in the server block

Documented example shape, verbatim:

```nginx
server {
    listen 443 ssl;
    server_name www.example.com;
    ssl_certificate www.example.com.crt;
    ssl_certificate_key www.example.com.key;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ...
}
```

Documented notes: "The server certificate is a public entity. It is sent to
every client that connects to the server. The private key is a secure entity and
should be stored in a file with restricted access, however, it must be readable
by nginx's master process."

Session resumption, verbatim: "The sessions are stored in an SSL session cache
shared between workers and configured by the ssl_session_cache directive. One
megabyte of the cache contains about 4000 sessions. The default cache timeout is
5 minutes. It can be increased by using the ssl_session_timeout directive." The
doc's multi-core sample uses `ssl_session_cache shared:SSL:10m;` with
`ssl_session_timeout 10m;` -- the values in the Quick Copy-Paste block.

### Step 6: serve HTTP and HTTPS from one server

Documented: "It is possible to configure a single server that handles both HTTP
and HTTPS requests" by listing both sockets in one block: `listen 80;` and
`listen 443 ssl;` together with the same `server_name`. That is exactly the
shape in the Quick Copy-Paste block; redirect 80 to HTTPS separately only if
your convention requires it.

## Directive Reference

| Directive | Documented default | Context | Documented behavior |
| --- | --- | --- | --- |
| proxy_pass | no default | location, if in location, limit_except | Protocol, address, and optional URI the location maps to |
| proxy_set_header | Host $proxy_host; Connection close | http, server, location | Redefines or appends request fields sent upstream |
| proxy_http_version | 1.1 (1.0 before 1.29.7) | http, server, location | HTTP version for proxying; 1.1 recommended with keepalive |
| proxy_read_timeout | 60s | http, server, location | Max gap between two successive reads before the connection closes |
| proxy_connect_timeout | 60s | http, server, location | Upstream connect timeout; cannot usually exceed 75 seconds |
| proxy_buffering | on | http, server, location | Buffers responses received from the proxied server |
| ssl_certificate | no default | http, server | Certificate file sent to every connecting client |
| ssl_certificate_key | no default | http, server | Private key file; restricted access, readable by the master process |
| ssl_protocols | TLSv1.2 TLSv1.3 | http, server | TLS versions accepted; documented default is TLSv1.2 TLSv1.3 |
| ssl_session_cache | none | http, server | Shared session cache between workers; about 4000 sessions per megabyte |
| ssl_session_timeout | 5 minutes | http, server | Session cache timeout; raise it to reuse sessions longer |

## Common Failure Modes & Practical Fixes

The mechanisms below come from the documented behavior quoted above; mapping
them to specific status codes is practical convention, not a documented
requirement.

| Symptom | Documented mechanism | Practical fix |
| --- | --- | --- |
| 502 Bad Gateway on every request | Upstream unreachable at the proxy_pass address/port | Confirm the app listens on that port; curl it locally first |
| 502 only on WebSocket handshake | Upgrade and Connection are hop-by-hop and not passed by default | Forward both: proxy_set_header Upgrade $http_upgrade; Connection $connection_upgrade |
| WebSocket dies after ~60s idle | Connection closes if nothing is transmitted within 60 seconds | Raise proxy_read_timeout or have the app send WebSocket ping frames |
| 504 Gateway Time-out on slow backends | Upstream exceeds connect/read timeouts | Raise proxy_connect_timeout and proxy_read_timeout for that location |
| Large or streamed responses feel laggy | proxy_buffering on holds data in buffers | Turn proxy_buffering off for streaming endpoints (convention) |
| Apps generate http:// links behind HTTPS | X-Forwarded-Proto not forwarded | Set proxy_set_header X-Forwarded-Proto $scheme (convention) |
| Wrong Host seen by the app | Default rewrites Host to $proxy_host | Set proxy_set_header Host $host (convention) |

## Sources

- https://nginx.org/en/docs/http/ngx_http_proxy_module.html (accessed 2026-12-17)
- https://nginx.org/en/docs/http/configuring_https_servers.html (accessed 2026-12-17)
- https://nginx.org/en/docs/http/websocket.html (accessed 2026-12-17)
- https://nginx.org/en/docs/http/ngx_http_ssl_module.html (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
