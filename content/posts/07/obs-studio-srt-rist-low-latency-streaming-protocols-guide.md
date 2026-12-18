---
title: "OBS Studio SRT and RIST Streaming: URL Syntax, Modes, Latency and Buffer Tuning"
date: "2026-12-18"
lane: "07"
slug: "obs-studio-srt-rist-low-latency-streaming-protocols-guide"
author: "AllieCat Productions"
description: "OBS Studio SRT and RIST streaming explained: exact URL syntax, caller, listener and rendezvous modes, latency and buffer tuning, with official docs."
tags: ["obs-studio", "srt", "rist", "low-latency", "streaming", "video"]
draft: false
categories: ["Streaming & OBS"]
review_passes: 3
---

# OBS Studio SRT and RIST Streaming: URL Syntax, Modes, Latency and Buffer Tuning

OBS Studio speaks two low-latency streaming protocols through its Custom service: SRT (`srt://` URLs) and RIST (`rist://` URLs). Both are documented on the OBS Knowledge Base -- the SRT guide is dated 2022-01-14 and the RIST guide 2022-02-15 -- checked against the live Knowledge Base on 2026-12-18, alongside the FFmpeg protocols reference and the librist wiki that the guides link to for the full option lists. Placeholder addresses use the RFC 5737 TEST-NET blocks (192.0.2.x and 203.0.113.x); swap in your own encoder and ingest addresses.

## Quick Copy-Paste Summary

| Task | Syntax | Key knob |
|---|---|---|
| Play SRT via VLC Source | `srt://192.0.2.10:5000` | must be caller mode (the default) |
| Play SRT via Media Source | `srt://192.0.2.10:5000?mode=listener` | add `mode=listener` for caller-mode encoders; the IP is the local interface OBS listens on |
| Stream out over SRT | `srt://203.0.113.5:5000?latency=1000000` | latency in microseconds, default 120000 |
| Play RIST via VLC Source | `rist://203.0.113.20:5000?cname=OBS&bandwidth=5000` | Simple Profile only |
| Play RIST via Media Source | `rist://@127.0.0.1:5000?cname=OBS&bandwidth=5000` | Main Profile only; `@` marks the receiver's own address |
| Stream out over RIST | `rist://203.0.113.5:5000?cname=OBS&bandwidth=8000` | bandwidth = (video + audio) x 2, in kbps |

## Playing SRT in OBS Studio

One can use either a VLC Source or a Media Source.

VLC Source restriction: SRT must be in caller mode (this is the default) and not in listener mode. Add a Path/URL in the caller form:

```text
srt://192.0.2.10:5000
```

This implies the stream played in OBS must be sent from an IP in listener mode.

In a Media Source, uncheck "Local File" and enter the SRT URL for "Input". If the stream is received from a server in listener mode, the SRT connection will be in mode=caller -- the default, so the option can be omitted. If the stream is received straight from an encoder in caller mode, add `mode=listener` to the URL:

```text
srt://192.0.2.10:5000?mode=listener
```

In mode=listener, the IP in the URL is the local interface address that OBS listens on -- not the remote encoder's IP.

If you experience reconnection issues, some users report that the parameter `timeout=5000000` helped them:

```text
srt://192.0.2.10:5000?mode=listener&timeout=5000000
```

For "Input Format", enter `mpegts`.

## Streaming Out with SRT

Go to Settings > Stream. In the Service dropdown, select Custom. Enter the SRT URL in the form:

```text
srt://203.0.113.5:5000
```

OBS Studio will also accept any protocol relying on the MPEGTS container and supported by FFmpeg, so UDP, TCP, RTP and others work here too. Don't enter anything for the key -- it is not used.

OBS Studio accepts options in the syntax `srt://IP:port?option1=value1&option2=value2`. The full list of options is those supported by FFmpeg: [FFmpeg srt protocol](https://ffmpeg.org/ffmpeg-protocols.html#srt). Encryption parameters -- the HaiCrypt `passphrase` and the `pbkeylen` key length -- are part of that same FFmpeg option list; this guide defers their full details to the FFmpeg docs.

The most important option is `latency`, in microseconds. It has a default value of 120 ms = 120000 microseconds and should be at least 2.5 * (the round-trip time between encoder and ingest server, in ms). For a latency of 1 second:

```text
srt://203.0.113.5:5000?latency=1000000
```

Another equally required option is `mode`, which can be `caller`, `listener` or `rendezvous`:

- `caller` opens a client connection.
- `listener` starts a server to listen for incoming connections.
- `rendezvous` uses the Rendezvous connection mode, a bi-directional link where the first to initiate the handshake is considered the caller.

The default value is `caller` and usually need not be set for OBS Studio, since it will be in caller mode normally. A case where it is useful to set the mode to `listener` is when sending a stream to VLC: OBS Studio then acts as a server to VLC, which is the client. On the same machine (loopback), set OBS Studio to:

```text
OBS output: srt://127.0.0.1:5000?mode=listener
VLC input:  srt://127.0.0.1:5000
```

If VLC runs on a different machine on the LAN, use the OBS host's LAN IP in both URLs instead -- for example OBS output `srt://192.0.2.50:5000?mode=listener` and VLC input `srt://192.0.2.50:5000`.

## Playing RIST in OBS Studio

One can use either a VLC Source or a Media Source, with one profile restriction each:

- VLC Source: RIST will only work for receiving Simple Profile.
- Media Source: RIST will only work for receiving Main Profile.

In a VLC Source, add a Path/URL in the format:

```text
rist://203.0.113.20:5000?cname=OBS&bandwidth=5000
```

Here `cname` is whatever name you want -- it just serves for logging and could be omitted -- and `bandwidth` is the maximum bandwidth you expect in kbps. This matters for the resending of lost packets, because the protocol will not go above that limit. Make sure the sender uses Simple Profile.

In a Media Source, uncheck "Local File" and enter the rist URL for "Input" in the same format. If the IP is that of the machine running OBS, use this syntax -- on the receiver side an `@` sign goes in front of the destination address, because it is the receiver/host's own address:

```text
rist://@127.0.0.1:5000?cname=OBS&bandwidth=5000
```

For "Input Format", enter `mpegts`.

## Streaming Out with RIST

Go to Settings > Stream. In the Service dropdown, select Custom. Enter the RIST URL in the form:

```text
rist://203.0.113.5:5000?cname=OBS&bandwidth=8000
```

Don't enter anything for the key -- it is not used.

OBS Studio accepts options in the syntax `rist://IP:port?option1=value1&option2=value2`. The full list of options is listed in the librist wiki: [librist URL syntax and examples](https://code.videolan.org/rist/librist/-/wikis/3.-rist-URL-Syntax-and-Examples).

The most important options are `bandwidth`, `buffer` and `session-timeout`:

- `bandwidth`: set the total bandwidth (video + audio) x 2 in kbps. This allows recovery of up to 50% packet loss. Example: a stream with 4000 kbps of video and audio combined gets `bandwidth=8000`. The librist wiki defaults it to 100000 kbps and calls it the retransmission budget for the link -- a recovery budget, not a rate limit.
- `buffer`: in milliseconds; the librist wiki defaults it to 1000. The buffer size will work best at four to seven times the ping time.
- `session-timeout`: in milliseconds; the librist wiki defaults it to 2000. It is the silence after which the peer is declared dead and has to handshake again.

## SRT vs RIST at a Glance

| Aspect | SRT | RIST |
|---|---|---|
| URL scheme | `srt://` | `rist://` |
| Mode / profile model | caller, listener, rendezvous | Simple Profile for VLC Source, Main Profile for Media Source |
| Headline tuning knob | `latency` in microseconds (default 120000) | `bandwidth` in kbps (video + audio doubled), `buffer` at 4-7x ping time |
| Reconnection aid | `timeout=5000000` (user-reported) | lost-packet resending up to the bandwidth limit |
| Full option list | FFmpeg srt protocols page | librist URL syntax wiki |
| Container | MPEGTS; Input Format `mpegts` | MPEGTS; Input Format `mpegts` |
| Stream key field | not used | not used |

## Sources

- [SRT Protocol Streaming Guide](https://obsproject.com/kb/srt-protocol-streaming-guide) -- accessed 2026-12-18
- [RIST Protocol Streaming Guide](https://obsproject.com/kb/rist-protocol-streaming-guide) -- accessed 2026-12-18
- [FFmpeg srt protocol](https://ffmpeg.org/ffmpeg-protocols.html#srt) -- accessed 2026-12-18
- [librist URL syntax and examples](https://code.videolan.org/rist/librist/-/wikis/3.-rist-URL-Syntax-and-Examples) -- accessed 2026-12-18

*Published by AllieCat Productions (online digital publishing & tools).*
