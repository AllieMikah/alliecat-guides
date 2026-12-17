---
title: "Godot 4 Audio Import Guide: WAV vs OGG Vorbis vs MP3 Compression, Loop Points & Memory Tradeoffs"
date: "2026-12-17"
lane: "02"
slug: "godot4-audio-import-wav-ogg-mp3-loop-guide"
author: "AllieCat Productions"
description: "Godot 4 audio import guide: WAV vs OGG Vorbis vs MP3 tradeoffs, loop modes and offsets, import dock presets, and RAM vs CPU choices for SFX and music."
tags: ["godot", "godot-4", "audio", "wav", "ogg-vorbis", "mp3", "gamedev"]
draft: false
categories: ["Indie Game Audio"]
review_passes: 3
---

# Godot 4 Audio Import Guide: WAV vs OGG Vorbis vs MP3 Compression, Loop Points & Memory Tradeoffs

Godot 4 gives you three import containers for audio -- WAV, Ogg Vorbis, and MP3 -- and the Import dock exposes a different option set for each. This guide sorts the documented Godot 4 mechanics from the practical indie-game conventions layered on top of them, then gives you a copy-paste decision table, an import checklist, and a failure-mode table you can actually use the first time your export balloons or your loop clicks.

All option names and defaults below come from the official Godot 4 stable documentation (accessed 2026-12-17):

- Importing audio samples: https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_audio_samples.html
- AudioStreamWAV class reference: https://docs.godotengine.org/en/stable/classes/class_audiostreamwav.html
- AudioStreamOggVorbis class reference: https://docs.godotengine.org/en/stable/classes/class_audiostreamoggvorbis.html
- AudioStreamMP3 class reference: https://docs.godotengine.org/en/stable/classes/class_audiostreammp3.html

## Format Decision Table (copy-paste)

| Asset type | Pick | Documented reason | Tradeoff you accept |
|---|---|---|---|
| Short SFX (hits, UI, footsteps) | WAV, PCM 16-bit | Docs: WAV is lightweight to play back on the CPU -- hundreds of simultaneous voices are fine (mechanical property of uncompressed PCM, not a docs quote: raw samples need no decode step) | Highest RAM/file size of the three |
| Heavily-played SFX on weak hardware | WAV, Quite OK Audio (QOA) | QOA is the default WAV compress mode; reduces size more than IMA ADPCM with much less noticeable quality loss | Slightly higher CPU than IMA ADPCM, still much lower than MP3 |
| Music tracks and long ambient loops | Ogg Vorbis | Greater file-size reduction than WAV with less quality loss than IMA ADPCM | Higher CPU during playback; fine unless you play dozens of compressed sounds at once on mobile/web |
| MP3 fallback when a target platform prefers it | MP3 | Same option set as Ogg Vorbis (loop, loop offset, BPM, beat count, bar beats) | Docs: higher CPU usage during playback is usually not a problem (especially with MP3), unless playing dozens of compressed sounds at the same time on mobile/web |
| Voice lines | WAV or Ogg, mono, 22 kHz sample rate | Docs best-practice: most human voices never go past 11 kHz, so mono + 22 kHz keeps quality with half the channels and less than half the rate | Slight risk on very high-pitched voices |

## Documented Godot 4 Import Options

### WAV files (Import dock)

- **Force > 8 Bit** -- forces 8-bit quantization if the source is 16-bit or higher. Docs say this is generally not recommended because 8-bit quantization decreases audio quality significantly; if you need smaller sizes, use Ogg Vorbis or MP3 instead.
- **Force > Mono** -- forces mono on stereo sources, cutting file size by 50% by merging the channels.
- **Force > Max Rate** -- if set above 0, reduces the sample rate to a value lower than or equal to the value specified. Can decrease file size noticeably without impacting quality, depending on content.
- **Edit > Trim** -- auto-trims beginning/end silences below -50 dB after normalization (DAWs insert this silence when saving, which adds size and playback latency). A 500-sample fade-in/fade-out is applied during trimming to avoid audible pops.
- **Edit > Normalize** -- normalizes volume so peak volume equals 0 dB; makes audio louder depending on its original peak.
- **Edit > Loop Mode** -- WAV files can carry loop metadata; by default Godot follows it. Choices: Detect from WAV, Disabled, Forward (begin to loop end, then back to loop beginning), Ping-Pong (forward to end, backward to beginning, repeat), Backward (loop end to beginning, repeat). Loop Begin and Loop End are set in samples; Loop End of -1 means end of file.
- **Compress > Mode** -- three modes: PCM (Uncompressed), IMA ADPCM, and Quite OK Audio (default). The docs' comparison: IMA ADPCM reduces file size and memory usage a little, at the cost of an audible quality decrease; Quite OK Audio reduces size a bit more than IMA ADPCM with much less noticeable quality decrease, at slightly higher CPU (still much lower than MP3).
- The `AudioStreamWAV` class exposes formats `FORMAT_8_BITS = 0`, `FORMAT_16_BITS = 1`, `FORMAT_IMA_ADPCM = 2`, and `FORMAT_QOA = 3`, plus `loop_begin`, `loop_end`, and `loop_mode` properties.

### Ogg Vorbis and MP3 files (Import dock)

- **Loop** -- audio restarts at the beginning after playback reaches the end.
- **Loop Offset** -- where audio starts to loop after playback reaches the end, in seconds relative to the beginning of the file. Lets you loop only part of a track (useful for ambient sounds and music).
- **BPM** -- beats per minute of the track; should match the BPM used to compose it. Relevant for interactive music, not sound effects.
- **Beat Count** -- the beat count of the track; relevant for interactive music.
- **Bar Beats** -- per the `AudioStreamOggVorbis` class reference, the number of beats within a single bar in the audio track (consistent with the default value of 4, e.g. 4/4 time). Relevant for interactive music, not sound effects. (Note: the import tutorial page phrases this in reverse as 'the number of bars within a single beat'; both official pages are cited below.)
- The **Advanced import settings** dialog (double-click the file, or choose Advanced in the Import dock) edits loop point, BPM, beat count, and bar beats with real-time preview without reimporting.
- Documented limit: unlike WAV, Ogg Vorbis and MP3 only support a loop-begin point, not a loop-end point, and only standard forward looping (no ping-pong or backward).

### Documented playback behavior

- In `AudioStreamPlayer`, the `finished` signal is not emitted for looping audio when it reaches the end of the file, because the audio keeps playing indefinitely.
- Docs best-practices: there is no audible benefit to 24-bit audio in a game where several sounds play at once; there is no audible benefit to a sample rate above 48 kHz unless you slow audio down at runtime; many sound effects can be converted to mono; voices can drop to mono and 22 kHz without noticeable loss.

## Import Dock Preset Checklist

Run through this for every audio import before you move on:

1. Pick the container from the decision table above (SFX -> WAV; music -> Ogg Vorbis; MP3 only as a deliberate fallback).
2. WAV: set **Compress > Mode** -- PCM for pristine editing sources, QOA for shipped default, IMA ADPCM only when you measured and want the smallest lossy WAV.
3. WAV: enable **Edit > Trim** if the source came from a DAW with head/tail silence.
4. WAV: enable **Edit > Normalize** when sources arrive at inconsistent peaks.
5. WAV: set **Edit > Loop Mode** explicitly (Forward/Ping-Pong/Backward) when the file's embedded metadata is wrong or missing; set Loop Begin/Loop End in samples for partial loops.
6. WAV: use **Force > Mono** for SFX that do not need stereo width; use **Force > Max Rate** to cap sample rate on high-rate sources.
7. Ogg/MP3: enable **Loop** and set **Loop Offset** in seconds for partial loops; use the Advanced dialog to preview the loop point before importing.
8. Music: fill **BPM**, **Beat Count**, and **Bar Beats** to match the composition so interactive music transitions line up.
9. Verify the imported result by playing it back through `AudioStreamPlayer`, `AudioStreamPlayer2D`, or `AudioStreamPlayer3D`.

## Practical Indie-Game Conventions (not Godot requirements)

These are habits from the game-audio community, layered on top of the documented options -- Godot does not require any of them:

- Keep pristine 24-bit/96 kHz masters for editing, then let the import options do the downsizing for the shipped build. The docs endorse this split (source quality for editing, reduced quality for export).
- Treat 16-bit PCM WAV as the default for short SFX and QOA as the default for anything long or numerous; treat Ogg Vorbis as the default for music.
- Convert one-shot SFX to mono unless the sound genuinely needs a stereo image; pan with `AudioStreamPlayer3D` instead of baking width into the file.
- Normalize SFX to a consistent peak at import time, then control loudness with Godot's bus effects rather than baking reverb into every file (the docs note bus effects save SFX artists from adding reverb per-file and reduce size).
- For looping music, pick a loop point at a bar boundary using BPM/beat count metadata, and preview it in the Advanced dialog.

## Common Failure Modes & Practical Fixes

| Failure mode | Why it happens | Practical fix | Source |
|---|---|---|---|
| Music bloats the export and RAM as uncompressed WAV | WAV PCM is uncompressed; a 4-minute track stays at full source size | Import music as Ogg Vorbis, or use WAV with QOA/IMA ADPCM and Force > Max Rate to cap the sample rate | This guide |
| Audible click at the loop boundary | Loop points land mid-waveform without a zero-crossing or matching boundary | Set Loop Begin/Loop End in samples (WAV) or Loop Offset in seconds (Ogg/MP3) at zero-crossings or matching loop boundaries; Edit > Trim only fades file-edge silence pops (500-sample fade at the start/end) -- it does not touch mid-file loop points | This guide |
| Stereo SFX breaks 3D positional audio | A baked stereo image fights the 3D panner and wastes a channel | Force > Mono on import for SFX that do not need width; position with AudioStreamPlayer3D instead | This guide |
| High CPU from many simultaneous compressed decodes | Ogg/MP3 playback costs more CPU than WAV PCM; docs flag it when playing dozens of compressed sounds at once on mobile/web | Keep heavily-triggered SFX as WAV (PCM or QOA), reserve Ogg/MP3 for music and long ambience | This guide |
| Loop never stops and `finished` never fires | Looping audio plays indefinitely by design | Expected behavior per docs; drive track transitions from music metadata (BPM/beat count/bar beats) or timers instead of waiting for `finished` | This guide |

## Sources

All four URLs below were live-checked with HTTP 200 on 2026-12-17:

1. https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_audio_samples.html
2. https://docs.godotengine.org/en/stable/classes/class_audiostreamwav.html
3. https://docs.godotengine.org/en/stable/classes/class_audiostreamoggvorbis.html
4. https://docs.godotengine.org/en/stable/classes/class_audiostreammp3.html

*Published by AllieCat Productions (online digital publishing & tools).*
