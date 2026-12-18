---
title: "Godot 4 AudioServer Output Devices, AudioListener2D/3D & AudioStreamSynchronized Guide"
date: "2026-12-17"
lane: "02"
slug: "godot4-audioserver-device-switching-audiolistener-guide"
author: "AllieCat Productions"
description: "Godot 4 audio: switch output devices via AudioServer, control buses, pick AudioListener2D/3D listeners, and layer stems with AudioStreamSynchronized."
tags: ["godot4", "gdscript", "game-audio", "audio-design"]
draft: false
categories: ["Indie Game Audio"]
review_passes: 3
---

# Godot 4 AudioServer Output Devices, AudioListener2D/3D & AudioStreamSynchronized Guide

Every engine fact and GDScript signature below comes from the official Godot 4 master class reference (doc-level class reference for AudioServer, AudioListener2D, AudioListener3D, and AudioStreamSynchronized). Documented engine behavior is labeled as documented; mixing choices that are community practice are labeled "practical convention, not a Godot engine requirement."

## Quick Copy-Paste

Enumerate output devices, switch the active one, mute a bus, and read the driver latency:

```gdscript
extends Node

@onready var server := AudioServer

func _ready() -> void:
    # 1) Enumerate output devices and switch to the first one.
    var devices: PackedStringArray = server.get_output_device_list()
    if not devices.is_empty():
        server.output_device = devices[0]

    # 2) Look up the Master bus by name ("Master" is the default-project convention; if buses were renamed, this name may not exist); -1 means no such bus exists.
    var master_idx := server.get_bus_index("Master")
    if master_idx >= 0:
        server.set_bus_mute(master_idx, true)

    # 3) Read the driver's effective output latency (cache it, see below).
    print("Output latency: %f s" % server.get_output_latency())
```

Switch the active 2D hearing point:

```gdscript
# AudioListener2D for a top-down game: exactly one listener can be current.
func _on_switch_camera_pressed() -> void:
    listener_a.make_current()   # any previously current AudioListener2D is disabled automatically
```

Layer two stems that always start in lockstep:

```gdscript
func _ready() -> void:
    var stems := AudioStreamSynchronized.new()
    stems.stream_count = 2
    stems.set_sync_stream(0, load("res://audio/violin.ogg"))
    stems.set_sync_stream(1, load("res://audio/drums.ogg"))
    stems.set_sync_stream_volume(1, -6.0)  # the parameter is volume_db, in decibels

    var player := AudioStreamPlayer.new()
    player.stream = stems
    add_child(player)
    player.play()
```

## AudioServer: enumerate and switch output devices

`AudioServer` is documented as the "Server interface for low-level audio access." Device enumeration and switching are runtime operations:

- `get_output_device_list() -> PackedStringArray`: documented as "Returns the names of all audio output devices detected on the system."
- `output_device` (String, default `"Default"`): documented as "Name of the current device for audio output (see get_output_device_list()). On systems with multiple audio outputs (such as analog, USB and HDMI audio), this can be used to select the audio output device. The value `"Default"` will play audio on the system-wide default audio output. If an invalid device name is set, the value will be reverted back to `"Default"`."
- `get_input_device_list() -> PackedStringArray`: documented as "Returns the names of all audio input devices detected on the system." Its documented note adds: "ProjectSettings.audio/driver/enable_input must be `true` for audio input to work. See also that setting's description for caveats related to permissions and operating system privacy settings."
- `input_device` (String, default `"Default"`): documented as "Name of the current device for audio input (see get_input_device_list()). On systems with multiple audio inputs (such as analog, USB and HDMI audio), this can be used to select the audio input device. The value `"Default"` will record audio on the system-wide default audio input. If an invalid device name is set, the value will be reverted back to `"Default"`."
- `set_input_device_active(active: bool) -> Error` carries the documented prefix: "Experimental: This method may be changed or removed in future versions." `set_input_device_active(true)` starts the microphone input stream specified by `input_device`, or returns an error if it failed; `set_input_device_active(false)` stops the input stream if it is running. Output devices have no active-toggle method in the current reference; switching output is done through the `output_device` property.

A device-switching menu is practical convention: call `get_output_device_list()` once when the options menu opens, display the names, then assign the chosen name to `output_device`. Nothing in the docs requires re-enumerating on every switch.

## Bus helpers: lookup, mute, solo, volume

All bus methods take a `bus_idx: int`. The documented lookup pair is:

- `get_bus_name(bus_idx: int) -> String`: "Returns the name of the bus with the index bus_idx."
- `get_bus_index(bus_name: StringName) -> int`: "Returns the index of the bus with the name bus_name. Returns -1 if no bus with the specified name exist."

Full helper reference:

| Method | Signature | Documented behavior |
| --- | --- | --- |
| `is_bus_mute` | `is_bus_mute(bus_idx: int) -> bool` | "If true, the bus at index bus_idx is muted." |
| `set_bus_mute` | `set_bus_mute(bus_idx: int, enable: bool)` | "If true, the bus at index bus_idx is muted." |
| `is_bus_solo` | `is_bus_solo(bus_idx: int) -> bool` | "If true, the bus at index bus_idx is in solo mode." |
| `set_bus_solo` | `set_bus_solo(bus_idx: int, enable: bool)` | "If true, the bus at index bus_idx is in solo mode." |
| `get_bus_volume_db` | `get_bus_volume_db(bus_idx: int) -> float` | "Returns the volume of the bus at index bus_idx in dB." |
| `set_bus_volume_db` | `set_bus_volume_db(bus_idx: int, volume_db: float)` | "Sets the volume in decibels of the bus at index bus_idx to volume_db." |
| `get_bus_volume_linear` | `get_bus_volume_linear(bus_idx: int) -> float` | "Returns the volume of the bus at index bus_idx as a linear value." |
| `set_bus_volume_linear` | `set_bus_volume_linear(bus_idx: int, volume_linear: float)` | "Sets the volume as a linear value of the bus at index bus_idx to volume_linear." |

Two documented notes tie the linear and dB families together: `get_bus_volume_linear()` carries the note "The returned value is equivalent to the result of @GlobalScope.db_to_linear() on the result of get_bus_volume_db().", and `set_bus_volume_linear()` carries the note "Using this method is equivalent to calling set_bus_volume_db() with the result of @GlobalScope.linear_to_db() on a value."

## Mix rate and latency

| Method | Signature | Documented behavior |
| --- | --- | --- |
| `get_mix_rate` | `get_mix_rate() -> float` | "Returns the sample rate at the output of the AudioServer." |
| `get_input_mix_rate` | `get_input_mix_rate() -> float` | "Returns the sample rate at the input of the AudioServer." |
| `get_output_latency` | `get_output_latency() -> float` | "Returns the audio driver's effective output latency. This is based on ProjectSettings.audio/driver/output_latency, but the exact returned value will differ depending on the operating system and audio driver." |

`get_output_latency()` carries this documented note: "This can be expensive; it is not recommended to call get_output_latency() every frame." Caching the value in `_ready()` and refreshing it only when the output device changes is practical convention, not a documented rule.

## AudioListener2D vs AudioListener3D

Both listener classes override where sounds are heard from. The AudioListener2D class description says: "Once added to the scene tree and enabled using make_current(), this node will override the location sounds are heard from. Only one AudioListener2D can be current. Using make_current() will disable the previous AudioListener2D." The AudioListener3D class description adds: "This can be used to listen from a location different from the Camera3D."

| Capability | AudioListener2D | AudioListener3D |
| --- | --- | --- |
| `make_current()` | "Makes the AudioListener2D active, setting it as the hearing point for the sounds. If there is already another active AudioListener2D, it will be disabled." Also: "This method will have no effect if the AudioListener2D is not added to SceneTree." | "Enables the listener. This will override the current camera's listener." |
| `clear_current()` | "Disables the AudioListener2D. If it's not set as current, this method will have no effect." | "Disables the listener to use the current camera's listener instead." |
| `is_current()` | "Returns true if this AudioListener2D is currently active." | "Returns true if the listener was made current using make_current(), false otherwise." |
| `doppler_tracking` | Not documented on this class. | DopplerTracking enum, default `0` (DOPPLER_TRACKING_DISABLED): "If not DOPPLER_TRACKING_DISABLED, this listener will simulate the Doppler effect for objects changed in particular `_process` methods." |

The AudioListener3D `is_current()` note matters for scenes with several listeners: "There may be more than one AudioListener3D marked as `"current"` in the scene tree, but only the one that was made current last will be used."

## AudioStreamSynchronized

The class description: "This is a stream that can be fitted with sub-streams, which will be played in-sync. The streams begin at exactly the same time when play is pressed, and will end when the last of them ends. If one of the sub-streams loops, then playback will continue."

| Member | Signature / value | Documented behavior |
| --- | --- | --- |
| `MAX_STREAMS` | constant `32` | "Maximum amount of streams that can be synchronized." |
| `stream_count` | int property, default `0` | "Set the total amount of streams that will be played back synchronized." |
| `set_sync_stream` | `set_sync_stream(stream_index: int, audio_stream: AudioStream)` | "Set one of the synchronized streams, by index." |
| `get_sync_stream` | `get_sync_stream(stream_index: int) -> AudioStream` | "Get one of the synchronized streams, by index." |
| `set_sync_stream_volume` | `set_sync_stream_volume(stream_index: int, volume_db: float)` | "Set the volume of one of the synchronized streams, by index." |
| `get_sync_stream_volume` | `get_sync_stream_volume(stream_index: int) -> float` | "Get the volume of one of the synchronized streams, by index." |

The volume parameter is documented as `volume_db`, so values passed to `set_sync_stream_volume()` are decibels, not linear multipliers. Setting `stream_count` before calling `set_sync_stream()` on higher indices is practical convention, not a documented requirement; the documented hard cap is `MAX_STREAMS = 32`.

A practical convention for stem systems: keep one `AudioStreamSynchronized` per music track and mix layers by adjusting `set_sync_stream_volume()` on individual stems at runtime, while the streams stay locked to a single `AudioStreamPlayer`.

## Failure modes

| Symptom | Documented cause | Fix |
| --- | --- | --- |
| `get_bus_index()` returns -1 | "Returns -1 if no bus with the specified name exist." | Guard with `if bus_idx >= 0` before mute/solo/volume calls; check bus names in the editor. |
| `output_device` snaps back to `"Default"` | "If an invalid device name is set, the value will be reverted back to `"Default"`." | Only assign names that appear in `get_output_device_list()`. |
| Input devices missing or unusable | "ProjectSettings.audio/driver/enable_input must be `true` for audio input to work." | Enable input in Project Settings, and check the OS privacy/permission caveats the docs point to. |
| `make_current()` appears to do nothing (2D) | "This method will have no effect if the AudioListener2D is not added to SceneTree." | Add the listener node to the scene tree before calling `make_current()`. |
| Wrong listener wins in a 3D scene | "There may be more than one AudioListener3D marked as `"current"` in the scene tree, but only the one that was made current last will be used." | Call `make_current()` on exactly one listener at a time, or call it on the intended listener last. |
| Latency reading jitters or costs frames | "This can be expensive; it is not recommended to call get_output_latency() every frame." | Cache the value; refresh only when the output device changes. |
| Synchronized stem setup throws or misbehaves past 32 streams | `MAX_STREAMS = 32` is "Maximum amount of streams that can be synchronized." | Keep indices below 32; split wider stems into multiple synchronized groups. |

## Sources

- https://raw.githubusercontent.com/godotengine/godot-docs/master/classes/class_audioserver.rst (accessed 2026-12-17)
- https://raw.githubusercontent.com/godotengine/godot-docs/master/classes/class_audiolistener2d.rst (accessed 2026-12-17)
- https://raw.githubusercontent.com/godotengine/godot-docs/master/classes/class_audiolistener3d.rst (accessed 2026-12-17)
- https://raw.githubusercontent.com/godotengine/godot-docs/master/classes/class_audiostreamsynchronized.rst (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
