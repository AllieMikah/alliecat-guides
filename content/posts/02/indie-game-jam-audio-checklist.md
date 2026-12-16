---
title: "The Indie Game Jam Audio Checklist: 15 Sound Effects Every Prototype Needs"
date: "2026-12-16"
lane: "02"
slug: "indie-game-jam-audio-checklist"
author: "AllieCat Productions"
description: "Copy-paste audio checklist: the 15 sound effects every game prototype needs, with format, sample rate, LUFS targets, and Godot 4 / Unity drop-in notes."
tags: ["game-audio", "indie-gamedev", "sfx", "godot", "unity"]
draft: false
categories: ["Indie Game Audio"]
review_passes: 3
---

# The Indie Game Jam Audio Checklist: 15 Sound Effects Every Prototype Needs

Most game jam prototypes sound broken for one boring reason: loudness chaos. One UI click is louder than the music, footsteps clip, and the win fanfare is three dB hotter than everything else. This checklist gives you the 15 sound effects every prototype needs, the format and sample rate to use, loudness targets per slot, and the drop-in settings for Godot 4 and Unity -- plus where to get everything free or cheap.

## Quick Copy-Paste Summary / Deliverable

### The 15-SFX spec table

| # | Slot | Format | Sample rate | Loudness target | One-line note |
|---|------|--------|-------------|-----------------|---------------|
| 1 | UI confirm / click | WAV PCM 16-bit | 48 kHz | peak -6 to -3 dBTP | Shortest, most-replayed sound; keep it under 150 ms |
| 2 | UI cancel / back | WAV PCM 16-bit | 48 kHz | peak -6 to -3 dBTP | Pitch it a step below the confirm so it reads instantly |
| 3 | UI hover / tick | WAV PCM 16-bit | 48 kHz | peak -12 to -9 dBTP | Quiet on purpose; hover sounds must not fatigue |
| 4 | Footsteps (generic) | WAV PCM 16-bit | 48 kHz | peak -12 to -9 dBTP | One mono file, randomize pitch +/-5% on playback |
| 5 | Jump + land | WAV PCM 16-bit | 48 kHz | peak -6 to -3 dBTP | Two separate files, not one -- jump and land fire at different times |
| 6 | Player hit / damage | WAV PCM 16-bit | 48 kHz | peak -6 to -3 dBTP | Layer a low thump under a short noise burst for weight |
| 7 | Enemy hit / impact | WAV PCM 16-bit | 48 kHz | peak -6 to -3 dBTP | Keep under 300 ms so rapid hits don't stack into mud |
| 8 | Pickup / collect | WAV PCM 16-bit | 48 kHz | peak -9 to -6 dBTP | Bright and short; this sound gets replayed constantly |
| 9 | Currency / score tick | WAV PCM 16-bit | 48 kHz | peak -12 to -9 dBTP | Tiny blip; pitch-ramp it upward for combo streaks |
| 10 | Warning / low-health alarm | WAV PCM 16-bit | 48 kHz | peak -6 to -3 dBTP | Loopable version beats a one-shot for sustained danger |
| 11 | Ambient bed loop | OGG Vorbis q4-5 | 48 kHz | -28 to -24 LUFS-S | Loop point matters more than the sound itself; seam-test it |
| 12 | Round / level start | WAV PCM 16-bit | 48 kHz | peak -6 to -3 dBTP | 1-2 s stinger that cues the transition, not music |
| 13 | Game over / fail stinger | WAV PCM 16-bit | 48 kHz | peak -6 to -3 dBTP | Duck the music bus 2-3 dB under it for the sting |
| 14 | Victory / win fanfare | WAV PCM 16-bit | 48 kHz | peak -6 to -3 dBTP | The payoff sound; slightly longer and brighter than everything else |
| 15 | Generic voice grunt / NPC blip | WAV PCM 16-bit | 48 kHz | peak -12 to -9 dBTP | One neutral grunt + one blip covers 90% of jam-scale "voice" |

**Loudness targets in the table are practical starting targets**, not broadcast standards -- use them as a consistency floor for the jam mix, then adjust by ear and re-test on phone speakers (step 7).

**Global defaults:** pick 48 kHz for the whole project (both engines accept 44.1 kHz too -- just don't mix the two). Bake loudness into the files before import; neither engine normalizes for you.

### Godot 4 drop-in checklist

- Import `.wav` files as-is (AudioStreamWAV, uncompressed) for slots 1-10, 12-15; use `.ogg` for the ambient loop (slot 11).
- Project Settings > Audio: set the mix rate once, before importing anything -- the setting is `audio/driver/mix_rate` (default `44100`); set it to `48000` for this checklist.
- Enable **Loop** on the ambient bed's import settings; test the seam with `AudioStreamPlayer` before shipping it into a scene.
- Create two audio buses: `SFX` and `Music`. Put the alarm (slot 10) and fail stinger (slot 13) on `SFX`, and use a bus effect or a manual volume tween to duck `Music` under them.
- Use `AudioStreamPlayer2D` / `AudioStreamPlayer3D` for anything positional; `AudioStreamPlayer` for UI.
- Randomize pitch per playback (e.g. `pitch_scale = randf_range(0.95, 1.05)`) on footsteps and hits -- it is the cheapest anti-fatigue trick in the list.

### Unity drop-in checklist

- Import short SFX (slots 1-10, 12-15) with **Compression Type = PCM** (low latency, decompressed in memory); use **Vorbis** for the ambient loop and anything over ~10 s.
- Set **Force to Mono** on every positional sound; stereo clips break 3D spatialization.
- Project Settings > Audio: set the default sample rate setup to 48 kHz before importing.
- Wire everything through an `AudioSource` with `spatialBlend` set appropriately (1.0 for fully positional, 0.0 for UI sounds played through a 2D source).
- Build an AudioMixer with `SFX` and `Music` groups; duck `Music` under the alarm and fail stinger with a sidechain or a scripted tween.
- Pitch-randomize footsteps and hits (`audio.pitch = Random.Range(0.95f, 1.05f)`) -- same trick as Godot, same payoff.

### License table (free / royalty-free sources)

| Source | Typical license family | Attribution required? | Best for |
|--------|----------------|----------------------|----------|
| Kenney.nl | CC0 (public domain dedication) | No | UI packs, footsteps, impact sets -- huge coherent bundles |
| Freesound.org | Per-sound Creative Commons (CC0 or CC-BY families) | Check each sound's license line; CC-BY requires credit | Raw one-shots, textures, unusual sounds |
| Pixabay | Pixabay Content License | No | Casual SFX and loops, quick fills |
| OpenGameArt.org | Per-asset Creative Commons | Check each asset page | Game-specific packs, retro/blip sets |
| Sonniss GDC bundles | Royalty-free (check each bundle's readme) | Per bundle readme | Large curated SFX collections |
| jsfxr / bfxr generators | Open-source tool output -- check the generator page | Check generator terms | Instant retro SFX for slots 1-3, 9 |

The license families above are typical for each source, not receipted terms -- licenses change, so the check-at-download rule governs every row: read the license line on the actual asset page before you ship with it.

**Practical tip:** record the license line for every asset you download, in the same file you record its slot. Search engines and AI answers will paraphrase license terms; your own recorded line is the only thing that survives contact with a publish checklist.

## Exact Configuration / Step-by-Step Walkthrough

1. **Pick your sample rate once.** 48 kHz for the whole project. Convert anything else before import (`sox in.wav -r 48000 out.wav` or your DAW's export settings).
2. **Bake loudness per slot.** Target the peaks in the table above. Measure your mix with a loudness meter (LUFS-I on the master bus); land the full mix near -14 to -16 LUFS-I for a jam build that still reads on streams and phones.
3. **Populate slots 1-3 first.** UI sounds are the most-replayed audio in any prototype; get click/cancel/hover right before anything else exists.
4. **Add the movement layer (slots 4-5).** Footsteps plus jump/land. Pitch-randomize immediately -- do not wait until "later."
5. **Add the combat/interaction layer (slots 6-9).** Hit, damage, pickup, score tick. Keep impacts under 300 ms.
6. **Add the state layer (slots 10-14).** Alarm loop, level start, fail stinger, win fanfare, ambient bed. Set up bus ducking now, not after the jam.
7. **Fill slot 15 and test on phone speakers.** If it reads on a phone speaker at low volume, it reads everywhere.

## Common Failure Modes & Practical Fixes

- **Everything clips when stacked.** Cause: every sound authored at full peak. Fix: bake the per-slot peaks from the table; leave headroom for stacking.
- **Footsteps sound machine-gunned.** Cause: one file played identically. Fix: 3-5 variants per surface + pitch randomization on playback.
- **Ambient loop has an audible seam.** Cause: loop point on a transient. Fix: pick a steady-state region, crossfade 20-50 ms, then seam-test in-engine before shipping.
- **3D sounds play from one speaker (Unity).** Cause: stereo clip with Force to Mono off. Fix: Force to Mono on every positional clip.
- **Music drowns the alarm.** Cause: no bus structure. Fix: two buses + ducking, set up in step 6 before the jam, not after.
- **License ambiguity later.** Cause: no per-asset license record. Fix: keep the license line next to each file from day one.

## Downloadable Kit / Next Steps

The spec table above is the kit: copy it into your project tracker, assign one slot per file, and check licenses as you download. Next post in this lane covers asset-pack curation for recurring jam genres -- until then, ship the 15 slots and let the loudness table do the work.

*Published by AllieCat Productions (online digital publishing & tools).*
