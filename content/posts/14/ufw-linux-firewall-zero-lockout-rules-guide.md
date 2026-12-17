---
title: "UFW Linux Firewall Zero-Lockout Setup Guide: Exact Default Policies, SSH Rate Limiting & Rule Ordering"
date: "2026-12-17"
lane: "14"
slug: "ufw-linux-firewall-zero-lockout-rules-guide"
author: "AllieCat Productions"
description: "UFW zero-lockout setup: exact default policies, SSH rate limiting with limit, rule ordering, delete and insert, logging levels, and app profiles."
tags: ["linux", "ufw", "firewall", "ssh", "sysadmin"]
draft: false
categories: ["Small-Team Security"]
review_passes: 3
---

# UFW Linux Firewall Zero-Lockout Setup Guide: Exact Default Policies, SSH Rate Limiting & Rule Ordering

> *Educational checklists only -- not legal or compliance advice.*

UFW manages a Linux firewall through a simple command interface. Per the official Ubuntu Noble manual page: "This program is for managing a Linux firewall and aims to provide an easy to use interface for the user." This guide covers the exact default policies, SSH rate limiting, and the rule ordering that keeps you from locking yourself out.

## Quick Zero-Lockout Copy-Paste Setup Block

Run these in order. The SSH allow comes before `ufw enable`, so the port is open the moment the firewall activates. The SSH rule uses the RFC 5737 test subnet `192.0.2.0/24` -- swap in your own subnet (or `any`) before running on a real host. SSH normally listens on port 22, which is the port the rule below opens:

```bash
sudo ufw allow proto tcp from 192.0.2.0/24 to any port 22
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw enable
sudo ufw status verbose
```

Two common variants, depending on where sshd listens:

- Public host, SSH on the standard port 22: rate-limit the port instead of a plain allow, so brute-force attempts get throttled: `sudo ufw limit ssh/tcp`.
- sshd moved to a custom port such as 2222: rate-limit that port: `sudo ufw limit 2222/tcp comment 'SSH port'` -- the manual page's own rate-limit example.

Do not stack a plain `allow` and a `limit` on the same port blindly: rules are evaluated in order and the first match wins, so a broad `allow` rule added earlier shadows a later `limit` rule on the same port. Pick one rule per port.

## Exact Default Policies (Documented Behavior)

The manual page states the out-of-the-box policy set explicitly:

> "On installation, ufw is disabled with a default incoming policy of deny, a default forward policy of deny, and a default outgoing policy of allow, with stateful tracking for NEW connections for incoming and forwarded connections."

The default-policy syntax from the USAGE section is:

```
ufw [--dry-run] default allow|deny|reject [incoming|outgoing|routed]
```

And the manual page documents what the direction argument does: "deny|reject DIRECTION change the default policy for traffic going DIRECTION, where DIRECTION is one of incoming, outgoing or routed."

One caveat: the defaults quoted above are installation-time defaults. A host that has been reset (`ufw reset`) or custom-provisioned may not match them, so check `sudo ufw status verbose` before assuming what your host's current defaults are.

So `sudo ufw default deny incoming` and `sudo ufw default allow outgoing` set the documented installation defaults explicitly -- useful after a reset or when hardening a provisioning script. Note: those two commands are constructed from the documented USAGE grammar above (`default allow|deny|reject [incoming|outgoing|routed]`); they are valid invocations of that grammar, not verbatim sentences copied from the manual page.

## UFW Rule Action Reference Table

| Action | What ufw(8) documents | Typical use |
| --- | --- | --- |
| allow | "allow ARGS add allow rule." Matching packets are accepted. | Open a service port |
| deny | "deny ARGS add deny rule." Blocked packets are simply ignored. | Hide a port from scanners |
| reject | "Sometimes it is desirable to let the sender know when traffic is being denied, rather than simply ignoring it. In these cases, use reject instead of deny." Example: `ufw reject auth` | Explicit refusal with feedback to the sender |
| limit | "ufw supports connection rate limiting, which is useful for protecting against brute-force login attacks" | SSH and other brute-force targets |

The rate-limit behavior is documented with exact numbers: "When a limit rule is used, ufw will normally allow the connection but will deny connections if an IP address attempts to initiate 6 or more connections within 30 seconds". Typical usage is `ufw limit ssh/tcp`; the manual page's own example is `ufw limit 2222/tcp comment 'SSH port'`.

Two more documented behaviors worth knowing:

- "By default, ufw will apply rules to all available interfaces."
- "In the status output, 'Anywhere' is synonymous with 'any', 0.0.0.0/0 (IPv4) and ::/0 (IPv6)."

## Step-by-Step Walkthrough

1. Check the current state with `sudo ufw status verbose`. The manual page says "Use status verbose for extra information" -- defaults and log level included.
2. Allow SSH before enabling. From the REMOTE MANAGEMENT section: "administrators can do: ufw allow proto tcp from any to any port 22 before running 'ufw enable'. The rules will still be flushed, but the ssh port will be open after enabling the firewall."
3. Know what enable does to live connections: "When running ufw enable or starting ufw via its initscript, ufw will flush its chains. This is required so ufw can maintain a consistent state, but it may drop existing connections (eg ssh)." Once enabled, the behavior changes: "once ufw is 'enabled', ufw will not flush the chains when adding or removing rules (but will when modifying a rule or changing the default policy)".
4. Add rate limiting on the SSH port: `sudo ufw limit 2222/tcp comment 'SSH port'`. An IP attempting 6 or more connections within 30 seconds gets denied until the window passes.
5. Set defaults explicitly: `sudo ufw default deny incoming` and `sudo ufw default allow outgoing`.
6. Enable the firewall: `sudo ufw enable`.
7. Inspect numbered rules with `sudo ufw status numbered` -- "To see a list of numbered rules, use: ufw status numbered".
8. Fix ordering mistakes. "The rules are listed in the order they are evaluated by the kernel, and the first match wins" and "Rule ordering is important and the first match wins". Remove a rule with `sudo ufw delete 3` ("if you want to delete rule number '3', use: ufw delete 3"), or place a rule at a specific position. The manual page says: "if you have four rules, and you want to insert a new rule as rule number three, use:" -- adapted to RFC 5737 documentation space: `sudo ufw insert 3 deny to any port 22 from 192.0.2.135 proto tcp`. Documented modifiers: "delete RULE|NUM deletes the corresponding RULE", "insert NUM RULE insert the corresponding RULE as rule number NUM", "prepend RULE prepend the corresponding RULE to the top of the ruleset".
9. Turn on logging with `sudo ufw logging medium`. "ufw supports multiple logging levels. ufw defaults to a loglevel of 'low' when a loglevel is not specified." Valid levels: "LEVEL may be 'off', 'low', 'medium', 'high' and 'full'." Per-rule logging exists too: "ufw supports per rule logging" and "By default, no logging is performed when a packet matches a rule".
10. Use application profiles: `ufw app list` shows "the names of application profiles known to ufw"; `ufw app info <name>` shows the profile for a given application ("Details on the firewall profile for a given application can be seen with: ufw app info <name>"). "Users can specify an application name when adding a rule (quoting any profile names with spaces)." The USAGE line is `ufw [--dry-run] app list|info|default|update`.

## Common UFW Failure Modes Table

| Failure mode | What happens | Practical fix |
| --- | --- | --- |
| Enabling before allowing SSH | `ufw enable` flushes the chains; with no SSH rule in place you can lose remote access | Run `sudo ufw allow proto tcp from any to any port 22` first |
| Forgetting sudo | ufw commands fail with permission errors | Prefix every ufw command with sudo (practical note: read-only `ufw app list` and `ufw app info` may work without sudo depending on your distribution build, while rule-changing commands require root) |
| Shadowed rules | First match wins, so a broad early rule hides later specific rules | Check `sudo ufw status numbered`, then delete or insert to reorder |
| Comment updates via insert | "For existing rules, specifying a different comment updates the comment and specifying '' removes the comment" (note, 'insert' and 'prepend' cannot be used to update the comment) | Re-run the existing rule command (without `insert`/`prepend`) carrying the updated `comment '...'` |
| Log spam on busy systems | "Loglevels above medium generate a lot of logging output, and may quickly fill up your disk." | Drop to `sudo ufw logging low` or `sudo ufw logging off` |
| Deleting the wrong rule | Delete by number targets exactly one rule; generic IPv4/IPv6 rules need separate handling | Confirm with `sudo ufw status numbered` before deleting |
| Reset wiping rules | `ufw reset` "Disables and resets firewall to installation defaults" | Re-apply your defaults and allow rules after a reset |

## Sources

- Ubuntu Noble ufw(8) manual page: [https://manpages.ubuntu.com/manpages/noble/en/man8/ufw.8.html](https://manpages.ubuntu.com/manpages/noble/en/man8/ufw.8.html) (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
