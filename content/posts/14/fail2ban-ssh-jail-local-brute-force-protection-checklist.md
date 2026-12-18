---
title: "Fail2Ban SSH Brute-Force Protection and jail.local Hardening Checklist"
date: "2026-12-17"
lane: "14"
slug: "fail2ban-ssh-jail-local-brute-force-protection-checklist"
author: "AllieCat Productions"
description: "Hardening checklist for Fail2Ban SSH brute-force protection: jail.local overrides, core parameters, sshd filter modes, and a safe rollout path."
tags: ["fail2ban", "ssh-security", "linux-hardening", "brute-force-protection", "jail-local", "self-hosting"]
draft: false
categories: ["Small-Team Security"]
review_passes: 3
---

# Fail2Ban SSH Brute-Force Protection and jail.local Hardening Checklist

*Educational checklists only -- not legal or compliance advice.*

Fail2Ban bans hosts that cause multiple authentication errors. This guide builds a hardening setup for an internet-facing SSH server using the upstream Fail2Ban master files: `README.md`, `config/jail.conf`, and `config/filter.d/sshd.conf`. Every parameter, default, and mode name below is quoted from those files; practical habits that go beyond them are labeled as convention.

## Quick Copy-Paste Summary / Deliverable

Starter `/etc/fail2ban/jail.local` (practical convention built from the documented parameters quoted below -- the upstream files ship jails disabled by default, so you enable what you actually run; the starter's `bantime = 1h` is a chosen practical convention, distinct from `[DEFAULT]`'s documented `10m` default):

```ini
[DEFAULT]
bantime  = 1h
findtime  = 10m
maxretry = 5
ignoreip  = 127.0.0.1/8 192.0.2.0/24
backend = auto

[sshd]
enabled = true
port    = ssh
mode    = normal
```

Verification habits (practical convention; `fail2ban-client` is the documented control interface):

```bash
fail2ban-client -h
fail2ban-client version
fail2ban-client status
fail2ban-client status sshd
```

The upstream README is blunt about the control interface:

> configure the server using commands sent to it by `fail2ban-client`.

## Exact Configuration / Step-by-Step Walkthrough

### Step 1 -- Install Fail2Ban

Distribution packages are the normal path. If your distro is not listed, the README covers a source install:

> If your distribution is not listed, you can install from GitHub:

> sudo python setup.py install

The README also tells you how to sanity-check the install:

> Just type: fail2ban-client -h to see if everything is alright. You should always use fail2ban-client and never call fail2ban-server directly.

> You can verify that you have the correct version installed with fail2ban-client version

### Step 2 -- Never edit jail.conf directly

The `jail.conf` header is explicit about the override pattern that survives package upgrades:

```ini
# Changes:  in most of the cases you should not modify this
#           file, but provide customizations in jail.local file,
#           or separate .conf files under jail.d/ directory, e.g.:
```

```ini
# YOU SHOULD NOT MODIFY THIS FILE.
# It will probably be overwritten or improved in a distribution update.
# Provide customizations in a jail.local file or a jail.d/customisation.local.
```

So create `/etc/fail2ban/jail.local` (or drop files into `/etc/fail2ban/jail.d/*.conf`) and put every customization there.

### Step 3 -- Set the [DEFAULT] timing knobs

The documented defaults in `[DEFAULT]` are:

```ini
bantime  = 10m
findtime  = 10m
maxretry = 5
backend = auto
```

Useful companions documented right there in `[DEFAULT]` (shown as commented examples upstream):

```ini
#ignoreip = 127.0.0.1/8 ::1
#bantime.increment = true
#banaction = iptables-multiport
#banaction_allports = iptables-allports
```

The `[DEFAULT]` section documents the `backend` options verbatim:

```ini
# "backend" specifies the backend used to get files modification.
# Available options are "pyinotify", "polling", "systemd" and "auto".
# This option can be overridden in each jail as well.
#
# pyinotify: requires pyinotify (a file alteration monitor) to be installed.
#              If pyinotify is not installed, Fail2ban will use auto.
# polling:   uses a polling algorithm which does not require external libraries.
# systemd:   uses systemd python library to access the systemd journal.
#              Specifying "logpath" is not valid for this backend.
#              See "journalmatch" in the jails associated filter config
# auto:      will try to use the following backends, in order:
#              pyinotify, polling.
```

So `backend = auto` tries pyinotify first, then polling; `backend = systemd` reads the systemd journal through the systemd python library. Practical convention: on a systemd host whose SSH failures land in the journal rather than a log file, `systemd` is the backend to reach for -- the file itself never uses the word "journald".

`ignoreip` is your lockout insurance: a list of IP addresses, CIDR masks or DNS hosts that never get banned. Put your management network in it -- `192.0.2.0/24` above is the RFC TEST-NET-1 range used here as a generic placeholder; swap in your real ranges.

The default action line in `[DEFAULT]` is:

```ini
action = %(action_)s
```

with this guidance from the file:

```ini
# Choose default action.  To change, just override value of 'action' with the
# interpolation to the chosen action shortcut (e.g.  action_mw, action_mwl, etc) in jail.local
# globally (section [DEFAULT]) or per specific section
```

### Step 4 -- Enable the sshd jail

Upstream ships everything disabled:

```ini
# "enabled" enables the jails.
#  By default all jails are disabled, and it should stay this way.
#  Enable only relevant to your setup jails in your .local or jail.d/*.conf
#
# true:  jail will be enabled and log files will get monitored for changes
# false: jail is not enabled
enabled = false
```

The `[sshd]` section as shipped:

```ini
[sshd]
#mode   = normal
port    = ssh
logpath = %(sshd_log)s
backend = %(sshd_backend)s
```

`logpath = %(sshd_log)s` resolves through the `[INCLUDES]` section -- the shipped file activates `before = paths-debian.conf` and keeps `#before = paths-distro.conf` commented out -- so you normally do not hardcode a log path in the jail section.

### Step 5 -- Pick the sshd filter mode

Both `jail.conf` and `filter.d/sshd.conf` document the same mode ladder:

```ini
# To use more aggressive sshd modes set filter parameter "mode" in jail.local:
# normal (default), ddos, extra or aggressive (combines all).
# See "tests/files/logs/sshd" or "filter.d/sshd.conf" for usage example and details.
```

and from `sshd.conf` itself:

```ini
# Parameter "mode": normal (default), ddos, extra or aggressive (combines all)
mode = normal
```

The mode regexes in `sshd.conf` show what each mode adds -- for example the ddos matcher:

```ini
mdre-ddos = ^(?:Did not receive identification string from|Timeout before authentication for(?: connection from)?) <HOST>
```

and `aggressive` simply combines the others:

```ini
mdre-aggressive = %(mdre-ddos)s
%(mdre-extra)s
```

Start with `normal`; move to `aggressive` when a brute-force flood is saturating the log or the connection handshake.

### Step 6 -- Apply and verify

Restart or reload Fail2Ban through your init system, then use the client to confirm the jail is live:

```bash
fail2ban-client status sshd
```

Expected shape (practical convention): the jail reports its total bans and currently banned IPs. If the count stays at zero while you mistype a password on purpose, something in Steps 3-5 is misconfigured.

## Parameters and SSHD Modes Reference

| Parameter | Documented value / example | Documented in | Notes |
|---|---|---|---|
| `bantime` | `10m` | `[DEFAULT]` | How long a ban lasts; supports time suffixes like `1h`. |
| `findtime` | `10m` | `[DEFAULT]` | Window in which failures are counted. |
| `maxretry` | `5` | `[DEFAULT]` | Failures inside `findtime` that trigger a ban. |
| `backend` | `auto` | `[DEFAULT]` | Log source; per the file, `auto` tries pyinotify then polling, and `systemd` uses the systemd python library to access the systemd journal. |
| `ignoreip` | `127.0.0.1/8 ::1` (example) | `[DEFAULT]` | Never-banned list: IPs, CIDR masks or DNS hosts. |
| `bantime.increment` | `true` (example) | `[DEFAULT]` | Uses a database of previously banned IPs to grow bans. |
| `banaction` | `iptables-multiport` (example) | `[DEFAULT]` | Action shortcut for multi-port bans. |
| `banaction_allports` | `iptables-allports` (example) | `[DEFAULT]` | Action shortcut banning all ports. |
| `action` | `%(action_)s` | `[DEFAULT]` | Default action; override via action shortcuts like `action_mw`. |
| `enabled` | `false` by default | `[DEFAULT]` | All jails ship disabled; enable only what you run. |
| `mode` (sshd) | `normal` (default) | `[sshd]` + `sshd.conf` | Ladder: `normal`, `ddos`, `extra`, `aggressive` (combines all). |
| `port` (sshd) | `ssh` | `[sshd]` | Port or service name to monitor/ban on. |
| `logpath` (sshd) | `%(sshd_log)s` | `[sshd]` | Resolved via paths-distro/paths-debian includes. |
| `backend` (sshd) | `%(sshd_backend)s` | `[sshd]` | Per-jail backend override via interpolation. |

## Common Failure Modes & Practical Fixes

| Failure mode | Symptom | Practical fix |
|---|---|---|
| Editing `jail.conf` directly | Customizations vanish after a package update | Move everything to `jail.local` or `jail.d/*.conf` per the file header. |
| No `ignoreip` set | One bad ban locks you out of your own management range | Add your admin IPs/CIDRs to `ignoreip` before enabling the jail. |
| Wrong `backend` on a systemd host | Jail sees zero failures because it reads a nonexistent `/var/log/auth.log` | Practical convention: keep `backend = auto`, or set `backend = systemd` explicitly. |
| Jail never enabled | `fail2ban-client status sshd` shows nothing active | Remember `enabled = false` is the shipped default; set `enabled = true` in `[sshd]`. |
| Hardcoded log path that does not exist | Jail starts but never bans | Rely on `logpath = %(sshd_log)s` so the distro paths include resolves it. |
| `normal` mode too quiet under attack floods | Handshake-level noise never counts as failures | Switch `mode` to `ddos`, `extra`, or `aggressive` per the documented ladder. |

## Sources

- [Fail2Ban upstream README.md (master)](https://raw.githubusercontent.com/fail2ban/fail2ban/master/README.md) -- accessed 2026-12-17
- [Fail2Ban jail.conf (master)](https://raw.githubusercontent.com/fail2ban/fail2ban/master/config/jail.conf) -- accessed 2026-12-17
- [Fail2Ban sshd filter config (master)](https://raw.githubusercontent.com/fail2ban/fail2ban/master/config/filter.d/sshd.conf) -- accessed 2026-12-17

*Published by AllieCat Productions (online digital publishing & tools).*
