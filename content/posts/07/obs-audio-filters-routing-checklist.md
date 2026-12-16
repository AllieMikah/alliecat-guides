---
title: "OBS Studio Audio Filters & Multi-Track Routing Checklist: Clean Mic Chain & VOD Track Setup"
date: "2026-12-16"
lane: "07"
slug: "obs-audio-filters-routing-checklist"
author: "AllieCat Productions"
description: "Copy-paste OBS Studio audio filter chain order plus a multi-track routing matrix for clean mic audio, separate edit tracks, and Twitch VOD feeds."
tags: ["obs-studio", "audio-filters", "multi-track", "twitch", "vod", "streaming-setup"]
draft: false
categories: ["Streaming & OBS"]
review_passes: 3
---

# OBS Studio Audio Filters & Multi-Track Routing Checklist: Clean Mic Chain & VOD Track Setup

This guide builds a clean microphone chain and a multi-track routing setup in OBS Studio using the official OBS Studio Knowledge Base (obsproject.com/kb/) as the only source. Every page cited below was live-checked with HTTP 200 on 2026-12-16. All audio sources here are generic: Mic/Aux (your microphone), Desktop Audio (game and system sound), and Music (background tracks). Swap in your own device names; nothing else needs to change.

One honesty note up front: the OBS KB carries a standing banner saying it is a work in progress, so page wording can shift. The access date on every source below is the date this guide was written.

## Quick Copy-Paste Summary / Deliverable

### 1. Filter Chain Order (copy-paste)

Apply these four filters to your Mic/Aux source in this order. This is a practical starting baseline, not an OBS specification: the OBS KB says a limiter "should be the last filter in your chain" (Limiter Filter), while its Compressor page says a compressor "typically would be placed at or near the beginning of your filter chain" (Compressor Filter) -- so placing Noise Suppression and Noise Gate ahead of the Compressor is a practical baseline choice, not a rule the KB mandates.

| Order | Filter | What it does (per OBS KB) | Default values (per OBS KB) | Source |
|---|---|---|---|---|
| 1 | Noise Suppression | Removes mild background or white noise; effective on PC fan noise and environmental noise, not a fix for a loud room | Method: RNNoise (higher quality, greater CPU usage); Speex is configurable; NVIDIA Noise Removal needs the NVIDIA Broadcast SDK; Suppression Level (Speex only): -30 dB | Noise Suppression Filter |
| 2 | Noise Gate | Cuts off all background noise while you are not talking; set Close threshold above the noise volume and Open threshold slightly below your voice input | Close Threshold: -32.00 dB; Open Threshold: -26.00 dB; Attack Time: 25 ms; Hold Time: 200 ms; Release Time: 150 ms | Noise Gate Filter |
| 3 | Compressor | Lowers loud spikes (impromptu shouting, heated discussion) so the source is less likely to peak above 0 dB, then turns the level back up when it drops | Ratio: 10.00:1; Threshold: -18.00 dB; Attack: 6 ms; Release: 60 ms; Output Gain: 0.00 dB | Compressor Filter |
| 4 | Limiter | Brick-walls the signal so it cannot peak above 0 dB; a special type of compressor with a very fast attack and a very high ratio | Threshold: -6.00 dB; Release: 60 ms | Limiter Filter |

Optional fifth filter: Gain. The KB says gain "should generally be applied at the source before it reaches OBS", but the Gain filter helps with very quiet audio sources. Default: 0.00 dB (Gain Filter).

Practical starting baseline, not an OBS specification: if your room is quiet, keep the KB defaults. If your noise floor is higher, nudge the Noise Gate Close Threshold up until the gate stays shut while silent (a few dB above the measured noise floor), then set Open Threshold a few dB below your normal speaking level. On the Compressor, the KB explains ratio plainly: 2:1 is weak compression (a level 6 dB above threshold ends up 3 dB above after compression) while 6:1 is much stronger. Start at 2:1 to 4:1 for speech and adjust by ear.

### 2. Multi-Track Assignment Matrix (copy-paste)

Two mechanisms work together here:

- Recording tracks 1-6: assigned per source in Advanced Audio Properties (gear icon at the bottom left of the Audio Mixer dock, or Edit in the menu bar), then enabled for recording in Settings -> Output.
- Twitch VOD Track: enabled in Settings -> Stream by connecting your Twitch account, then in Settings -> Output tick Enable Custom Encoder Settings first, then tick the Twitch VOD Track box that appears. By default, track 1 is your live audio feed while track 2 is your VOD audio feed; tracks 3-6 still separate your audio for editing afterwards (Twitch VOD Track Guide).

Version note: the Advanced Audio Properties and Settings -> Output menu paths below are cited directly from the official OBS Studio Knowledge Base (accessed 2026-12-16; not opened live in the OBS GUI during drafting or editing) -- if a newer OBS Studio build relocates a menu label, check the linked KB pages below.

| Track | Assignment | Purpose | Source |
|---|---|---|---|
| Track 1 | Mic/Aux + Desktop Audio + Music | Live stream mix -- what viewers hear -- plus the single-track player fallback: send everything here and every standard player plays it back | Multiple Audio Track Recording Guide; Twitch VOD Track Guide |
| Track 2 | Mic/Aux + Desktop Audio | Default Twitch VOD feed -- Music excluded, so the VOD keeps mic + game sound | Multiple Audio Track Recording Guide; Twitch VOD Track Guide |
| Track 3 | Mic/Aux | Isolated vocal stem for editing | Multiple Audio Track Recording Guide |
| Track 4 | Desktop Audio | Isolated game/system stem for editing | Multiple Audio Track Recording Guide |
| Track 5 | Music | Isolated music stem for editing (optional) | Multiple Audio Track Recording Guide |

Prefer Track 6 as your Twitch VOD Track? Change the Twitch VOD Track selector in Settings -> Output from the default Track 2 to Track 6.

The KB's own example for the VOD Track feature: all audio sources are sent to the live feed on track 1, but the Music source is excluded from the VOD feed on track 2 -- the classic "music plays live, disappears from the VOD" setup.

One caveat from the KB: all standard video players play back only one audio track at a time. If you do not plan to process every recording through an editor before publishing, send all of your audio sources to track 1 so everything plays back in a standard player (Multiple Audio Track Recording Guide).

### 3. Setup Walkthrough (copy-paste order of operations)

1. Add your generic sources: Mic/Aux for the microphone, Desktop Audio for game and system sound, Music for background tracks.
2. Open Advanced Audio Properties: gear icon at the bottom left of the Audio Mixer dock, or Edit in the menu bar (Multiple Audio Track Recording Guide).
3. Assign each source to its tracks per the matrix above.
4. Go to Settings -> Output and enable the tracks you want recorded (Multiple Audio Track Recording Guide).
5. For Twitch VOD Track: Settings -> Stream -> Connect Account, then Settings -> Output -> tick Enable Custom Encoder Settings -> tick Twitch VOD Track (Twitch VOD Track Guide).
6. Right-click the Mic/Aux source -> Filters, and add the chain in order: Noise Suppression, Noise Gate, Compressor, Limiter.
7. Set audio levels: check the mic's physical gain knob first (if it has one), then adjust in OBS. The Audio Mixer Guide recommends recording a session as you normally would and listening back to the file before going live.
8. Read the meters using the KB's zone guidance: speech should reach the lower end of the red zone (close to clipping), gameplay and other content should sit in the yellow zone, and background music and alert sound effects should remain in the green zone (Audio Mixer Guide).

## Common Failure Modes & Practical Fixes

| Failure mode | Practical fix | Source |
|---|---|---|
| Viewers hear audio in only the left channel | A stereo source shows left first, right second; if only the first meter lights up, viewers hear that source in their left channel only. Check the source's channel assignment, or enable "Downmix to Mono" in the Advanced Audio section of the Audio Mixer to force 1 channel audio to 2 channels | Audio Mixer Guide |
| Echo when adding an audio input/output capture source to a scene | The Audio Input/Output Capture source can cause an echo effect if the same device is also selected in Settings -> Audio. Disable the device globally first if you add audio devices directly to scenes | Audio Sources |
| Mic too quiet even at 100% fader | You can insert custom percentage values well above 100% using Edit -> Advanced Audio Properties. Also check the OS-level mic level: in Windows, Control Panel -> Hardware and Sound -> Sound -> Recording tab -> device Properties -> Levels tab, right-click the % value and choose decibels; aim for around 0.0 dB for the least clipping | Audio Mixer Guide |
| Music still appears in the Twitch VOD | Confirm the Twitch VOD Track box is ticked in Settings -> Output (Enable Custom Encoder Settings must be ticked first), and confirm the Music source is unchecked on track 2 while ticked on track 1 | Twitch VOD Track Guide |
| Recording plays back with missing audio in a standard player | Standard video players play only one audio track at a time. If you are not editing every video, send all audio sources to track 1 so they all play back | Multiple Audio Track Recording Guide |
| Noise Suppression does nothing in a loud room | The KB says it is generally not effective at large amounts of background noise; it targets mild noise like PC fans. Lower the room noise at the source (mic placement, physical gain) before blaming the filter | Noise Suppression Filter |
| Voice sounds distorted after aggressive noise suppression | With Method set to Speex, moving the Suppression Level slider further left filters more sounds but can distort other sounds like your voice. Back it off toward -30 dB (the KB default) and re-test | Noise Suppression Filter |

## Sources (all live-checked HTTP 200 on 2026-12-16)

- Filters Guide -- https://obsproject.com/kb/filters-guide
- Noise Suppression Filter -- https://obsproject.com/kb/noise-suppression-filter
- Noise Gate Filter -- https://obsproject.com/kb/noise-gate-filter
- Compressor Filter -- https://obsproject.com/kb/compressor-filter
- Limiter Filter -- https://obsproject.com/kb/limiter-filter
- Gain Filter -- https://obsproject.com/kb/gain-filter
- Audio Mixer Guide -- https://obsproject.com/kb/audio-mixer-guide
- Multiple Audio Track Recording Guide -- https://obsproject.com/kb/multiple-audio-track-recording-guide
- Twitch VOD Track Guide -- https://obsproject.com/kb/twitch-vod-track-guide
- Audio Sources -- https://obsproject.com/kb/audio-sources

*Published by AllieCat Productions (online digital publishing & tools).*
