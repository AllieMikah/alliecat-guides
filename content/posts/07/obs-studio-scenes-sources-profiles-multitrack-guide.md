---
title: "OBS Studio Scene Collections, Profiles & Multi-Track Recording Guide: Clean Setup & Zero-Breakage Backups"
date: "2026-12-17"
lane: "07"
slug: "obs-studio-scenes-sources-profiles-multitrack-guide"
author: "AllieCat Productions"
description: "OBS Studio guide: Profiles vs Scene Collections, multi-track audio routing, pre-update export checklist, and failure-mode fixes for a clean setup."
tags: ["obs-studio", "streaming", "recording", "profiles", "scene-collections", "multi-track-audio", "video-editing"]
draft: false
categories: ["Streaming & OBS"]
review_passes: 3
---

# OBS Studio Scene Collections, Profiles & Multi-Track Recording Guide: Clean Setup & Zero-Breakage Backups

OBS Studio splits your setup into two separate layers -- Profiles and Scene Collections -- and then gives you a multi-track audio system that decides what your editor gets to work with. Get the split right and an OBS update or a new stream format stops being a breakage event. This guide separates the documented OBS mechanics from the practical creator conventions layered on top of them, and ends with a failure-mode table you can use the first time a recording comes back silent or a scene doubles your mic.

All option names and behaviors below come from the official OBS Studio Knowledge Base (all URLs live-checked with HTTP 200 on 2026-12-17):

- OBS Studio Overview Guide: https://obsproject.com/kb/obs-studio-overview
- Profiles: https://obsproject.com/kb/profiles
- Scene Collections: https://obsproject.com/kb/scene-collections
- Sources Guide: https://obsproject.com/kb/sources-guide
- Multiple Audio Track Recording Guide: https://obsproject.com/kb/multiple-audio-track-recording-guide
- Audio & Video Formats Guide: https://obsproject.com/kb/audio-video-formats-guide
- Hybrid MP4 & Hybrid MOV Formats: https://obsproject.com/kb/hybrid-mp4

## Quick Copy-Paste Summary / Deliverable

### Profile vs Scene Collection Architecture Table (copy-paste)

| Layer | What it holds (documented) | Where you manage it (documented) | Backup path (documented) |
|---|---|---|---|
| Profile | Most of your OBS Studio settings, primarily related to outputs -- encoder, output mode, stream service/server/key, recording settings | Profile menu at the top of the window: New, Duplicate, Rename, Remove, Import/Export | Import/Export writes the current Profile's settings to a JSON file you can use as a backup or on another OBS installation |
| Scene Collection | All Scenes and Sources added to it, plus Global Audio Sources from Settings -> Audio | Scene Collections flow; Import also migrates existing OBS Classic, XSplit Broadcaster, or Streamlabs Desktop scenes and automatically adjusts collections created on other operating systems | Scene Collections do not store output settings -- those stay in the Profile layer; keep a copy of the collection before changing OBS versions (practical convention, not an OBS requirement) |

The KB's own examples for using Profiles: one Profile for streaming to Twitch and another for YouTube, one for 1080p output and another for 4K, and one high-bitrate/high-resolution Profile for home plus a lower-settings Profile for mobile streaming. For Scene Collections the KB lists: reducing the number of scenes in your list, different collections for different streams (a podcast vs a personal game stream), and a collection with no streaming overlays for recording only.

Practical OBS workflow convention, not an OBS requirement: name your Profiles after the destination or quality target ("Twitch-1080p60", "YouTube-4K", "Mobile-Low"), and name Scene Collections after the format ("Main Gameplay", "Podcast", "Recording-Only"). The names are yours; the documented split is what keeps them from colliding.

### 4-Track Audio Routing Matrix (copy-paste)

Documented flow from the Multiple Audio Track Recording Guide: open Advanced Audio Properties via the gear icon at the bottom left of the Audio Mixer dock (also reachable from the Edit menu), assign each audio source to its own recording track, then enable the tracks you want to record in the Settings -> Output window. The KB documents that all standard video players play back only one audio track at a time, which is why its own example assigns every source to track 1 so everything plays back together without an editor; the matrix below splits them instead -- that split is a practical creator convention, not an OBS requirement.

| Source (generic example name) | Recording track | What it isolates | Why (grade) |
|---|---|---|---|
| Mic | Track 1 | Voice | Voice is the backbone of the edit; its own track lets you process it in the NLE without touching game sound (practical convention) |
| Desktop Audio | Track 2 | System/desktop sound | Separate desktop audio from voice so a Discord ping or system sound never rides the voice track (practical convention) |
| Game/App audio (application audio capture) | Track 3 | A specific application's audio | Isolate one app's audio for per-app level changes (practical convention) |
| Alert/notification audio source | Track 4 | Alert sounds | Duck or mute alerts independently of everything else (practical convention) |

Container choice pairs with this: MKV is the default container and recommended for most use cases because it can be easily remuxed into a more compatible format -- though the formats KB notes MKV is not well supported in editing software and may require remuxing before editing; MP4 and MOV require finalisation of a file to be playable; Hybrid MP4 (introduced in OBS 30.2, the Windows/Linux default) and Hybrid MOV (OBS 32.0, the macOS default) write the file as a fragmented file and then finalise it with a "soft-remux" process for reliability. MKV is described as failsafe: an unfinished recording due to power loss or other causes remains playable.

### Pre-Update Export Checklist (copy-paste)

1. Profile menu -> Export: save the current Profile's settings to a JSON file (documented backup path).
2. Profile menu -> Duplicate: make a copy of the current Profile before you change output settings (documented).
3. Note the active Scene Collection name, then copy the collection's file before the OBS update installs (practical convention, not an OBS requirement).
4. Confirm your Recording Path in Settings -> Output (documented setting) and test-record once with the wanted tracks enabled.
5. After the update: Profile menu -> Import the JSON, switch back to your Scene Collection, and re-check the enabled tracks in Settings -> Output.

## Exact Configuration / Step-by-Step Walkthrough

1. Set up Profiles first. The Overview Guide's Settings section covers the pieces a Profile stores: the Stream tab (service, server, stream key), the Output tab (Simple output mode sets video bitrate -- the KB's example is 6000 kbps, its stated Twitch max -- and audio bitrate, around 160 kbps for streaming), and the Recording Path. Advanced output mode gives you further options to configure Stream and Recording.
2. Build your Scene Collections. Scenes and Sources are described in the KB as the meat of OBS Studio -- the stream layout, games, webcams, and any other devices. Right-click under Scenes to add a scene, then right-click in the Sources box to add what you want to capture. Generic example layout: a scene named "Main Gameplay" with sources named "Game Capture", "Mic", and "Desktop Audio".
3. Pick capture sources by platform and target (documented in the Sources Guide): Display Capture captures an entire display on Windows, Linux, and macOS 12.6 and prior. Game Capture captures hardware-accelerated games with high performance and is Windows only -- the Sources Guide points other platforms to Display Capture, Window Capture, or (on macOS 13 and later) macOS Screen Capture. Window Capture captures a single window on Windows, Linux, and macOS 12.6 and prior. macOS Screen Capture captures a display, window, or application including desktop audio on macOS 13 and later. Video Capture handles webcams and capture cards.
4. Wire multi-track audio. Open Advanced Audio Properties (gear icon at the bottom left of the Audio Mixer dock, or Edit menu), assign each source to its recording track per the matrix above, then enable those tracks in Settings -> Output.
5. Choose the recording container. For high-quality local recording the formats KB recommends the best quality encoder available (AV1 > HEVC > H.264) together with high-bitrate AAC or lossless audio such as ALAC. MKV is the default and recommended for most use cases; use fragmented MP4/MOV or Hybrid MP4/Hybrid MOV when you want single-file compatibility with editing software.
6. Use Studio Mode while rearranging. Studio Mode lets you change your Scenes in the background without viewers seeing the changes, and Transitions (Fade and Cut are available from first launch) swap the two sides.

### Documented vs convention -- the explicit split

Documented OBS behavior: Profiles hold most settings, primarily output-related; the Profile menu offers New, Duplicate, Rename, Remove, and Import/Export (JSON); Scene Collections hold Scenes, Sources, and Global Audio Sources from Settings -> Audio; Scene Collections do not store output settings; Import migrates OBS Classic, XSplit Broadcaster, or Streamlabs Desktop scenes and auto-adjusts collections created on other operating systems; Advanced Audio Properties is opened from the Audio Mixer gear icon or the Edit menu; tracks are enabled per-source and then in Settings -> Output; MKV is the default container and is described as failsafe in the formats KB; MP4/MOV need finalisation; Hybrid MP4 shipped in OBS 30.2 and Hybrid MOV in OBS 32.0 using fragmented writes plus soft-remux.

Practical OBS workflow convention, not an OBS requirement: the destination-based Profile naming, the format-based Scene Collection naming, the 1/2/3/4 track split in the routing matrix, and copying the collection file before an update. OBS enforces none of these; they just make a messy setup recoverable.

## Common Failure Modes & Practical Fixes

| Failure | Typical cause | Practical fix | Source |
|---|---|---|---|
| Black screen with Display or Game Capture | Wrong capture type for the target, or platform mismatch -- Game Capture is Windows only and macOS 13+ needs macOS Screen Capture | Switch the source type (Window Capture for a single window, Display Capture for the whole display), confirm the target window or game is actually rendering, then re-test | This guide |
| Edited the wrong layer | Profiles hold output settings while Scene Collections hold Scenes and Sources -- two different menus | Before changing anything, check which menu you are in: bitrate/resolution/stream changes go through the Profile menu, layout and source changes go through Scene Collections | This guide |
| Missing mic or game audio in the NLE | Everything mixed to a single track, or an MP4/MOV recording that was never finalised after a crash | Record on multiple tracks via Advanced Audio Properties plus Settings -> Output, record to MKV (failsafe per the formats KB) or Hybrid MP4/Hybrid MOV, and remux MKV into MP4 for editing | This guide |
| Duplicate audio sources echoing across scenes | The same mic or desktop source added inside multiple scenes, or monitoring running on more than one path | Keep one source per audio device, check monitoring settings in Advanced Audio Properties, and use the Global Audio Sources from Settings -> Audio that Scene Collections carry | This guide |

*Published by AllieCat Productions (online digital publishing & tools).*
