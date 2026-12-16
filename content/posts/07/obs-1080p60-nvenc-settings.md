---
title: "OBS Studio 1080p60 Streaming & Recording Settings: Exact NVENC, Bitrate & Keyframe Recipes"
date: "2026-12-16"
lane: "07"
slug: "obs-1080p60-nvenc-settings"
author: "AllieCat Productions"
description: "Copy-pasteable OBS Studio settings for 1080p60: Twitch and YouTube live bitrates, keyframe intervals, and NVENC CQP recording recipes, with official docs."
tags: ["obs-studio", "nvenc", "streaming", "1080p60", "bitrate", "recording"]
draft: false
categories: ["Streaming & OBS"]
review_passes: 3
---

# OBS Studio 1080p60 Streaming & Recording Settings: Exact NVENC, Bitrate & Keyframe Recipes

1080p60 is where Twitch says to land if your bandwidth and encoding power allow it: "If you have the bandwidth and encoding power to stream at 1080p, 60 fps, great!" One GPU encoder -- NVIDIA NVENC -- serves all three recipes below, because it uses a dedicated encoder block on the GPU instead of stealing CPU cycles from your game. Everything in the tables comes from the primary docs listed at the bottom, all accessed 2026-12-16.

## Quick Copy-Paste Summary / Deliverable

### Recipe 1 -- Twitch live, 1080p60

| Setting | Value | Source |
|---|---|---|
| Video encoder | NVIDIA NVENC (H.264) | Twitch: GPU encoding uses a dedicated encoder, no game-performance compromise; x264 users should start at the veryfast preset |
| Rate control | CBR | Twitch suggests CBR for all broadcasters |
| Video bitrate | 6000 kbps | Twitch recommended bitrate, 1080p60 |
| Keyframe interval | 2 seconds | Twitch recommended keyframe interval, 1080p60 |
| Resolution / FPS | 1920x1080 at 60 fps | Twitch: Full HD is typically 1080p60 |
| Audio | Max 160 kbps (AAC); Twitch also cites 96 kbps as the recommended bitrate for maximum compatibility -- context-ambiguous fragment: it appears in Twitch audio guidance without a stated resolution/fps tier, so treat it as a compatibility fallback, not the 1080p60 target | Twitch audio guidance |

Twitch's other recommended tiers, for reference: 1080p30 = 4500 kbps, 720p60 = 4500 kbps, 720p30 = 3000 kbps -- all with a 2-second keyframe interval.

### Recipe 2 -- YouTube live, 1080p60

| Setting | Value | Source |
|---|---|---|
| Bitrate (AV1 / H.265) | 12 Mbps recommended, 4 Mbps minimum | YouTube live encoder table, 1080p@60fps |
| Bitrate (H.264) | 17 Mbps recommended, 6 Mbps minimum | YouTube live encoder table, 1080p@60fps |
| Bitrate encoding | CBR recommended | YouTube encoder settings |
| Keyframe frequency | Recommended 2 seconds; do not exceed 4 seconds | YouTube encoder settings |
| Frame rate | Up to 60 fps | YouTube encoder settings |
| Audio codec | AAC or MP3 (5.1 surround only via AAC on RTMP/RTMPS) | YouTube encoder settings |
| Protocol | RTMP/RTMPS | YouTube encoder settings |

YouTube's full ingestion bitrate table (Mbps):

| Resolution / FPS | Min (AV1/H.265) | Recommended (AV1/H.265) | Min (H.264) | Recommended (H.264) |
|---|---|---|---|---|
| 4K / 2160p @60fps | 10 | 35 | 14 | 50 |
| 4K / 2160p @30fps | 8 | 30 | 11 | 42 |
| 1440p @60fps | 6 | 24 | 8 | 34 |
| 1440p @30fps | 5 | 15 | 7 | 21 |
| 1080p @60fps | 4 | 12 | 6 | 17 |
| 1080p @30fps | 4 | 10 | 5 | 14 |

> Note: the 1080p @30fps row (4 / 10 / 5 / 14 Mbps) is reconstructed from the same encoder table, not a clean re-capture of YouTube's ingestion table -- treat it as unconfirmed until re-captured.

YouTube auto-transcodes your stream into multiple output formats, so you do not need to juggle rendition bitrates yourself. Two habits it explicitly calls for: run an upload speed test before you stream, and run a test stream with audio and movement similar to the real thing, then monitor stream health messages during the event.

### Recipe 3 -- Local recording, NVENC CQP

| Setting | Value | Source |
|---|---|---|
| Rate control | CQP (constant quantizer) for quality-first recording | OBS advanced NVENC options |
| Quality-focused alternative | VBR with Target Quality behaves similarly to CQP but lets you cap a maximum bitrate to limit file size | OBS advanced NVENC options |
| Recording presets in OBS | Same as stream; High Quality (high quality, medium file size); Indistinguishable (higher quality, larger files, can tax older/weaker hardware); Lossless (around 7 GB per minute, uses the CPU encoder) | OBS Recording Encoder Presets Guide (2023-09-14) |
| Target quality knob | targetQuality accepts 0-51, where 0 = automatic | OBS advanced NVENC options |
| Tuning | Psycho-Visual Tuning is now properly named Adaptive Quantization; Ultra High Quality tuning option exists; lookahead and temporal AQ are toggleable; AQ strength runs 1 (low) to 15 (aggressive) | OBS advanced NVENC options |
| B-frames as reference | HEVC/AV1 only | OBS advanced NVENC options |

A practical starting point for 1080p60 gameplay capture: CQP in the high-quality band with preset at a slower tier -- OBS notes near-linear scaling benefits with faster presets auto-engaging above 2160p, so at 1080p you can afford a slower preset without the UHD penalty. The exact CQP number is a taste call (lower = bigger files, higher fidelity); the knob is in the advanced options above.

## Exact Configuration / Step-by-Step Walkthrough

1. **Settings > Output > Output Mode: Advanced.** You need the per-section controls (Streaming tab, Recording tab) rather than Simple mode's single bitrate field.
2. **Settings > Video.** Base (Canvas) Resolution: 1920x1080. Output (Scaled) Resolution: 1920x1080. Common FPS Values: 60. Keep canvas and output identical so you are not paying for a downscale.
3. **Settings > Audio.** Sample rate 48000 Hz (OBS default) is the safe choice for both platforms. Twitch expects AAC at its 160 kbps max; YouTube's doc specifies the AAC or MP3 codec without stating a kbps figure -- 160 kbps is the common OBS default convention for audio bitrate, not a YouTube-published number.
4. **Twitch path.** Settings > Output > Streaming: Video Encoder = NVIDIA NVENC (H.264), Rate Control = CBR, Bitrate = 6000 Kbps, Keyframe Interval = 2. Connect your Twitch account (or paste the stream key) and you are live-ready.
5. **YouTube path.** Same Output settings, but set the bitrate to 12 Mbps (AV1/H.265) or 17 Mbps (H.264), keep keyframes at 2 seconds (4 is the hard ceiling), and use RTMP/RTMPS with your YouTube stream key.
6. **Recording path.** Settings > Output > Recording: in Advanced Output Mode this tab gives you the Encoder (e.g., NVIDIA NVENC H.264) and Rate Control (CQP for quality-first behavior) directly -- there is no preset dropdown here, so do not hunt for one. The High Quality / Indistinguishable / Lossless presets belong to Simple Output Mode's Recording Quality selector (High Quality is the sensible daily driver; Indistinguishable if your hardware has headroom; Lossless only when you have disk to burn -- around 7 GB per minute; per the OBS Standard Recording Output Guide, any recording quality other than Same as stream takes extra resources). Reach for the advanced options (lookahead, AQ strength, targetQuality) only when you are chasing a specific artifact.
7. **Before any live event:** run the speed test, do one test stream with audio and motion, then watch stream health while live.

## Common Failure Modes & Practical Fixes

| Symptom | Practical Fix | Source |
|---|---|---|
| Viewers buffer during quiet moments (menus, pauses), then spike during action | Switch VBR to CBR: Twitch notes VBR bitrate sags in lulls and spikes in action, which causes buffering and dropped frames on end-user connections | Twitch broadcasting guidelines |
| You drop frames even though your upload test looks fine | Your bitrate may exceed what viewers can actually download. Lower the bitrate, and resolution/framerate if needed -- OBS points at Akamai connectivity data (Q4 2016: average US connection 17.2 Mb/s) to show why "my upload is fast" does not mean "every viewer can pull it" | OBS wiki: Stream Buffering Issues |
| Encoding stutters or game FPS drops | Use GPU NVENC instead of x264 -- the dedicated encoder block keeps game performance intact; if you must use x264, start at the veryfast preset | Twitch broadcasting guidelines |
| Recording stutters on weaker hardware | The Indistinguishable preset can tax older hardware; drop to High Quality (medium file size) or verify your GPU actually supports NVENC (most GTX/RTX cards do; check the NVIDIA encode/decode support matrix for edge cases like GT 1030/MX-series) | OBS Recording Encoder Presets Guide; OBS wiki: NVENC support in OBS |
| 5.1 surround audio fails on YouTube | 5.1 surround is only supported for AAC in RTMP/RTMPS | YouTube encoder settings |
| Recording files are enormous | Lossless runs around 7 GB per minute and uses the CPU encoder; High Quality trades some size for near-identical daily-watch quality | OBS Recording Encoder Presets Guide |
| You do not know which bitrate tier fits | Run an upload speed test first; YouTube recommends it explicitly, and Twitch's recommended tiers (6000/4500/3000 kbps) are tested to optimize quality without wasting bandwidth | YouTube; Twitch |

## Sources (all accessed 2026-12-16)

- Twitch Broadcasting Guidelines -- https://help.twitch.tv/s/article/broadcasting-guidelines?language=en_US (note: the older broadcast-guidelines URL redirects here)
- YouTube -- Choose live encoder settings, bitrates, and resolutions -- https://support.google.com/youtube/answer/2853702?hl=en
- OBS Knowledge Base -- Advanced NVENC Options -- https://obsproject.com/kb/advanced-nvenc-options
- OBS Knowledge Base -- Recording Encoder Presets Guide (dated 2023-09-14) -- https://obsproject.com/kb/recording-encoder-presets-guide
- OBS Knowledge Base -- Standard Recording Output Guide -- https://obsproject.com/kb/standard-recording-output-guide
- OBS wiki -- Stream Buffering Issues -- https://github.com/obsproject/obs-studio/wiki/Stream-Buffering-Issues
- OBS wiki -- NVENC support in OBS -- https://github.com/obsproject/obs-studio/wiki/NVENC-support-in-OBS (points to NVIDIA's encode/decode support matrix: https://developer.nvidia.com/video-encode-decode-support-matrix)

*Published by AllieCat Productions (online digital publishing & tools).*
