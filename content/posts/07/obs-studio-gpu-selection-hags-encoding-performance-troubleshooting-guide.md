---
title: "OBS Studio GPU Selection, HAGS, and Encoding Performance Troubleshooting"
date: "2026-12-18"
lane: "07"
slug: "obs-studio-gpu-selection-hags-encoding-performance-troubleshooting-guide"
author: "AllieCat Productions"
description: "Fix OBS Studio GPU selection on multi-GPU laptops, disable HAGS, and clear encoding overload messages with Windows settings and OBS Studio tweaks."
tags: ["obs-studio", "gpu-selection", "hags", "hardware-encoding", "obs-recording", "troubleshooting"]
draft: false
categories: ["Streaming & OBS"]
review_passes: 3
---

# OBS Studio GPU Selection, HAGS, and Encoding Performance Troubleshooting

Three OBS Knowledge Base troubleshooting guides cover the most common ways OBS
Studio goes wrong on real Windows machines: running on the wrong GPU in a
multi-GPU laptop, Hardware-Accelerated GPU Scheduling (HAGS) interfering with
OBS and hardware encoders, and "encoding overloaded" messages. This guide pulls
the three pages together so you can work through them in order. The GPU
Selection Guide was last dated 2023-04-24, the HAGS page 2023-05-07, and the
Encoding Performance Troubleshooting page 2021-06-12.

## GPU Selection on Laptops and Multi-GPU Systems

Most modern laptops come with two GPUs: an integrated GPU (iGPU) for 2D
applications and your desktop, and a discrete/external GPU (either NVIDIA or
AMD) for 3D apps and games. OBS Studio can only run on one of these GPUs, but
your open applications and games could be running on either. If OBS Studio is
running on the integrated GPU, you will not be able to use Game Capture for
games running on the discrete GPU. If OBS is not running on the discrete GPU,
you might also run into performance issues -- and in rare cases, capturing a
game running on a different GPU than OBS can cause the game to crash. The page
notes this is not really an issue with OBS Studio but rather a design choice by
laptop manufacturers to save power.

Before starting, check your Windows version: open the Windows Settings App
(Start button, then the cogwheel icon), go to System, then About, and scroll
down to "Windows specification". This guide targets Windows 10 (1809 and up)
and Windows 11.

1. Close OBS Studio before you start. Open Windows Settings > System >
   Display, scroll to the bottom, and open Graphics.
2. Add OBS Studio to the list. Choose "Classic App"/"Desktop App", then click
   Browse and navigate to the executable:
   `C:\Program Files\obs-studio\bin\64bit\obs64.exe`
3. Choose a Mode, depending on which capture type you use:

| Capture type | Setting |
|---|---|
| Game Capture & Window Capture | High Performance |
| Display Capture | Power Saving |

The same guide also applies to specifying the GPU your games run on -- the page
uses Minecraft: Java Edition as the example.

## Windows Hardware-Accelerated GPU Scheduling (HAGS)

HAGS allows Windows to offload some work to the GPU, theoretically providing
increased performance in some scenarios. The OBS page points to Microsoft's
developer blog post on the topic for more details.

The caveat: HAGS may cause performance issues and failures with OBS and
hardware encoders. If you are having those issues, the recommendation is to
disable HAGS as a troubleshooting step.

How to disable it:

- Windows 10: go to Settings, then System, then Display, then Graphics
  Settings. Set "Hardware-accelerated GPU scheduling" to OFF, then reboot your
  computer.
- Windows 11: go to Settings, then System, then Display, then Graphics
  Settings, then Change default graphics settings. Set "Hardware-accelerated
  GPU scheduling" to OFF, then reboot your computer.

## Encoding Performance Troubleshooting

If your game framerate is fine but OBS can't keep up, you have probably either
overloaded your GPU or created a bottleneck between your GPU and the rest of
your system. OBS needs GPU time and resources because it has to composite and
render a scene, and GPUs are still way more efficient at this kind of task than
CPUs in the vast majority of cases. Preventing GPU overload mostly boils down
to preventing your GPU from doing more work than it has to.

Work through these solutions in order:

1. **Run OBS as Administrator (Windows only).** OBS Studio can ask Windows to
   reserve some GPU capacity for its use. In many cases, GPU overload issues
   are resolved simply by running OBS Studio as administrator: close OBS,
   right-click the shortcut, select "Run as administrator". Try that before
   anything else.
2. **Check for other programs using the GPU.** If another program is heavily
   using the GPU -- another game in the background, or a program doing GPU
   calculations -- consider closing it. Check Task Manager (Windows) or Activity
   Monitor (macOS). Don't close programs unless you are sure what they are for.
   If you capture two games simultaneously, reduce one or both games' graphical
   settings, or capture them separately.
3. **Limit the game framerate.** Limit (cap) the game's framerate to match your
   monitor's refresh rate -- most PC monitors run at 60 Hz; for a 144 Hz monitor,
   set it to match that number. Enable V-Sync in your game. If problems remain,
   try limiting the game to match your framerate in OBS Studio. Uncapped
   framerates above your refresh rate bring diminishing returns, since neither
   you nor OBS Studio will see them.
4. **Reduce the game's graphical settings.** If your game FPS or OBS FPS aren't
   stable together, your system can't handle maximum settings while running OBS
   at the same time. Turn down the graphical quality settings and watch how
   stability changes.
5. **Disable Game Capture Multi-Adapter Compatibility (Windows-only).** There
   aren't many situations where you actually want this enabled. You might need
   it with graphics cards in SLI/CrossFire or on a laptop with multiple graphics
   cards; in pretty much all other cases, disable it: open the game capture
   source's properties and un-check "Multi-adapter Compatibility".
6. **Disable Windows Gaming Features (Windows-only).** Game Mode prioritizes
   system resources like the CPU and GPU to favor the game, which can negatively
   impact OBS Studio. On recent versions of Windows 10, Game Mode can be left
   on; on versions older than 1809, disable it in the Windows Settings app in
   the Gaming section. Game DVR is a related feature that records game footage
   in the background like OBS's Replay Buffer, but it uses additional system
   resources, so disable it when using OBS Studio.
7. **Reduce output settings.** All of these settings can be modified in OBS Settings > Video:
   - Reduce the Output Resolution -- this reduces the load on the encoder.
   - Reduce the Frame Rate -- fewer frames means less work for rendering and
     encoding. If 60 fps is not working, try dropping to 30.
   - Reduce the Base (Canvas) Resolution -- not generally recommended, because
     it complicates capture and asset management; only do this if you are
     absolutely starved for GPU resources. To do it safely: create a new Scene
     Collection and switch to it, change the Base (Canvas) Resolution in
     Settings > Video, then adjust your Sources' positioning and sizing.
8. **Build simpler scenes.** Every source requires some resources, and most
   sources cost something even when not visible. Limit your sources: use lower
   resolutions in Video Capture Sources or media files (you do not need to
   display 4K video if you are not recording/streaming in 4K). Reduce filters:
   some filters are pretty resource hungry; disable some, apply filters to the
   smallest possible sources rather than entire scenes, and deactivate sources
   with lots of filters when not needed. Reduce Browser Sources: they can be
   very resource intensive, so use fewer of them, size them to the minimum
   required, and prefer an Image Source for static assets or a Media Source/VLC
   Source for video and audio. Keep Scene Collections small and focused -- split
   them up if OBS performance is not as snappy as it was when you started.

## Sources

- [GPU Selection Guide - OBS Knowledge Base](https://obsproject.com/kb/gpu-selection-guide) (accessed 2026-12-18)
- [Hardware-Accelerated GPU Scheduling (HAGS) - OBS Knowledge Base](https://obsproject.com/kb/hags) (accessed 2026-12-18)
- [Encoding Performance Troubleshooting - OBS Knowledge Base](https://obsproject.com/kb/encoding-performance-troubleshooting) (accessed 2026-12-18)

*Published by AllieCat Productions (online digital publishing & tools).*
