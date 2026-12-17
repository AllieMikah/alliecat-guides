---
title: "OpenSSH ~/.ssh/config, Ed25519 Keys & Port Forwarding Guide: Copy-Paste Host Blocks, ProxyJump & Keepalives"
date: "2026-12-17"
lane: "12"
slug: "openssh-config-keys-port-forwarding-guide"
author: "AllieCat Productions"
description: "Copy-paste OpenSSH guide: ~/.ssh/config host blocks, Ed25519 keys, ProxyJump bastions, -L/-D port forwarding and keepalives, quoted from the man pages."
tags: ["openssh", "ssh", "linux", "cli", "devops"]
draft: false
categories: ["CLI & Git Recipes"]
review_passes: 3
---

# OpenSSH ~/.ssh/config, Ed25519 Keys & Port Forwarding Guide: Copy-Paste Host Blocks, ProxyJump & Keepalives

Every directive and flag below is quoted from the official OpenBSD OpenSSH man pages (all accessed 2026-12-17): `ssh_config(5)` at https://man.openbsd.org/ssh_config , `ssh(1)` at https://man.openbsd.org/ssh.1 and `ssh-keygen(1)` at https://man.openbsd.org/ssh-keygen.1 . Examples use the RFC 5737 documentation IP `203.0.113.20` and RFC 2606 hostnames (`bastion.example.com`, `app.example.com`). Items labeled "practical SSH convention" are working habits, not OpenSSH requirements.

## Quick Copy-Paste Summary / Deliverable

### Step 1 -- Generate an Ed25519 key pair

```bash
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519 -C "deploy@bastion.example.com"
```

`ssh-keygen(1)` (OpenBSD-current man page, accessed 2026-12-17) documents `-t` as: "Specifies the type of key to create. The possible values are 'ecdsa' (the default), 'ecdsa-sk', 'ecdsa384-sk', 'ed25519', 'ed25519-sk', 'mldsa44-ed25519', 'mldsa87-p384', or 'rsa'." Because the documented default is `ecdsa`, pass `-t ed25519` explicitly instead of relying on the default. The `-C` comment is optional (practical SSH convention).

### Step 2 -- `~/.ssh/config` host blocks (bastion + app-box via ProxyJump)

```
Host bastion
    HostName bastion.example.com
    User deploy
    IdentityFile ~/.ssh/id_ed25519
    IdentitiesOnly yes
    ServerAliveInterval 15

Host app-box
    HostName 203.0.113.20
    User deploy
    IdentityFile ~/.ssh/id_ed25519
    IdentitiesOnly yes
    ProxyJump bastion
    ServerAliveInterval 15
```

One command then reaches the app box through the bastion: `ssh app-box`.

Spelling note: the OpenBSD man page documents this keyword as `Hostname` -- "Specifies the real host name to log into. This can be used to specify nicknames or abbreviations for hosts." OpenSSH matches config keywords case-insensitively, so the `HostName` spelling above works too.

### Step 3 -- Port-forwarding snippets

```bash
ssh -N -L 8443:app.example.com:443 bastion                 # local TCP forward
ssh -N -D 1080 bastion                                      # dynamic SOCKS proxy
ssh -J deploy@bastion.example.com deploy@app.example.com   # one-shot jump, no config needed
```

## Directive Reference Table

All rows condensed from `ssh_config(5)` at https://man.openbsd.org/ssh_config (accessed 2026-12-17):

| Directive | Documented behavior | Documented default |
|-----------|---------------------|--------------------|
| `Host` | "Restricts the following declarations (up to the next Host or Match keyword) to be only for those hosts that match one of the patterns given after the keyword." | none (block scope) |
| `HostName` (man page: `Hostname`) | "Specifies the real host name to log into." | "the name given on the command line" |
| `User` | "Specifies the user to log in as. This can be useful when a different user name is used on different machines." | current local user |
| `IdentityFile` | "Specifies a file from which the user's ECDSA, authenticator-hosted ECDSA, Ed25519, authenticator-hosted Ed25519 or RSA authentication identity is read." | the standard `~/.ssh/id_*` files: id_rsa, id_ecdsa, id_ecdsa384_sk, id_ecdsa_sk, id_ed25519, id_ed25519_sk, id_mldsa44_ed25519 and id_mldsa87_p384 |
| `IdentitiesOnly` | "Specifies that ssh(1) should only use the configured authentication identity and certificate files ... even if ssh-agent(1) or a PKCS11Provider or SecurityKeyProvider offers more identities. ... This option is intended for situations where ssh-agent offers many different identities." | no |
| `ProxyJump` | "Specifies one or more jump proxies as either [user@]host[:port] or an ssh URI. Multiple proxies may be separated by comma characters and will be visited sequentially." | unset |
| `ServerAliveInterval` | "Sets a timeout interval in seconds after which if no data has been received from the server, ssh(1) will send a message through the encrypted channel to request a response from the server." | 0 (messages not sent) |
| `ServerAliveCountMax` | "Sets the number of server alive messages ... which may be sent without ssh(1) receiving any messages back from the server. If this threshold is reached while server alive messages are being sent, ssh will disconnect from the server, terminating the session." | 3 |
| `ForwardAgent` | "Specifies whether the connection to the authentication agent (if any) will be forwarded to the remote machine." | no |

## Exact Configuration / Step-by-Step Walkthrough

**1. Keys.** `ssh-keygen(1)` lists the default identity files as `~/.ssh/id_ecdsa`, `~/.ssh/id_ecdsa384_sk`, `~/.ssh/id_ecdsa_sk`, `~/.ssh/id_ed25519`, `~/.ssh/id_ed25519_sk`, `~/.ssh/id_mldsa44_ed25519`, `~/.ssh/id_mldsa87_p384` or `~/.ssh/id_rsa`. Generating with `-t ed25519 -f ~/.ssh/id_ed25519` puts your key exactly where the documented default list expects it, so `IdentityFile ~/.ssh/id_ed25519` is explicit rather than assumed (practical SSH convention).

**2. Host blocks.** `Host` "Restricts the following declarations (up to the next Host or Match keyword) to be only for those hosts that match one of the patterns given after the keyword." That is why the `bastion` block above only applies when you type `ssh bastion` (or when `app-box` references it through `ProxyJump bastion`). `User` "Specifies the user to log in as" -- set it once per host instead of retyping `deploy@` every time.

**3. Keepalives.** `ServerAliveInterval` defaults to 0, "indicating that these messages will not be sent to the server". `ServerAliveCountMax` defaults to 3. The man page gives its own worked example: "If, for example, ServerAliveInterval (see below) is set to 15 and ServerAliveCountMax is left at the default, if the server becomes unresponsive, ssh will disconnect after approximately 45 seconds." It also notes the mechanism is "sent through the encrypted channel and therefore will not be spoofable", unlike TCP keepalives.

**4. Forwarding.** From `ssh(1)`:

- `-L [bind_address:]port:host:hostport` -- "Specifies that connections to the given TCP port or Unix socket on the local (client) host are to be forwarded to the given host and port, or Unix socket, on the remote side."
- `-D [bind_address:]port` -- "Specifies a local 'dynamic' application-level port forwarding. ... Whenever a connection is made to this port, the connection is forwarded over the secure channel, and the application protocol is then used to determine where to connect to from the remote machine. Currently the SOCKS4 and SOCKS5 protocols are supported, and ssh will act as a SOCKS server."
- `-N` -- "Do not execute a remote command. This is useful for just forwarding ports."
- `-J destination` -- "Connect to the target host by first making an ssh connection to the jump host described by destination and then establishing a TCP forwarding to the ultimate destination from there. Multiple jump hops may be specified separated by comma characters."

**5. ProxyJump vs ProxyCommand.** The man page warns: "this option will compete with the ProxyCommand option - whichever is specified first will prevent later instances of the other from taking effect." Pick one per host block; mixing them in the same block is a silent footgun.

**6. Agent forwarding, done carefully.** `ForwardAgent` defaults to no. The man page's caution: "Agent forwarding should be enabled with caution. Users with the ability to bypass file permissions on the remote host (for the agent's Unix-domain socket) can access the local agent through the forwarded connection. An attacker cannot obtain key material from the agent, however they can perform operations on the keys that enable them to authenticate using the identities loaded into the agent." Practical SSH convention: prefer `ProxyJump` for reaching internal hosts, and reserve `ForwardAgent yes` for cases where you must run `ssh` again FROM the jump host.

**7. Permissions (a documented OpenSSH requirement).** `ssh_config(5)` states the user config file "must have strict permissions: read/write for the user, and not writable by others" because "of the potential for abuse", and `ssh(1)` repeats the same rule in its FILES section. The matching POSIX commands: `chmod 700 ~/.ssh`, `chmod 600 ~/.ssh/id_ed25519 ~/.ssh/config`. Too-permissive key or config files are the most common first-run friction (see the failure table below).

## Common Failure Modes & Practical Fixes

| Symptom | Practical fix | Source |
|---------|---------------|--------|
| `Too many authentication failures` before the password prompt | Add `IdentitiesOnly yes` plus an explicit `IdentityFile` so ssh stops trying every agent identity first | This guide |
| `Permissions 0644 for '~/.ssh/id_ed25519' are too open`, or key silently ignored | `chmod 600` the key and `chmod 700 ~/.ssh` | This guide |
| Session drops after every idle period behind NAT | Set `ServerAliveInterval 15` (documented default is 0, i.e. off): encrypted keepalives every 15 s keep idle NAT/firewall mappings alive, and if the server goes unresponsive ssh disconnects after roughly 45 seconds (15 s x default `ServerAliveCountMax` 3) instead of hanging indefinitely | This guide |
| `ProxyJump` seems ignored on a host that also sets `ProxyCommand` | Only one takes effect -- "whichever is specified first will prevent later instances of the other from taking effect"; keep one per block | This guide |
| Agent socket exposure on a shared jump host | Leave `ForwardAgent` at its documented default (no) and enable it per-host only when needed | This guide |

## Next Steps

Copy the Step 2 block into `~/.ssh/config`, swap in your own hostnames and user, and run `ssh app-box`. Then extend the pattern: add a third hop by listing both proxies comma-separated in `ProxyJump` (the man page documents sequential visiting), or point `-D` at a local port to turn the bastion into a SOCKS entry point.

## Sources

- ssh_config(5): https://man.openbsd.org/ssh_config (accessed 2026-12-17)
- ssh(1): https://man.openbsd.org/ssh.1 (accessed 2026-12-17)
- ssh-keygen(1): https://man.openbsd.org/ssh-keygen.1 (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
