---
title: "Caddyfile Deep Dive: Request Matchers, Snippets, Security Headers, and TLS Options"
date: "2026-12-18"
lane: "15"
slug: "caddy-caddyfile-matchers-headers-snippets-tls-options-guide"
author: "AllieCat Productions"
description: "Caddyfile deep dive: snippets and import, path versus named matchers, header operators, defer, and internal, dns, protocols, and on_demand TLS options."
tags: ["caddy", "caddyfile", "matchers", "headers", "tls", "snippets", "self-hosting", "web-server"]
draft: false
categories: ["Home-Lab Infrastructure"]
review_passes: 3
---

# Caddyfile Deep Dive: Request Matchers, Snippets, Security Headers, and TLS Options

The Caddyfile is Caddy's human-friendly configuration language, and four parts of it carry most of the day-to-day work: reusable snippets, request matchers, the `header` directive, and the `tls` directive. This guide walks all four with verbatim documentation quotes and copy-pasteable examples, so a single block can be reused across sites, scoped to exactly the right requests, and secured with the right headers and certificates.

## Quick Copy-Paste Summary

```caddyfile
# Reusable snippet + import
(logging) {
	log {
		output file /var/log/caddy.log
		format json
	}
}

example.com {
	import logging
}

www.example.com {
	import logging
}
```

```caddyfile
# Named matcher set, then reuse it
@postfoo {
	method POST
	path /foo/*
}
reverse_proxy @postfoo localhost:9000
```

```caddyfile
# Header operators in one block
example.com {
	header +X-Frame-Options "DENY"
	header -Server
	header ?X-Custom "default-value"
	header Cache-Control "no-cache" /no-cache/ /no-store/
}
```

```caddyfile
# TLS options in one site block
example.com {
	tls internal {
		protocols tls1.2 tls1.3
		# In production, on_demand requires the on_demand_tls global option:
		# "Doing so in production is insecure unless you also configure the on_demand_tls global option to mitigate abuse."
		on_demand
	}
}
```

## Step-by-Step Walkthrough

### 1. Snippets: define once, import anywhere

From the Caddyfile concepts documentation: "You can define special blocks called snippets by giving them a name surrounded in parentheses." A snippet is a named block defined outside site blocks:

```caddyfile
(logging) {
	log {
		output file /var/log/caddy.log
		format json
	}
}
```

Then reuse it: "And then you can reuse this anywhere you need, using the special import directive:"

```caddyfile
example.com {
	import logging
}

www.example.com {
	import logging
}
```

The `import` directive is more than a snippet alias. From the same page: "The import directive can also be used to include other files in its place. If the argument does not match a defined snippet, it will be tried as a file. It also supports globs to import multiple files." And it is flexible about placement: "As a special case, it can appear anywhere within the Caddyfile (except as an argument to another directive), including outside of site blocks:"

```caddyfile
{
	email admin@example.com
}

import sites/*
```

Snippets can take arguments. The placeholder `{args[0]}` receives the first argument passed after the snippet name:

```caddyfile
(snippet) {
	respond "Yahaha! You found {args[0]}!"
}

a.example.com {
	import snippet "Example A"
}

b.example.com {
	import snippet "Example B"
}
```

There is also an experimental (v2.9.x+) form where you pass an optional block into an imported snippet, and the snippet consumes it via the `{block}` placeholder. The docs mark this form experimental as of 2026-12-18, so version-gate it if you are on an older Caddy release:

```caddyfile
(snippet) {
	{block}
	respond "OK"
}

a.example.com {
	import snippet {
		header +foo bar
	}
}

b.example.com {
	import snippet {
		header +bar foo
	}
}
```

Named routes are the sibling concept: "Named routes use syntax similar to snippets; they're a special block defined outside of site blocks, prefixed with `&(` and ending in `)` with the name in between." They are marked experimental in the Caddy docs as of 2026-12-18, so version-gate them if you are on an older Caddy release:

```caddyfile
&(app-proxy) {
	reverse_proxy app-01:8080 app-02:8080
}
```

### 2. Request matchers: wildcard, path, and named

From the request matchers documentation, a matcher token immediately following a directive limits that directive's scope, and can take one of these three forms:

1. `*` to match all requests (wildcard; default).
2. `/path` -- start with a forward slash to match a request path.
3. `@name` to specify a named matcher.

"If the matcher token is omitted, it is the same as a wildcard matcher (`*`)." So these two are identical:

```caddyfile
reverse_proxy localhost:9000
reverse_proxy * localhost:9000
```

Path matchers are the most common form, and they have one sharp edge. From the docs: "Path matching is an exact match by default, not a prefix match. You must append a `*` for a fast prefix match." The docs give the concrete trap: "`/foo*` will match `/foo` and `/foo/` as well as `/foobar`; you might actually want `/foo/*` instead." The `path` matcher documents the wildcard positions explicitly:

- At the end only, for a prefix match (`/prefix/*`)
- At the beginning only, for a suffix match (`*.suffix`)
- On both sides only, for a substring match (`*/contains/*`)
- In the middle only, for a globular match (`/accounts/*/info`)

"Slashes are significant." Everything that is not a path or wildcard matcher must be a named matcher: "All matchers that are not path or wildcard matchers must be named matchers. This is a matcher that is defined outside of any particular directive, and can be reused." A named matcher is just a set you give a unique name:

```caddyfile
@name {
	...
}
```

or, if there is only one matcher in the set, you can put it on the same line: `@name ...`. Then you use it "by specifying it as the first argument to a directive": `directive @name`.

The documented websocket example combines two header matchers in one named matcher:

```caddyfile
example.com {
	@websockets {
		header Connection *Upgrade*
		header Upgrade    websocket
	}
	reverse_proxy @websockets localhost:6001
	reverse_proxy localhost:8080
}
```

The standard matcher inventory relevant to most setups:

- `header <field> [<value>]` -- match by request header fields. A field prefixed with `!` must not exist to match (omit the value arg). A value prefixed with `*` performs a fast suffix match, suffixed with `*` a fast prefix match, and enclosed by `*` a fast substring match.
- `method <verbs...>` -- match by HTTP method; "Verbs are case-insensitive, since they are converted to uppercase, so `post` is the same as `POST`". Multiple `method` matchers are OR'ed together.
- `remote_ip <ranges...>` -- match by the IP address of the immediate peer; accepts exact IPs or CIDR ranges. As a shortcut, `private_ranges` matches all private IPv4 and IPv6 ranges. Multiple `remote_ip` matchers in one named matcher "will be merged and OR'ed together."
- `client_ip <ranges...>` -- same shape as `remote_ip`, but "best used when the trusted_proxies global option is configured, otherwise it acts identically to the remote_ip matcher."
- `expression <cel...>` -- match by any CEL (Common Expression Language) expression that returns `true` or `false`. Caddy placeholders may be used inside CEL expressions, and regular expressions should be written as CEL raw strings, e.g. `path_regexp(r'^/bar\b')`.

### 3. The header directive: set, add, delete, default, defer

The `header` directive "manipulates HTTP response header fields. It can set, add, and delete header values, or perform replacements using regular expressions." The documented syntax shows the full operator set:

```caddyfile
header [<matcher>] [[+|-|?|>]<field> [<value>|<find>] [<replace>]] {
	# Add
	+<field> <value>

	# Set
	<field> <value>

	# Set with defer
	><field> <value>

	# Delete
	-<field>

	# Replace
	<field> <find> <replace>

	# Replace with defer
	><field> <find> <replace>

	# Default
	?<field> <value>

	[defer]

	match <inline_response_matcher>
}
```

The operator semantics, straight from the docs:

- No prefix: "With no prefix, the field is set (overwritten)."
- `+`: "Prefix with `+` to add the field instead of overwriting (setting) the field if it already exists; header fields can appear more than once in a response."
- `-`: "Prefix with `-` to delete the field. The field may use prefix or suffix `*` wildcards to delete all matching fields."
- `?`: "Prefix with `?` to set a default value for the field. The field is only written if it doesn't yet exist."
- `>`: "Prefix with `>` to set the field, and enable `defer`, as a shortcut."

`defer` "defers the execution of header operations until the response is being sent to the client," and it is "automatically enabled under the following conditions:" when any header fields are deleted using `-`, when setting a default value with `?`, when using the `>` prefix on a set or replace operation, and when one or more `match` conditions are present. By default, "header operations are performed immediately unless any of the headers are being deleted (`-` prefix) or setting a default value (`?` prefix)."

Replace operations use RE2 regular expressions (the language included in Go). "Use `$1` or `$2` and so on to reference capture groups from the search pattern. If the replacement value is `""`, then the matching text is removed from the value."

The `match` subdirective applies header operations "only to responses that satisfy the specified conditions" via an inline response matcher. The documented cache-expiration example shows why `defer` matters there: to override the cache expiration that a proxy upstream had set, "enabling `defer` is necessary to ensure the header is set after the proxy writes its headers."

To touch request headers instead of response headers, use the separate `request_header` directive.

### 4. TLS options: internal, dns, protocols, on_demand

The `tls` directive takes a mode and a set of options. The full syntax block below tracks Caddy's current master documentation (as of 2026-12-18; newer subdirectives may require a recent Caddy release):

```caddyfile
tls [internal|force_automate|<email>] | [<cert_file> <key_file>] {
	protocols <min> [<max>]
	ciphers   <cipher_suites...>
	curves    <groups...>
	alpn      <values...>
	load      <paths...>
	ca        <ca_dir_url>
	ca_root   <pem_file>
	key_type  ed25519|p256|p384|rsa2048|rsa4096
	dns       <provider_name> [<params...>]
	propagation_timeout <duration>
	propagation_delay   <duration>
	dns_ttl             <duration>
	dns_challenge_override_domain <domain>
	resolvers <dns_servers...>
	eab       <key_id> <mac_key>
	on_demand
	reuse_private_keys
	client_auth {
		mode                   [request|require|verify_if_given|require_and_verify]
		trust_pool             <module>
		verifier               <module>
	}
	issuer          <issuer_name>  [<params...>]
	get_certificate <manager_name> [<params...>]
	insecure_secrets_log <log_file>
	renewal_window_ratio <ratio>
	force_automate
}
```

The four options this guide focuses on, verbatim from the docs:

- `internal`: "means to use Caddy's internal, locally-trusted CA to produce certificates for this site." The `internal` issuer takes a `ca` name (default: `local`), a `lifetime` for internally issued leaf certificates (default: `12h`), and `sign_with_root`. By default "the root CA certificate has a `3600d` lifetime (10 years) and the intermediate has a `7d` lifetime (7 days)." Caddy attempts to install the root CA certificate into the system trust store, "but this may fail when Caddy is running as an unprivileged user, or when running in a Docker container" -- then run `caddy trust` or copy the certificate out of the container.
- `dns`: "enables the DNS challenge using the specified provider plugin, which must be plugged in from one of the caddy-dns repositories. Each provider plugin may have their own syntax following their name; refer to their docs for details."
- `protocols`: "specifies the minimum and maximum protocol versions. DO NOT change these unless you know what you're doing. Configuring this is rarely necessary, because Caddy will always use modern defaults."
- `on_demand`: "enables On-Demand TLS for the hostnames given in the site block's address(es)." The docs attach a warning: "Doing so in production is insecure unless you also configure the on_demand_tls global option to mitigate abuse."

A complete example combining them:

```caddyfile
example.com {
	tls internal {
		protocols tls1.2 tls1.3
		# In production, on_demand requires the on_demand_tls global option:
		# "Doing so in production is insecure unless you also configure the on_demand_tls global option to mitigate abuse."
		on_demand
	}
	reverse_proxy localhost:9000
}
```

Note: the `header` defer timing and the internal-CA lifetimes above reflect current-doc defaults (as of 2026-12-18) and can differ by build or PKI configuration.

## Common Failure Modes & Practical Fixes

1. **`/foo*` matches more than you expect.** It matches `/foo`, `/foo/`, and `/foobar`. Use `/foo/*` when you want the prefix match that still requires the slash. Slashes are significant.
2. **Headers silently deferred.** Deleting with `-` or setting a default with `?` automatically defers the operation until the response is written to the client. If a header "appears late," check whether one of these prefixes is in play before adding an explicit `defer`.
3. **`client_ip` behaves like `remote_ip`.** Without the `trusted_proxies` global option configured, `client_ip` acts identically to the `remote_ip` matcher. If you are behind a proxy and see the proxy's address, configure `trusted_proxies` first.
4. **On-demand TLS without abuse mitigation.** `on_demand` in production without the `on_demand_tls` global option is flagged as insecure by the documentation -- anyone can request certificates for arbitrary hostnames your server will answer for.
5. **Import resolves to a file, not a snippet.** "If the argument does not match a defined snippet, it will be tried as a file." A typo in a snippet name silently becomes a file import; keep snippet names exact.

## Sources

- [Caddyfile Concepts](https://raw.githubusercontent.com/caddyserver/website/master/src/docs/markdown/caddyfile/concepts.md) (accessed 2026-12-18)
- [Request Matchers](https://raw.githubusercontent.com/caddyserver/website/master/src/docs/markdown/caddyfile/matchers.md) (accessed 2026-12-18)
- [header directive](https://raw.githubusercontent.com/caddyserver/website/master/src/docs/markdown/caddyfile/directives/header.md) (accessed 2026-12-18)
- [tls directive](https://raw.githubusercontent.com/caddyserver/website/master/src/docs/markdown/caddyfile/directives/tls.md) (accessed 2026-12-18)

*Published by AllieCat Productions (online digital publishing & tools).*
