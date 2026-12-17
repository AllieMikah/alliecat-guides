---
title: "Godot 4 Audio Bus Architecture: SFX Polyphony, Pitch Randomization & Sidechain Music Ducking"
date: "2026-12-16"
lane: "02"
slug: "godot4-audio-bus-ducking-sfx-guide"
author: "AllieCat Productions"
description: "Godot 4 audio bus architecture: polyphonic SFX streams, per-playback pitch randomization, and sidechain music ducking with copy-paste GDScript."
tags: ["godot4", "gdscript", "game-audio", "audio-design"]
draft: false
categories: ["Indie Game Audio"]
review_passes: 3
---

# Godot 4 Audio Bus Architecture: SFX Polyphony, Pitch Randomization & Sidechain Music Ducking

Every engine fact and GDScript signature below comes from the official Godot 4 stable documentation, accessed 2026-12-16 and re-checked 2026-12-17 (all cited URLs returned HTTP 200; doc-level class reference). Documented engine behavior is labeled as documented; mixing choices that are community practice are labeled "practical game-audio convention, not a Godot engine requirement."

## Quick Copy-Paste Summary / Deliverable

Bus Layout Blueprint:

| Bus | Routed To | Role |
| --- | --- | --- |
| Master | (root) | Final mix everything sums into |
| Music | Master | Looping music, duck target |
| SFX | Master | One-shot effects |
| UI | Master | Interface sounds |
| Voice | Master | Dialogue, sidechain key source |

Bus naming and routing are practical game-audio convention, not a Godot engine requirement: the engine only requires that buses exist and are routed, and the official tutorial demonstrates routing a bus to the Master bus.

Snippet 1 - bus volume control (documented):

```gdscript
var music_idx := AudioServer.get_bus_index("Music")
var sfx_idx := AudioServer.get_bus_index("SFX")
AudioServer.set_bus_volume_db(music_idx, linear_to_db(0.8))
AudioServer.set_bus_volume_linear(sfx_idx, 1.0)
```

Documented: AudioServer.get_bus_index(bus_name: StringName) returns int; set_bus_volume_db(bus_idx: int, volume_db: float); set_bus_volume_linear(bus_idx: int, volume_linear: float), which the docs describe as equivalent to calling set_bus_volume_db() with the result of @GlobalScope.linear_to_db(). The read-side companion get_bus_volume_db(bus_idx: int) const returns float and sits alongside the two setters, so a script can read a bus level back after setting it.

Snippet 2 - polyphonic SFX (documented):

```gdscript
var poly := AudioStreamPolyphonic.new()
poly.polyphony = 32  # documented default
var player := AudioStreamPlayer.new()
player.stream = poly
add_child(player)
player.play()
var playback := player.get_stream_playback() as AudioStreamPlaybackPolyphonic
var sfx_stream: AudioStream = load("res://sounds/hit_a.wav")
playback.play_stream(sfx_stream, 0.0, 0.0, 1.0, AudioServer.PLAYBACK_TYPE_DEFAULT, &"SFX")
```

Documented: AudioStreamPolyphonic is "AudioStream that lets the user play custom streams at any time from code, simultaneously using a single player." The polyphony property (int, default 32) is the maximum amount of simultaneous streams that can play. To play individual streams through the polyphonic player, get its playback and use the AudioStreamPlaybackPolyphonic methods: play_stream(stream: AudioStream, from_offset: float = 0, volume_db: float = 0, pitch_scale: float = 1.0, playback_type: PlaybackType = 0, bus: StringName = &"Master") returns int (INVALID_ID = -1 if it could not allocate a stream for playback); stop_stream(stream: int); is_stream_playing(stream: int) const returns bool. AudioServer.PLAYBACK_TYPE_DEFAULT = 0 (enum PlaybackType -- marked experimental in the Godot 4 docs and subject to change).

Snippet 3 - per-playback randomization (documented):

```gdscript
var rand := AudioStreamRandomizer.new()
rand.add_stream(0, load("res://sounds/hit_a.wav"), 1.0)
rand.add_stream(1, load("res://sounds/hit_b.wav"), 0.5)
rand.random_pitch_semitones = 2.0
rand.random_volume_offset_db = 3.0
var player := AudioStreamPlayer.new()
player.stream = rand
```

Documented properties: playback_mode (default 0), random_pitch (1.0), random_pitch_semitones (0.0), random_volume_offset_db (0.0), stream_{index}/stream and stream_{index}/weight (default 1.0), streams_count. Methods include add_stream(index, stream, weight=1.0), get_stream(index), get_stream_probability_weight(index), move_stream and remove_stream. The class picks a random AudioStream from the pool, depending on the playback mode, and applies random pitch variation. Two documented behaviors matter here: random_volume_offset_db is the intensity of random volume variation, where 0.0 means no variation and a value of 3.0 means volume is randomized between -3.0 dB and +3.0 dB; and setting random_pitch_semitones also sets random_pitch, so random_pitch_semitones alone is enough.

Snippet 4 - sidechain ducking of music under voice (documented):

```gdscript
var music_idx := AudioServer.get_bus_index("Music")
var comp := AudioEffectCompressor.new()
comp.sidechain = "Voice"
comp.threshold = -18.0
comp.ratio = 4.0
comp.attack_us = 20.0
comp.release_ms = 250.0
AudioServer.add_bus_effect(music_idx, comp)
```

Documented: AudioEffectCompressor properties are attack_us (20.0), gain (0.0), mix (1.0), ratio (4.0), release_ms (250.0), sidechain (StringName, default "") and threshold (0.0). Sidechain means using another bus as a trigger, which decreases the volume of the bus it is attached to by using the volume from another audio bus. AudioServer.add_bus_effect(bus_idx: int, effect: AudioEffect, at_position: int = -1) attaches the effect. A threshold of -18.0 is a practical starting point (convention); the documented default is 0.0.

## Exact Configuration / Step-by-Step Walkthrough

1. Open the project's Audio bus layout editor. Master stays the root bus.
2. Add Music, SFX, UI and Voice buses, each routed to Master (routing choice is convention; the engine only requires a route).
3. For repeated SFX, wrap the source file in AudioStreamRandomizer and add weighted variants with add_stream(). Set random_pitch_semitones (which also updates random_pitch) and a positive random_volume_offset_db to taste so no two plays sound identical.
4. For dense overlapping SFX (gunshots, footsteps), wrap the stream in AudioStreamPolyphonic and raise polyphony above the default 32 only if the density demands it.
5. Attach AudioEffectCompressor to the Music bus and set sidechain to "Voice" (or "SFX"). Start from the documented defaults (threshold 0.0, ratio 4.0, attack_us 20.0, release_ms 250.0), then adjust threshold and release to taste.
6. Control bus levels at runtime with AudioServer.set_bus_volume_db() or set_bus_volume_linear(); resolve indices with get_bus_index() by bus name.

## Common Failure Modes & Practical Fixes

| Symptom | Likely Cause | Fix | Source |
| --- | --- | --- | --- |
| Sidechain set but no ducking heard | Keying bus silent or threshold not sensitive enough | Ensure the Voice bus is actually playing; the documented default threshold is 0.0 dB, adjust from there | Godot 4 stable docs (AudioEffectCompressor) |
| All SFX sound identical | Randomizer pool empty or unweighted | add_stream() several weighted variants; set random_pitch_semitones | Godot 4 stable docs (AudioStreamRandomizer) |
| Overlapping SFX cut off | polyphony too low for the density | Raise polyphony (default 32) or reduce simultaneous voices | Godot 4 stable docs (AudioStreamPolyphonic) |
| set_bus_volume_db hits the wrong bus | bus_idx is a positional index, not a name | Resolve the index with get_bus_index("Name") first | Godot 4 stable docs (AudioServer) |
| Music stays loud under dialogue | Compressor mix or gain left unbalanced | Tune mix (default 1.0) and gain (default 0.0) on the Music bus | This guide |
| Ducking pumps audibly | Attack/release mismatched to dialogue rhythm | Shorten release_ms from the default 250.0 for snappier dialogue | This guide |

## Cited Official Documentation (accessed 2026-12-16, re-checked 2026-12-17, all HTTP 200)

- https://docs.godotengine.org/en/stable/tutorials/audio/audio_buses.html
- https://docs.godotengine.org/en/stable/classes/class_audiostreampolyphonic.html
- https://docs.godotengine.org/en/stable/classes/class_audiostreamplaybackpolyphonic.html
- https://docs.godotengine.org/en/stable/classes/class_audiostreamrandomizer.html
- https://docs.godotengine.org/en/stable/classes/class_audioeffectcompressor.html
- https://docs.godotengine.org/en/stable/classes/class_audioserver.html

*Published by AllieCat Productions (online digital publishing & tools).*
