---
title: "OpenSSH Server Hardening Checklist: Exact sshd_config Directives, Ed25519 Keys & Zero-Lockout Testing"
date: "2026-12-17"
lane: "14"
slug: "openssh-server-hardening-sshd-config-keys-checklist"
author: "AllieCat Productions"
description: "Copy-paste OpenSSH server hardening: exact sshd_config directives, Ed25519 keys, zero-lockout testing with sshd -t, and practical failure-mode fixes."
tags: ["openssh", "sshd-config", "ssh-hardening", "ed25519", "linux"]
draft: false
categories: ["Small-Team Security"]
review_passes: 3
---

# OpenSSH Server Hardening Checklist: Exact sshd_config Directives, Ed25519 Keys & Zero-Lockout Testing

> *Educational checklists only -- not legal or compliance advice.*

Based on the official OpenSSH manual pages (`sshd_config(5)`, `ssh-keygen(1)`, and `sshd(8)`, accessed 2026-12-17; linked in Sources below).

## Quick Copy-Paste Summary / Deliverable

Generate an Ed25519 key pair:

```sh
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519_server
```

Create the drop-in file `/etc/ssh/sshd_config.d/00-hardening.conf`:

Check earlier drop-ins first: `ls /etc/ssh/sshd_config.d/` (some distro images ship their own `00-*.conf` drop-in, which can still precede or collide with `00-hardening.conf` in lexical order), then inspect the effective merged config with `sudo sshd -T` (`sshd(8)` documents `-T` as extended test mode that outputs the effective configuration to stdout).

```
PermitRootLogin no
PasswordAuthentication no
KbdInteractiveAuthentication no
PubkeyAuthentication yes
AllowUsers adminuser
MaxAuthTries 3
```

Validate, then reload:

```sh
sudo sshd -t
sudo systemctl reload sshd
```

Note: the systemd unit is named `ssh` on Debian/Ubuntu but `sshd` on RHEL/Fedora/Arch; non-root `sshd -t` cannot read `/etc/ssh/ssh_host_*_key`, so keep `sudo`.

## Exact Configuration / Step-by-Step Walkthrough

### Step 1 -- Generate an Ed25519 key (documented)

ssh-keygen(1) lists `ed25519` among the supported key types: `ed25519 | ed25519-sk | ... | rsa`. Documented invocation:

```sh
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519_server
```

Copy the public key to the server (practical sysadmin convention, not an OpenSSH requirement -- the ssh-keygen man page does not document a copy helper):

```sh
ssh-copy-id -i ~/.ssh/id_ed25519_server.pub adminuser@server.example
```

### Step 2 -- Write the hardened drop-in (documented Include semantics)

sshd_config(5) documents the Include directive: `Include the specified configuration file(s). Multiple pathnames may be specified and each pathname may contain glob(7) wildcards that will be expanded and processed in lexical order.` It also documents that `Unless noted otherwise, for each keyword, the first obtained value will be used.`

Consequence: drop-ins in `/etc/ssh/sshd_config.d/` are processed in lexical order, and for most keywords the FIRST obtained value wins. A file named `99-hardening.conf` is read late in lexical order, so if an earlier drop-in already sets, say, `PasswordAuthentication`, the earlier value wins and your hardening file is silently ignored for that keyword. Practical fix: name the hardening file so it sorts early (for example `00-hardening.conf`), or grep the earlier drop-ins for duplicates before relying on it.

```
PermitRootLogin no
PasswordAuthentication no
KbdInteractiveAuthentication no
PubkeyAuthentication yes
AllowUsers adminuser
MaxAuthTries 3
```

### Step 3 -- Validate with `sshd -t` (documented)

sshd(8) documents: `-t Test mode. Only check the validity of the configuration file and sanity of the keys. This is useful for updating sshd reliably as configuration options may change.`

```sh
sudo sshd -t
```

If `sudo sshd -t` prints nothing, the configuration parsed cleanly. Fix any reported error before reloading.

### Step 4 -- Zero-lockout testing (practical convention)

Practical sysadmin convention, not an OpenSSH requirement: keep your existing root/sudo SSH session open while you open a second session to test key login. If the second login works, close the first. If it fails, the first session is still there to fix things.

Test from a second terminal:

```sh
ssh -i ~/.ssh/id_ed25519_server adminuser@192.0.2.10
```

### Directive Reference Table

| Directive | Documented meaning | Hardened value | Source |
|---|---|---|---|
| `PermitRootLogin` | `Indicates whether root can log in using ssh(1). The argument must be yes, prohibit-password, forced-commands-only, or no. The default is prohibit-password.` | `no` | sshd_config(5) |
| `PasswordAuthentication` | `Specifies whether password authentication is allowed. The default is yes.` | `no` | sshd_config(5) |
| `KbdInteractiveAuthentication` | `Specifies whether to allow keyboard-interactive authentication. All authentication styles from login.conf(5) are supported. The default is yes.` | `no` | sshd_config(5) |
| `PubkeyAuthentication` | `Specifies whether public key authentication is allowed. The default is yes.` | `yes` | sshd_config(5) |
| `AllowUsers` | `This keyword can be followed by a list of user name patterns, separated by spaces. If specified, login is allowed only for user names that match one of the patterns.` | `adminuser` | sshd_config(5) |
| `MaxAuthTries` | `Specifies the maximum number of authentication attempts permitted per connection. Once the number of failures reaches half this value, additional failures are logged. The default is 6.` | `3` | sshd_config(5) |
| `StrictModes` | `Specifies whether sshd(8) should check file modes and ownership of the user's files and home directory before accepting login.` | `yes` (default) | sshd_config(5) |
| `Include` | includes additional configuration files, processed in lexical order; first obtained value wins for most keywords | `/etc/ssh/sshd_config.d/*.conf` | sshd_config(5) |

## Common Failure Modes & Practical Fixes

| Failure mode | Practical fix | Source |
|---|---|---|
| Locked yourself out by disabling `PasswordAuthentication` before testing key login | Keep the existing session open, test key login in a second session, then close the old one | This guide |
| Drop-in order ignored because the first obtained value wins | Name the hardening file so it sorts early (`00-hardening.conf`) or grep earlier drop-ins for duplicate keywords (check for any distro-shipped `00-*.conf`) | This guide + sshd_config(5) |
| `StrictModes` rejects keys because `~/.ssh` is not `700` or `authorized_keys` is not `600` (practical sysadmin convention, not an OpenSSH requirement) | `chmod 700 ~/.ssh && chmod 600 ~/.ssh/authorized_keys && chown -R adminuser:adminuser ~/.ssh` | This guide (practical convention) + sshd_config(5) |
| Forgot `KbdInteractiveAuthentication no`, leaving PAM password prompts enabled (PAM is a Linux practical convention -- sshd_config(5) cites login.conf(5), not Linux PAM) | Add `KbdInteractiveAuthentication no` to the drop-in, re-run `sudo sshd -t`, reload sshd | This guide + sshd_config(5) |

## Sources

- sshd_config(5) (directives, defaults, and `Include` lexical-order semantics): https://man.openbsd.org/sshd_config.5 (accessed 2026-12-17)
- ssh-keygen(1) (Ed25519 key generation): https://man.openbsd.org/ssh-keygen.1 (accessed 2026-12-17)
- sshd(8) (`-t` test mode and `-T` extended test mode): https://man.openbsd.org/sshd.8 (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
