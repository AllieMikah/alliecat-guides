---
title: "OBS Studio Recording Output, Hardware Encoders & Overload Troubleshooting Guide"
date: "2026-12-17"
lane: "07"
slug: "obs-studio-recording-encoder-presets-overload-troubleshooting-guide"
author: "AllieCat Productions"
description: "Set up OBS Studio recording output, encoder presets, and hardware encoders, then fix Encoding overloaded! errors with a practical checklist."
tags: ["obs-studio", "recording", "nvenc", "x264", "encoding", "troubleshooting", "streaming-setup", "video"]
draft: false
categories: ["Streaming & OBS"]
review_passes: 3
---

# OBS Studio Recording Output, Hardware Encoders & Overload Troubleshooting Guide

OBS Studio records locally with the same Output settings you use for streaming, but recording brings its own failure modes: files corrupted after a crash, "Encoding overloaded!" messages when the GPU is busy, and formats that are awkward to edit. This guide walks the official OBS Knowledge Base settings in order, then triages the common recording and overload problems. Quotes below come from the four official obsproject.com Knowledge Base pages listed at the bottom, accessed 2026-12-17.

## Quick Copy-Paste Summary / Deliverable

Pre-flight recording checklist (do these before you hit Record):

1. Settings > Output > Recording Path: pick a drive with real free space. The Lossless preset runs "around 7 GB of data per minute of video" according to the presets guide.
2. Recording Format: MKV. The standard recording output guide recommends it "in case of unforeseen issues arising, since MKV will not corrupt the whole file if there is no graceful stoppage of recording."
3. Recording Quality / encoder preset: pick Same as stream, High Quality, Indistinguishable, or Lossless (defined in the walkthrough below). Note that recordings cannot be paused on "Same as stream".
4. Encoder: pick a hardware encoder when you have one (NVENC / AMD AMF / Intel Quick Sync) for minimal performance impact; x264 is the included software encoder.
5. If you see "encoding overloaded" messages while gaming: run OBS as administrator (Windows), cap the game framerate to your monitor's refresh rate, and drop Output Resolution or Frame Rate under Settings > Video.

Copy-paste starting point (adjust to your hardware):

```text
Recording Format:   MKV
Recording Quality:  High Quality
Encoder:            NVIDIA NVENC (GeForce 750 Ti / 900-series or newer)
Output Resolution:  same as canvas (lower it only if GPU-bound)
Output FPS:         60 (drop to 30 if overloaded)
```

## Exact Configuration / Step-by-Step Walkthrough

### Step 1 - Recording path and file naming

"Recording Path is where your recordings will go on your computer. If you'd prefer the file names to not have spaces in them, then you can tick off the Generate File Name without Space checkbox." Under Advanced, "By default it will name your recordings by Year, Month (in numbers) and Date, and then show the time with hours:minutes:seconds."

### Step 2 - Recording format: MKV, then remux to MP4

"Recording Format is the file format that your recording will be output in. MKV is recommended in case of unforeseen issues arising, since MKV will not corrupt the whole file if there is no graceful stoppage of recording."

To convert afterwards: "If you record in a file format that is not mp4 and want to convert it to mp4 for easy use in the video editing software of your choice or to make it easier to upload to social media, OBS has that built in for you. If you click on File then select Remux Recordings and press the ... button to select which video(es) you'd like to remux. After that hit the Remux button and OBS will convert your videos for you, once completed it'll provide a prompt saying so." You can also "select Automatically remux to mp4 if you know you'll always need your videos remuxed. If selected OBS will remux your video as soon as you stop recording".

Practical convention (not KB-page text): newer OBS builds also offer a hybrid MP4 recording format that writes MP4-compatible data incrementally so the file survives an ungraceful stop. The MKV-plus-remux advice above is what the KB pages document; hybrid MP4 is the newer app-level alternative.

### Step 3 - Encoder and quality presets

"Encoder will let you select the encoder type you'd like to use - like the aforementioned Recording Quality open, anything that is not Same as stream will take extra resources. If you select a separate encoder option, then you'll be able to set its settings, such as bitrate, quality presets and keyframe interval. You're also able to rescale the output to have a different resolution, but maintained aspect ratio, relative to your canvas size in OBS."

The presets guide defines four recording presets ("OBS Studio comes with encoder presets to make recording videos in high-quality simple" [sic]):

| Preset | What the KB says |
| --- | --- |
| Same as stream | "This preset uses the same settings as the streaming video encoder. This lets you record exactly the same quality as your stream." Recordings cannot be paused with this preset. |
| High Quality | "This preset produces a high quality video with a medium file size." |
| Indistinguishable | "This preset provides a higher quality video at the cost of larger file sizes and a potential performance impact on older or weaker hardware, depending on the choice of encoder." |
| Lossless | "This preset produces tremendously large file sizes, around 7 GB of data per minute of video, in lossless quality. This also uses the CPU encoder." |

### Step 4 - Hardware encoding vs software x264

"Hardware encoders, as opposed to the included x264 software encoder, are generally recommended for best performance as they take the workload off the CPU and to a specialised component in the GPU that can perform video encoding more efficiently. Modern hardware encoders provide very good quality video with minimal performance impact. However, earlier generation hardware encoders provide a lower-quality image. They offer minimal performance impact in exchange for a reduction in quality at the same bitrates as software encoding using the default preset of veryfast. As such, they can be a last resort if software encoding is not possible such as due to performance constraints."

| Encoder | Runs on | Compatibility floor (verbatim) | Notes |
| --- | --- | --- | --- |
| NVIDIA NVENC | Dedicated NVIDIA GPU, Windows and Linux | "You will need a GeForce 750 Ti, 900-series (Maxwell), or higher." | "For best results, use a GPU with 6th generation NVENC (Turing). This includes the GTX 1650 rev 2 and higher." Keep drivers current. |
| AMD AMF | Dedicated AMD GPU, Windows and Linux | "Please read the AMF plugin documentation for compatible GPUs." | "Make sure you have the latest drivers." |
| Intel Quick Sync (QSV) | Intel iGPU with Intel HD Graphics | "You will need an Intel HD Graphics GPU on Intel Core-i-CPU 2xxx (Sandy Bridge) or newer." | "Due to low quality of early iterations of QSV, Intel Core-i-CPU 4xxx (Haswell) or newer is recommended." Use the primary adapter's encoder. |
| Apple VideoToolbox | Apple Silicon and Intel Macs | Supported on Apple Silicon and Intel Macs. | Apple Silicon: recording to H.264, HEVC, and Apple ProRes. Intel Macs: streaming requires x264 because of "lack of support for Constant Bit Rates required by most streaming services"; recording is H.264. |

Scope note: the generation guidance above quotes OBS's hardware-encoding KB page, which dates from 2022; NVIDIA's current NVENC support matrix also lists 7th-generation (Ampere, RTX 30-series), 8th-generation (Ada Lovelace, RTX 40-series), and 9th-generation (Blackwell, RTX 50-series) NVENC on newer GeForce GPUs.

Suggested bit rates for recording on Intel Macs (verbatim from the hardware encoding guide): 1280x720 @ 30fps: 3000 Kb/s; 1280x720 @ 60fps: 6000 Kb/s; 1920x1080 @ 30fps: 8000 Kb/s; 1920x1080 @ 60fps: 16000 Kb/s.

### Step 5 - Rate control for local recording (practical convention)

The KB pages above document bitrate and quality presets as encoder settings but do not name rate-control modes, so this part is app-level convention. In OBS's encoder settings UI, x264 exposes CRF (constant ratefactor) and NVENC exposes CQP (Constant QP) alongside its variable-bitrate options (CBR, VBR, and CQVBR). For local recording, constant-quality modes (CQP/CRF) are the usual choice: file size floats with scene complexity while quality stays targeted. CBR pins the bitrate to a ceiling and is mainly for streaming where a fixed bandwidth matters.

| Rate control | Where it shows up | Behavior | Local-recording use |
| --- | --- | --- | --- |
| CQP / CRF (constant quality) | x264 (CRF); NVENC (CQP) | Quality targeted, bitrate floats with complexity | Default choice for recordings |
| CBR (constant bitrate) | Streaming encoders | Bitrate pinned to a ceiling | Fixed-bandwidth streams; recordings only when a platform demands it |

Practical convention (OBS encoder UI): when the GPU is the bottleneck, NVENC's Look-ahead and Psycho Visual Tuning are extra workloads you can disable to lighten the encoding pass -- OBS describes both as costing increased GPU utilization, which is exactly why turning them off relieves a GPU bottleneck (in current OBS builds, Psycho Visual Tuning appears under the label Adaptive Quantization). The x264 preset ladder (quality-oriented slow presets down to performance-oriented veryfast) is the CPU-side equivalent knob, while modern OBS NVENC uses its own P1 (Fastest) through P7 (Slowest / Best Quality) preset scale, defaulting to P5 on fresh profiles.

## Common Recording & Overload Failure Modes

| Symptom / situation | What the KB says | Fix |
| --- | --- | --- |
| Game FPS fine but OBS stutters | "This is probably because you have either overloaded your GPU or you have a bottleneck between your GPU and the rest of your system." | Free up GPU resources for OBS with the fixes below. |
| "encoding overloaded" messages, choppy/laggy output | "you may need to take some steps to leave some resources free for OBS Studio to use." | Run OBS as administrator (Windows); check Task Manager (Windows) / Activity Monitor (macOS) for other GPU-heavy programs. |
| Game runs uncapped, stealing GPU time | "if you're asking your GPU to work at full throttle to make your game work, you are leaving very little GPU processing power for OBS Studio." | "Limit (cap) the game's framerate to match your monitor's refresh rate" or enable V-Sync; if still failing, limit the game to match OBS's framerate. |
| Maxed game settings, unstable FPS | "If you turn down the game's graphics settings, the game needs to use less GPU resources." | Reduce in-game settings and re-test stability. |
| SLI/CrossFire or multi-GPU laptop | Multi-adapter Compatibility only matters "If you're running graphics cards in SLI/CrossFire, or if you have a laptop with multiple graphics cards." | Un-check "Multi-adapter Compatibility" in the game capture source properties in all other cases. |
| Windows pulling resources behind the scenes | Game Mode prioritizes the game; Game DVR "uses additional system resources". | Disable Game Mode on Windows 10 versions older than 1809; disable Game DVR when using OBS. |
| Encoder load still too high | "Reducing the resolution of OBS will reduce the amount of GPU resources needed." | Reduce Output Resolution ("This can be beneficial in terms of reducing the load on the encoder."); "If 60 fps is not working for you, try dropping it to 30". |
| Canvas resolution itself is the bottleneck | Reducing Base (Canvas) Resolution "complicates the process of all capture, as well as managing assets." | Only "if you're absolutely starved for GPU resources": new Scene Collection, lower Base (Canvas) Resolution, then reposition sources. |
| Recording corrupted after a crash | MKV "will not corrupt the whole file if there is no graceful stoppage of recording." | Record to MKV; remux to MP4 via File > Remux Recordings afterwards. |
| Cannot pause a recording | "recordings cannot be paused if the recording quality is set to 'Same as stream'." | Choose a different quality preset if pausing matters. |
| Complex scenes eating resources | "Every source requires some amount of resources to be shown in the scene." | Limit expensive sources, use lower-resolution media/capture sources, disable heavy filters, and apply filters to the smallest possible sources. |

## Sources

- Encoding Performance Troubleshooting - https://obsproject.com/kb/encoding-performance-troubleshooting (accessed 2026-12-17)
- Hardware Encoding - https://obsproject.com/kb/hardware-encoding (accessed 2026-12-17)
- Recording Encoder Presets Guide - https://obsproject.com/kb/recording-encoder-presets-guide (accessed 2026-12-17)
- Standard Recording Output Guide - https://obsproject.com/kb/standard-recording-output-guide (accessed 2026-12-17)
- NVIDIA Video Encode & Decode Support Matrix - https://developer.nvidia.com/video-encode-decode-support-matrix (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
