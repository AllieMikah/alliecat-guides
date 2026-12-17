---
title: "WireGuard Home-Lab VPN Config Guide: Copy-Paste wg0.conf, Split vs Full Tunnel AllowedIPs & Key Hygiene"
date: "2026-12-16"
lane: "15"
slug: "wireguard-homelab-vpn-config-guide"
author: "AllieCat Productions"
description: "Copy-paste WireGuard home-lab VPN setup: server and client wg0.conf files, split vs full tunnel AllowedIPs, key hygiene, and common failure fixes."
tags: ["wireguard", "vpn", "homelab", "linux", "networking"]
draft: false
categories: ["Home-Lab Infrastructure"]
review_passes: 3
---

# WireGuard Home-Lab VPN Config Guide: Copy-Paste wg0.conf, Split vs Full Tunnel AllowedIPs & Key Hygiene

WireGuard is two config files and a pair of keys. This guide gives you a server
and a client you can paste straight into `/etc/wireguard`, shows the one line
that decides split vs full tunnel, and keeps every example in RFC 5737
documentation IP ranges. Those ranges (`198.51.100.0/24`, `192.0.2.0/24`,
`203.0.113.10`) are placeholders: replace them with your own private tunnel
subnet and your server's real public IP or hostname before you paste.

## Quick Copy-Paste Summary / Deliverable

You end up with: a server that accepts VPN connections on UDP 51820, a client
config, shared keys, and a clear view of what traffic rides the tunnel.

Generate keys first (official quickstart pattern):

```bash
umask 077
wg genkey | tee server-privatekey | wg pubkey > server-publickey
wg genpsk > shared-psk
wg genkey | tee client-privatekey | wg pubkey > client-publickey
```

Then paste the two configs below, put `wg-quick up wg0` on the server and
`wg-quick up wg0` on the client, and you have a working tunnel.

## Exact Configuration / Step-by-Step Walkthrough

### Server config: /etc/wireguard/wg0.conf

```ini
[Interface]
Address = 198.51.100.1/24
ListenPort = 51820
PrivateKey = <SERVER_PRIVATE_KEY>

[Peer]
# laptop
PublicKey = <CLIENT_PUBLIC_KEY>
PresharedKey = <PRESHARED_KEY>
AllowedIPs = 198.51.100.2/32
```

`Address` is the server's tunnel IP. Each `[Peer]` block is one client;
`AllowedIPs` here says which tunnel IP(s) that client may use. If the server
must also route traffic to other subnets behind it, enable kernel forwarding
(Linux convention: `net.ipv4.ip_forward=1`, plus a NAT/masquerade rule - this
is standard Linux practice, not a WireGuard requirement).

### Client config: /etc/wireguard/wg0.conf

```ini
[Interface]
Address = 198.51.100.2/24
DNS = 198.51.100.1
PrivateKey = <CLIENT_PRIVATE_KEY>

[Peer]
PublicKey = <SERVER_PUBLIC_KEY>
PresharedKey = <PRESHARED_KEY>
Endpoint = 203.0.113.10:51820
AllowedIPs = 0.0.0.0/0
PersistentKeepalive = 25
```

`DNS` is set on the client so resolution follows the tunnel; point it at a
resolver you run on the server (as above) or at any public resolver.

Add `, ::/0` to `AllowedIPs` only when both ends have IPv6 tunnel addresses
configured (e.g. from `2001:db8::/64` in docs); otherwise routing `::/0` into
an IPv4-only tunnel black-holes IPv6.

### Split tunnel vs full tunnel: the AllowedIPs choice

| Aspect | Full tunnel | Split tunnel |
|---|---|---|
| Client AllowedIPs | `0.0.0.0/0` (add `, ::/0` when both ends have IPv6 tunnel addresses) | specific subnets, e.g. `192.0.2.0/24, 198.51.100.0/24` |
| What rides the tunnel | all IPv4 traffic, plus IPv6 when the tunnel is dual-stack | only traffic matching those subnets |
| Typical use | public Wi-Fi, keeping all egress behind the home server | reaching a remote site while local internet stays direct |
| Watch out for | server bandwidth and routing | DNS still needs `[Interface] DNS` set so split traffic resolves cleanly |

### What the man pages document vs home-lab convention

Documented in wg(8) and wg-quick(8) (URLs and access date at the bottom):

- `[Interface]`: `Address`, `ListenPort`, `PrivateKey`, `DNS`, `MTU`, `Table`,
  `FwMark` (note on casing per `wg(8)`: the config-file field is `FwMark`,
  while `wg show` and `wg set` use lowercase `fwmark` as the CLI keyword),
  `PreUp`/`PostUp`/`PreDown`/`PostDown`, `SaveConfig`
- `[Peer]`: `PublicKey`, `PresharedKey`, `AllowedIPs`, `Endpoint`,
  `PersistentKeepalive` (a seconds interval, 1 to 65535, for keeping stateful
  firewall or NAT mappings valid)
- `wg` subcommands: `genkey`, `pubkey`, `genpsk`, `show`, `set`, `showconf`,
  `setconf`, `addconf`, `syncconf`, `help`

Practical home-lab conventions, not WireGuard requirements:

- Config file `/etc/wireguard/wg0.conf` matching the interface name you bring
  up (`wg-quick up wg0`)
- `PersistentKeepalive = 25` as a common NAT-keepalive choice (the 1-65535
  range is documented in `wg(8)`, which uses 25 as its example interval, not
  a mandatory setting)
- Key files kept owner-only, which the official quickstart does via `umask 077`

## Common Failure Modes & Practical Fixes

| Symptom | Likely cause | Fix | Source |
|---|---|---|---|
| Handshake never completes | wrong PublicKey or unreachable Endpoint | run `wg show` on both ends; open UDP 51820 on the server firewall | This guide |
| Client connects but gets no internet | server not forwarding, or client AllowedIPs too narrow | enable kernel forwarding (Linux convention); widen client `AllowedIPs` | This guide |
| Connection drops while idle behind NAT | stateful firewall/NAT mapping expired | set `PersistentKeepalive = 25` on the client peer | This guide |
| Split-tunnel client has no DNS | `[Interface] DNS` never set | set `DNS` in the client `[Interface]` block | This guide |
| wg-quick brings up nothing | config filename does not match interface name | name the file `wg0.conf` for `wg-quick up wg0` | This guide |
| Peers reject each other | private keys copied to the wrong machines | re-derive public keys with `wg pubkey < privatekey` and re-check | This guide |

## Sources (official WireGuard docs only)

- https://www.wireguard.com/quickstart/ - accessed 2026-12-16 (HTTP 200)
- https://git.zx2c4.com/wireguard-tools/about/src/man/wg.8 - accessed 2026-12-16 (HTTP 200)
- https://git.zx2c4.com/wireguard-tools/about/src/man/wg-quick.8 - accessed 2026-12-16 (HTTP 200)

*Published by AllieCat Productions (online digital publishing & tools).*
