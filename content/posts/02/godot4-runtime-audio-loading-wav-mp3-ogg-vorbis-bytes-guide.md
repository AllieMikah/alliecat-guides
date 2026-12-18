---
title: "Godot 4 Runtime Audio Loading: AudioStreamWAV, AudioStreamMP3 and AudioStreamOggVorbis"
date: "2026-12-18"
lane: "02"
slug: "godot4-runtime-audio-loading-wav-mp3-ogg-vorbis-bytes-guide"
author: "AllieCat Productions"
description: "Godot 4 runtime audio guide: load WAV, MP3 and Ogg Vorbis into AudioStreamWAV, AudioStreamMP3 and AudioStreamOggVorbis with no editor re-import."
tags: ["godot4", "game-audio", "audiostream-wav", "audiostream-mp3", "audiostream-oggvorbis", "gamedev"]
draft: false
categories: ["Indie Game Audio"]
review_passes: 3
---

# Godot 4 Runtime Audio Loading: AudioStreamWAV, AudioStreamMP3 and AudioStreamOggVorbis

Godot 4 lets you load external audio files and raw byte buffers at runtime
through three stream classes: `AudioStreamWAV`, `AudioStreamMP3`, and
`AudioStreamOggVorbis`. Each class exposes static `load_from_file()` and
`load_from_buffer()` methods, so you can turn a file path or a
`PackedByteArray` straight into a playable stream without waiting on an
editor import step. Everything below is grounded in the current Godot class
reference for these three types: this post tracks the godot-docs master
class references as of 2026-12-18. It is doc-grounded, not runtime-tested,
so check your Godot 4.x release if a newer static loader is missing.

## Quick Copy-Paste Summary

```gdscript
# Load a sound at runtime by extension, then play it
func load_and_play(path: String) -> void:
	var stream: AudioStream
	match path.get_extension().to_lower():
		"wav":
			stream = AudioStreamWAV.load_from_file(path)
		"mp3":
			stream = AudioStreamMP3.load_from_file(path)
		"ogg":
			stream = AudioStreamOggVorbis.load_from_file(path)
		_:
			push_warning("Unsupported audio format: %s" % path)
			return
	if stream == null:
		push_warning("Audio load failed: %s" % path)
		return
	$AudioStreamPlayer.stream = stream
	$AudioStreamPlayer.play()
```

## AudioStreamWAV: Files, Buffers, and Loop Modes

`AudioStreamWAV.load_from_file(path: String, options: Dictionary = {})` is a
static method that creates a new `AudioStreamWAV` instance from the given file
path; the file must be in WAV format. The keys and values of `options` match
the properties of `ResourceImporterWAV`, so you can override import settings
per call. The class reference shows loading a dropped file with forced sample
rate handling:

```gdscript
@onready var audio_player = $AudioStreamPlayer

func _ready():
	get_window().files_dropped.connect(_on_files_dropped)

func _on_files_dropped(files):
	if files[0].get_extension() == "wav":
		audio_player.stream = AudioStreamWAV.load_from_file(files[0], {
			"force/max_rate": true,
			"force/max_rate_hz": 11025
		})
		audio_player.play()
```

`AudioStreamWAV.load_from_buffer(stream_data: PackedByteArray, options: Dictionary = {})`
does the same job from raw bytes: "The buffer must contain WAV data," and the
`options` usage is identical to `load_from_file()`.

Key properties and their defaults from the class reference:

- `format` (default `0`, i.e. `FORMAT_8_BITS`): the WAV format enum, with
  `FORMAT_16_BITS = 1`, `FORMAT_IMA_ADPCM = 2`, and `FORMAT_QOA = 3`.
- `mix_rate` (default `44100`), `stereo` (default `false`).
- `loop_mode` (default `0`, i.e. `LOOP_DISABLED`): `LOOP_FORWARD = 1` loops
  the data between `loop_begin` and `loop_end` playing forward only,
  `LOOP_PINGPONG = 2` plays back and forth, and `LOOP_BACKWARD = 3` plays
  backward only.
- `loop_begin` and `loop_end` (both default `0`): int sample positions
  relative to the beginning of the stream.
- `data` (default `PackedByteArray()`): the audio data in bytes. If `format`
  is `FORMAT_8_BITS`, this property expects signed 8-bit PCM data (to convert
  from unsigned 8-bit PCM, subtract 128 from each byte). If `format` is
  `FORMAT_QOA`, it expects data from a full QOA file.

`save_to_wav(path: String)` writes the stream back out and returns an `Error`,
which is handy for debug tooling and round-trip tests.

## AudioStreamMP3: Load Without Pre-Importing

`AudioStreamMP3.load_from_file(path: String)` and
`AudioStreamMP3.load_from_buffer(stream_data: PackedByteArray)` are both static
and return a new `AudioStreamMP3`. The buffer must contain MP3 data; the file
must be in MP3 format. Note these two take no `options` dictionary, unlike the
WAV loaders.

The `data` property holds the audio data in bytes, and the class reference
shows the manual load path when you want to skip pre-importing entirely:

```gdscript
func load_mp3(path):
	var file = FileAccess.open(path, FileAccess.READ)
	if file == null:
		return null
	var sound = AudioStreamMP3.new()
	sound.data = file.get_buffer(file.get_length())
	return sound
```

The reference warns that this snippet loads the whole file into memory and may
not be ideal for huge files (hundreds of megabytes or more). The upstream
snippet omits open-failure checks, so the `if file == null` guard above is
defensive GDScript practice added here: without it, a missing path crashes on
`file.get_length()`.

Looping properties:

- `loop` (default `false`): when true, the stream plays again from the
  specified `loop_offset` once it reaches the end of the audio track, or once
  it reaches the end of the last beat according to `beat_count`. Useful for
  ambient sounds and background music.
- `loop_offset` (default `0.0`): time in seconds at which the stream starts
  after being looped.
- `beat_count` (default `0`) and `bpm` (default `0.0`): beat bookkeeping for
  beat-synced looping.

## AudioStreamOggVorbis: Packets, Tags, and Looping

`AudioStreamOggVorbis.load_from_file(path: String)` and
`AudioStreamOggVorbis.load_from_buffer(stream_data: PackedByteArray)` are static
and return a new `AudioStreamOggVorbis`. The buffer must contain Ogg Vorbis
data.

- `packet_sequence` (`OggPacketSequence`): contains the raw Ogg data for this
  stream.
- `tags` (default `{}`): user-defined tags found in the Ogg Vorbis data.
  Commonly used tags include `title`, `artist`, `album`, `tracknumber`, and
  `date` (the `date` tag does not have a standard date format). Tags may not
  be present in every file, so account for keys not always existing.
- `beat_count` (default `0`): the length of the audio track in beats. The
  actual duration of the audio file might be longer than what this property
  indicates. It defines the end of the audio for looping,
  `AudioStreamPlaylist`, and `AudioStreamInteractive`.
- `bpm` (default `0.0`): the tempo of the audio track, in beats per minute.
- `loop` (default `false`) and `loop_offset` (default `0.0`): same semantics
  as the MP3 class -- loop restarts from `loop_offset` at the end of the track
  or at the end of the last beat per `beat_count`.

## Guard Against Null Returns

The static loaders build a fresh stream object, and the class reference does
not spell out a specific failure value, so guard before you assign: check for
`null` right after the call and bail out or fall back to a placeholder stream.
This null check is defensive GDScript practice rather than a doc-specified
failure return value -- the class reference simply does not promise one. That
one check turns a bad path or corrupt buffer from a silent broken player into
a visible warning you can act on.

## Sources

- [AudioStreamWAV - Godot documentation](https://raw.githubusercontent.com/godotengine/godot-docs/master/classes/class_audiostreamwav.rst) (accessed 2026-12-18)
- [AudioStreamMP3 - Godot documentation](https://raw.githubusercontent.com/godotengine/godot-docs/master/classes/class_audiostreammp3.rst) (accessed 2026-12-18)
- [AudioStreamOggVorbis - Godot documentation](https://raw.githubusercontent.com/godotengine/godot-docs/master/classes/class_audiostreamoggvorbis.rst) (accessed 2026-12-18)

*Published by AllieCat Productions (online digital publishing & tools).*
