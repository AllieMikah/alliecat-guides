---
title: "OBS Studio Advanced Recording Guide: Formats, Rate Control & Hardware Encoding Trade-Offs"
date: "2026-12-17"
lane: "07"
slug: "obs-studio-advanced-recording-formats-rate-control-hardware-encoding-guide"
author: "AllieCat Productions"
description: "OBS Studio recording settings decoded: MKV vs MP4 containers, built-in remuxing, CQP/CRF rate control, and NVENC, QSV, AMF, VideoToolbox trade-offs."
tags: ["obs-studio", "recording", "nvenc", "rate-control", "video-encoding"]
draft: false
categories: ["Streaming & OBS"]
review_passes: 3
---

# OBS Studio Advanced Recording Guide: Formats, Rate Control & Hardware Encoding Trade-Offs

Every OBS recording stacks two decisions: which container the file lands in, and which encoder plus rate control fills it. The official knowledge base covers both sides across three pages -- container behavior and remuxing in the Standard Recording Output Guide, per-encoder baseline settings in the Advanced Recording Settings Guide, and the hardware-versus-software trade-offs in the Hardware Encoding guide. Below are copy-paste baselines, decision tables, and a troubleshooting table built strictly from those pages.

## Quick Copy-Paste Summary

The baseline table below gives one row per encoder exactly as the Advanced Recording Settings Guide lists them. All four encoders share keyframe interval 2 and a 16-23 quality range:

| Encoder | Rate Control | Quality Range | Keyframe Interval | Remaining Baseline Settings |
| --- | --- | --- | --- | --- |
| NVIDIA NVENC | Constant QP | 16-23 | 2 | Preset: P5, Tuning: High Quality, Multipass Mode: Two Passes (Quarter Resolution), Profile: High, Look-ahead: Off, Adaptive Quantization: On, B-frames: 2 |
| x264 | CRF | 16-23 | 2 | CPU Usage Preset: veryfast, Profile: High, Tune: (None) |
| AMD | CQP | 16-23 | 2 | Preset: Quality, Profile: High, Max B-frames: 0 |
| QuickSync | ICQ | 16-23 | 2 | Target Usage: TU4, Profile: High, Latency: normal, B-Frames: 3 |

The direction of the scale, quoted from the guide: "(Lower CQ level will result in higher quality and larger file sizes)". The same parenthetical repeats under each encoder with its own naming -- CQ level, CRF, ICQ Quality -- so pick the low end of 16-23 for maximum quality and the high end for smaller files.

Why quality-based baselines: "This guide provides baseline settings to effectively match the Simple output mode presets for each encoder. While Simple output mode is generally recommended for its ease of use, this guide is particularly useful for those situations where more precise adjustments are necessary beyond what Simple mode offers."

## Container Formats: MKV, MP4, and Automatic Remuxing

The Standard Recording Output Guide states the crash-safety rule directly: "Recording Format is the file format that your recording will be output in. MKV is recommended in case of unforeseen issues arising, since MKV will not corrupt the whole file if there is no graceful stoppage of recording."

Read plainly: if the recording stops abruptly -- crash, forced kill, power loss -- MKV keeps the file usable, while the MP4 path is the one the guide steers around for crash resilience.

Remuxing is built in: "If you record in a file format that is not mp4 and want to convert it to mp4 for easy use in the video editing software of your choice or to make it easier to upload to social media, OBS has that built in for you." Manual route: File > Remux Recordings, select the video(s), hit Remux, and OBS prompts when it completes. Automation route: "You can also select Automatically remux to mp4 if you know you'll always need your videos remuxed. If selected OBS will remux your video as soon as you stop recording"

Format decision table (two rows):

| Situation | Format choice | Why |
| --- | --- | --- |
| Recording for safety, editing later | MKV | Crash-resistant per the KB quote above |
| MP4 needed for an editor or upload | MKV plus remux (manual or automatic) | Built-in converter, completion prompt |

Practical convention (not a documented rule): the Recording Format dropdown in the OBS Studio interface also lists hybrid MP4 and fragmented MP4 variants. The KB pages above document MKV and MP4 behavior specifically, so treat those extra dropdown options as outside this guide's quoted scope.

## Rate Control Guidance

All four encoder baselines are quality-based, not bitrate-based: NVENC uses Constant QP, x264 uses CRF, AMD uses CQP, and QuickSync uses ICQ, each documented at the 16-23 range with keyframe interval 2. Two practical notes follow from that:

- Quality-based control spends bits where the scene needs them, which is why the KB baselines are quality-first for local files. Practical convention (not a documented rule): the pages document the ranges and intervals; the scene-adaptive behavior is the general property of quality-based rate control, not a quoted KB line.
- Constant bit rates belong to streaming services: the Hardware Encoding page notes that most streaming services require constant bit rates, which is why CBR shows up in streaming setups rather than in the local-recording baselines above.

Keyframe interval: the KB sets 2 uniformly across NVENC, x264, AMD, and QuickSync. No further keyframe guidance appears on these pages.

## Hardware Encoding: What Each Vendor Ships

The core trade-off, verbatim: "Hardware encoders, as opposed to the included x264 software encoder, are generally recommended for best performance as they take the workload off the CPU and to a specialised component in the GPU that can perform video encoding more efficiently. Modern hardware encoders provide very good quality video with minimal performance impact."

The caveat for older silicon: "However, earlier generation hardware encoders provide a lower-quality image. They offer minimal performance impact in exchange for a reduction in quality at the same bitrates as software encoding using the default preset of veryfast. As such, they can be a last resort if software encoding is not possible such as due to performance constraints."

Per-vendor compatibility, as documented:

- NVIDIA NVENC -- supported on Windows and Linux. "You will need a GeForce 750 Ti, 900-series (Maxwell), or higher." For best results use a GPU with 6th generation NVENC (Turing), which includes the GTX 1650 rev 2 and higher; the page notes that GTX 1650 rev 1 contains 5th generation NVENC. Keep drivers current.
- AMD AMF -- supported on Windows and Linux; the page points to the AMF plugin documentation for compatible GPUs and to a troubleshooting guide for AMF issues. Keep drivers current.
- Intel Quick Sync Video -- supported on Windows and Linux; needs Intel HD Graphics on Intel Core-i CPU 2xxx (Sandy Bridge) or newer, with Haswell (4xxx) or newer recommended because of the low quality of early QSV iterations. The page also says to use the primary graphics adapter's hardware encoder: with an NVIDIA or AMD GPU present, generally use NVENC or AMF rather than QuickSync.
- Apple VideoToolbox -- supported on Apple Silicon and Intel Macs. On Apple Silicon: streaming with H.264, recording to H.264, HEVC, and Apple ProRes. On Intel Macs: recording to H.264, but streaming requires x264.

Recording on Intel Macs, documented setup: set the Output Mode to Advanced in Settings > Output, switch to the Recording tab, set the Encoder to Apple VT H264 Hardware Encoder, and set the bit rate to match your video settings. Suggested bit rates from the page:

```text
1280x720 @ 30fps: 3000 Kb/s
1280x720 @ 60fps: 6000 Kb/s
1920x1080 @ 30fps: 8000 Kb/s
1920x1080 @ 60fps: 16000 Kb/s
```

## Decision Tables

Encoder selection by platform (eight rows):

| Platform / GPU | Encoder | Documented baseline |
| --- | --- | --- |
| NVIDIA GTX 1650 rev 2 or newer (Turing+) | NVENC | Constant QP 16-23, keyframe 2, Preset P5, High Quality tuning |
| NVIDIA GeForce 750 Ti / 900-series (Maxwell) or higher | NVENC | Same baseline; expect earlier-generation quality |
| AMD GPU per AMF plugin docs | AMF | CQP 16-23, keyframe 2, Quality preset, Max B-frames 0 |
| Intel Core-i 4xxx (Haswell) or newer | QuickSync | ICQ 16-23, TU4, keyframe 2 |
| Intel Core-i 2xxx/3xxx (Sandy/Ivy Bridge) | QuickSync | Works, but early iterations are lower quality |
| Apple Silicon Mac | VideoToolbox | Recording: H.264, HEVC, ProRes; streaming: H.264 |
| Intel Mac | VideoToolbox for recording | H.264 recording; use x264 for streaming |
| No usable hardware encoder | x264 | CRF 16-23, veryfast, keyframe 2 |

Hardware vs software fit (three rows):

| Situation | Fit |
| --- | --- |
| Modern GPU (NVENC Turing+, modern AMF/QSV) | Hardware encoder: offloads CPU, minimal performance impact |
| Older hardware encoder generation | Hardware as last resort if performance constraints rule out x264 |
| CPU-heavy box with strong CPU and no usable GPU encoder | x264 software encoding at CRF 16-23, veryfast |

## Common Failure Modes & Practical Fixes

Troubleshooting table (eight rows):

| Symptom | Fix | Basis |
| --- | --- | --- |
| Recording corrupt after crash or ungraceful stop | Record to MKV | MKV recommendation quote |
| Need MP4 for editing or upload | File > Remux Recordings, or enable Automatically remux to mp4 | Remux section |
| Recorded filenames contain spaces | Tick the Generate File Name without Space checkbox | Recording Path note |
| Recording steals resources from the stream | Choose Same as stream, or move to a hardware encoder | Encoder note plus hardware offload quote |
| Intel Mac cannot stream | Use x264 for streaming on Intel Macs | VideoToolbox note |
| QSV output looks soft | Use Haswell or newer and keep drivers current | QSV note |
| Multiple GPUs, encoder picked from the wrong adapter | Use the primary graphics adapter's hardware encoder | QSV note |
| Want maximum quality at any file size | Take the low end of the 16-23 quality range | Scale-direction quote |

## Sources

- [Advanced Recording Settings Guide](https://obsproject.com/kb/advanced-recording-settings-guide) (accessed 2026-12-17)
- [Standard Recording Output Guide](https://obsproject.com/kb/standard-recording-output-guide) (accessed 2026-12-17)
- [Hardware Encoding](https://obsproject.com/kb/hardware-encoding) (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
