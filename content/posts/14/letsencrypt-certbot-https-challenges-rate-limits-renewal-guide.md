---
title: "Let's Encrypt & Certbot HTTPS Renewal Guide: HTTP-01 vs DNS-01 Challenges, Rate Limits & Safe Dry-Run Automation"
date: "2026-12-17"
lane: "14"
slug: "letsencrypt-certbot-https-challenges-rate-limits-renewal-guide"
author: "AllieCat Productions"
description: "Copy-paste Let's Encrypt and Certbot guide: HTTP-01 vs DNS-01 challenges, exact production rate limits, staging dry-runs, and safe renewal automation."
tags: ["letsencrypt", "certbot", "https", "acme", "tls"]
draft: false
categories: ["Small-Team Security"]
review_passes: 3
---

# Let's Encrypt & Certbot HTTPS Renewal Guide: HTTP-01 vs DNS-01 Challenges, Rate Limits & Safe Dry-Run Automation

> *Educational walkthrough only -- not legal or compliance advice.*

Sources: official Let's Encrypt documentation and Certbot documentation, accessed 2026-12-17; the three pages used are listed in the Sources section at the end of this guide.

## Challenge Comparison: HTTP-01 vs DNS-01

| Feature | HTTP-01 | DNS-01 |
| --- | --- | --- |
| Proof mechanism | A file served at `http://<YOUR_DOMAIN>/.well-known/acme-challenge/<TOKEN>` (plain HTTP, port 80) | A TXT record placed at `_acme-challenge.<YOUR_DOMAIN>` |
| Wildcard certificates | Validates individual names via files | "It also allows you to issue wildcard certificates." |
| Difficulty | "the most common challenge type today" | "harder to configure than HTTP-01, but can work in scenarios that HTTP-01 can't" |
| Best for | Any server reachable on port 80 | DNS providers with an API; servers that cannot serve port 80 |

The docs give the default advice bluntly: "If you're unsure, go with your client's defaults or with HTTP-01."

On the port question the challenge-types page is literal, not inferential: "The HTTP-01 challenge can only be done on port 80. Allowing clients to specify arbitrary ports would make the challenge less secure, and so it is not allowed by the ACME standard." The same page adds that HTTP-01 validation "follows redirects, up to 10 redirects deep. It only accepts redirects to 'http:' or 'https:', and only to ports 80 or 443."

Behind a reverse proxy or a non-80 frontend: validation follows those redirects, so a proxy that forwards to your app on another port is fine as long as the redirect chain stays on ports 80 or 443 -- but "If you have multiple web servers, you have to make sure the file is available on all of them." If port 80 is genuinely unavailable to you, the docs point at TLS-ALPN-01: "It works if port 80 is unavailable to you" and it is "best suited to authors of TLS-terminating reverse proxies that want to perform host-based validation like HTTP-01, but want to do it entirely at the TLS layer in order to separate concerns."

## HTTP-01 in Practice

From the challenge-types page: "Let's Encrypt gives a token to your ACME client, and your ACME client puts a file on your web server at http://<YOUR_DOMAIN>/.well-known/acme-challenge/<TOKEN> . That file contains the token, plus a thumbprint of your account key. Once your ACME client tells Let's Encrypt that the file is ready, Let's Encrypt tries retrieving it (potentially multiple times from multiple vantage points)."

Obtain a certificate without touching any existing web server config (Certbot spins up its own temporary listener):

```sh
sudo certbot certonly --standalone -d app.example.com
```

Certbot's docs describe this mode: "Use standalone mode to obtain a certificate if you don't want to use (or don't currently have) existing server software."

If nginx is already running on port 80 and you want Certbot to handle the config too:

```sh
sudo certbot --nginx -d app.example.com
```

The docs recommend "backing up Nginx configurations before using it (though you can also revert changes to configurations with `certbot --nginx rollback`)" and note "You can use it by providing the --nginx flag on the commandline."

## DNS-01 in Practice

From the challenge-types page: "This challenge asks you to prove that you control the DNS for your domain name by putting a specific value in a TXT record under that domain name." After the token is issued, "your client will create a TXT record derived from that token and your account key, and put that record at _acme-challenge.<YOUR_DOMAIN> . Then Let's Encrypt will query the DNS system for that record."

Wildcard certificate, entered manually (the docs' example hostnames are generic):

```sh
sudo certbot certonly --manual --preferred-challenges dns -d "*.example.com" -d example.com
```

Auto-renewal caveat for `--manual`: "Certificates created using --manual do not support automatic renewal unless combined with an authentication hook script via --manual-auth-hook to automatically set up the required HTTP and/or TXT challenges." Without a hook, "To manually renew a certificate using --manual without hooks, repeat the same certbot --manual command you used to create the certificate originally" -- and because that means copy-pasting new TXT records each time, "the command cannot be automated with a cron job."

Two operational notes straight from the docs:

- "Since automation of issuance and renewals is really important, it only makes sense to use DNS-01 challenges if your DNS provider has an API you can use to automate updates."
- "Note that putting your full DNS API credentials on your web server significantly increases the impact if that web server is hacked. Best practice is to use more narrowly scoped API credentials, or perform DNS validation from a separate server and automatically copy certificates to your web server."

## Production Rate Limits (Last Updated August 5, 2026)

The rate-limits page (last updated August 5, 2026) opens with the mechanism: "Limits are calculated, per request, using a token bucket algorithm," and warns: "If you've hit a rate limit, we don't have a way to temporarily reset it."

Current production limits, quoted verbatim:

| Limit | Value | Refill rate |
| --- | --- | --- |
| New Orders per Account | "Up to 300 new orders can be created by a single account every 3 hours." | "1 order every 36 seconds" |
| New Certificates per Registered Domain | "Up to 50 certificates can be issued per registered domain (or IPv4 address, or IPv6 /64 range) every 7 days." (global across accounts) | "1 certificate every 202 minutes" |
| New Certificates per Exact Set of Identifiers | "Up to 5 certificates can be issued per exact same set of identifiers every 7 days." (global across accounts) | "1 certificate every 34 hours" |
| Authorization Failures per Identifier per Account | "Up to 5 authorization failures per identifier can be incurred by one account every hour." | "1 per identifier every 12 minutes" |

A registered domain means "the part of the domain you purchased from your domain name registrar" -- for `www.example.com` that is `example.com`; Let's Encrypt uses the Public Suffix List to identify it.

The docs' own testing advice: "When testing or troubleshooting your applications, we recommend configuring your client to use our staging environment, which has significantly higher limits." Earlier on the page: "If you're actively developing or testing a Let's Encrypt client, please utilize our staging environment instead of the production API."

## Safe Dry-Run Automation

Test the whole renewal path (challenge + issuance logic) without burning production limits:

```sh
sudo certbot renew --dry-run
```

The Certbot docs say: "we advise you to make a backup of the file beforehand and test its validity with the `certbot renew --dry-run` command."

Issue against the staging CA first when iterating on configuration, then flip to production:

```sh
sudo certbot --nginx -d app.example.com --staging
sudo certbot --nginx -d app.example.com
```

On the staging/test-cert flag, the docs list `--test-cert, --staging` as one option: "Use the Let's Encrypt staging server to obtain or revoke test (invalid) certificates; equivalent to --server https://acme-staging-v02.api.letsencrypt.org/directory" -- so the two flags are aliases of each other. The revoke note follows from that: "If the certificate being revoked was obtained via the --staging, --test-cert or a non-default --server flag, that flag must be passed to the revoke subcommand."

Renewals: "Most Certbot installations come with automatic renewals preconfigured." To reload your web server only after a successful renewal:

```sh
sudo certbot renew --deploy-hook "systemctl reload nginx"
```

From the docs: "If you want your hook to run only after a successful renewal, use --deploy-hook in a command like this." Hooks can also run before and after each attempt ("--pre-hook and --post-hook hooks run before and after each attempt to renew it"), and "You can also specify hooks by placing files in subdirectories of Certbot's configuration directory."

First check what your install already ships. The docs: "On Linux and BSD, you can check to see if your installation method has pre-installed a timer for you. To do so, look for the certbot renew command in either your system's crontab (typically /etc/crontab or /etc/cron.*/*) or systemd timers (systemctl list-timers)." So the split is: package installs that ship a systemd timer show up under `systemctl list-timers`; classic cron installs show up in `/etc/crontab` or `/etc/cron.*/*`. Certbot handles the case where both exist: "Certbot has been carefully engineered to handle the case where both manual automated renewal and pre-installed automated renewal are set up."

If neither exists, add one. Certbot's documented cron example schedules `certbot renew` twice daily (`0 0,12 * * *`, midnight and noon) with a randomized delay of up to an hour so that many servers do not all renew at the same instant:

```sh
SLEEPTIME=$(awk 'BEGIN{srand(); print int(rand()*(3600+1))}'); echo "0 0,12 * * * root sleep $SLEEPTIME && certbot renew -q --deploy-hook \"systemctl reload nginx\"" | sudo tee -a /etc/crontab > /dev/null
```

One shell note: Certbot's docs print the assignment as `SLEEPTIME = $( ... )` with spaces around the `=`; in POSIX shells that form parses `SLEEPTIME` as a command name (command not found) and leaves the variable empty, which would bake a bare `sleep` into the cron entry and skip the renewal. The line above drops the spaces so the assignment actually lands.

Two path notes: the docs' line calls bare `certbot`, which resolves through your PATH; as a practical convention (not named in `using.html`), if you installed Certbot as a snap, the binary typically lives at `/snap/bin/certbot` rather than `/usr/bin/certbot`, so run `command -v certbot` and use the path it prints if it is not where you expect. And Certbot skips renewals that are not due, so running it twice daily costs nothing when a certificate has weeks of validity left.

## Common Failure Modes

1. **Burning production rate limits before testing.** The docs call out the usual culprits: "Reinstalling your client multiple times to troubleshoot an unknown error, or deleting your ACME client's configuration data each time you deploy your application, are common ways to hit this limit." Fix: run everything against `--staging` first, and use `certbot renew --dry-run` before trusting automation.
2. **Port 80 blocked on HTTP-01.** "Validation failures when using the HTTP-01 and TLS-ALPN-01 methods usually stem from network or firewall configurations that prevent Let's Encrypt validation servers from reaching your server." Fix: open port 80 inbound, or switch to DNS-01.
3. **DNS-01 propagation delays and typos.** "Validation failures when using the DNS-01 method often result from missed steps or typos during the initial setup process." Fix: wait for the TXT record at `_acme-challenge.example.com` to propagate before letting the client retry, and double-check the record value.
4. **Missing CNAME for delegated subzones.** "Typically, this validation method requires you to create a CNAME record in your main DNS zone, enabling your client to set the necessary DNS records during the validation process." Fix: create the CNAME once, then let automation manage the TXT records.
5. **Hitting the 5-certificates-per-identifier-set limit.** Because it refills at only "1 certificate every 34 hours," repeated identical issuances stall for days. Fix: stage first; if you are truly stuck, the docs note you "can change the set of identifiers by adding blog.example.com to request additional certificates" -- but those new orders then count against the New Orders per Account and New Certificates per Registered Domain limits.

## Sources

- Challenge Types (accessed 2026-12-17): https://letsencrypt.org/docs/challenge-types/
- Rate Limits (accessed 2026-12-17): https://letsencrypt.org/docs/rate-limits/
- Certbot: Using Certbot (accessed 2026-12-17): https://eff-certbot.readthedocs.io/en/latest/using.html

*Published by AllieCat Productions (online digital publishing & tools).*
