---
title: "Godot 4 Positional 2D & 3D Audio Guide: Attenuation, Listeners, Doppler & Bus Routing"
date: "2026-12-17"
lane: "02"
slug: "godot4-positional-audio-2d-3d-attenuation-doppler-guide"
author: "AllieCat Productions"
description: "Godot 4 positional audio guide: AudioStreamPlayer2D/3D attenuation, unit_size, max_distance, listener switching, doppler tracking, and bus routing."
tags: ["godot", "gdscript", "audio", "game-development"]
draft: false
categories: ["Indie Game Audio"]
review_passes: 3
---

# Godot 4 Positional 2D & 3D Audio Guide: Attenuation, Listeners, Doppler & Bus Routing

Positional audio in Godot 4 comes down to three pieces working together: `AudioStreamPlayer2D` or `AudioStreamPlayer3D` as the sound source, an `AudioListener2D` or `AudioListener3D` for where the player hears from, and audio buses for routing. Everything below quotes the Godot 4 stable class references and the audio buses tutorial directly, with copy-paste GDScript for each piece.

## Quick Copy-Paste Summary / Deliverable

One block that wires the whole thing: a custom listener, a 3D player with inverse-square falloff, an emission cone, and SFX bus routing.

```gdscript
extends Node3D

func _ready() -> void:
    var listener := AudioListener3D.new()
    listener.position = Vector3(0, 2, 0)
    add_child(listener)
    listener.make_current()

    var boom := AudioStreamPlayer3D.new()
    boom.stream = preload("res://audio/explosion.wav")
    boom.unit_size = 10.0
    boom.max_distance = 0.0
    boom.max_db = 3.0
    boom.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_SQUARE_DISTANCE
    boom.doppler_tracking = AudioStreamPlayer3D.DOPPLER_TRACKING_PHYSICS_STEP
    boom.emission_angle_enabled = true
    boom.emission_angle_degrees = 45.0
    boom.bus = &"SFX"
    add_child(boom)
    boom.global_position = global_position
    boom.play()
```

The documented defaults this block leans on: `unit_size` = 10.0 ("The factor for the attenuation effect. Higher values make the sound audible over a larger distance."), `max_db` = 3.0 ("Sets the absolute maximum of the sound level, in decibels."), `max_distance` = 0.0 ("The distance past which the sound can no longer be heard at all. Only has an effect if set to a value greater than 0.0."), `emission_angle_degrees` = 45.0, `volume_db` = 0.0 ("The base sound level before attenuation, in decibels."), and `bus` = &"Master" (overridden to &"SFX" above).

## Exact Configuration / Step-by-Step Walkthrough

### 1. Pick the right player node

`AudioStreamPlayer2D` is for top-down and side-view scenes; `AudioStreamPlayer3D` is for scenes with a real 3D position and facing. Both start with `bus` = &"Master", `max_polyphony` = 1, `volume_db` = 0.0, and `panning_strength` = 1.0. `max_polyphony` is documented as: "The maximum number of sounds this node can play at the same time. Playing additional sounds after this value is reached will cut off the oldest sounds."

### 2. Tune 2D falloff

`AudioStreamPlayer2D.attenuation` (default 1.0) is documented as: "The volume is attenuated over distance with this as an exponent." `AudioStreamPlayer2D.max_distance` (default 2000.0) is documented as: "Maximum distance from which audio is still hearable." `panning_strength` (default 1.0) is documented as: "Scales the panning strength for this node by multiplying the base ProjectSettings.audio/general/2d_panning_strength with this factor. Higher values will pan audio from left to right more dramatically than lower values."

```gdscript
extends Node2D

@onready var shot := AudioStreamPlayer2D.new()

func _ready() -> void:
    shot.stream = preload("res://audio/shoot.wav")
    shot.attenuation = 1.2        # documented default is 1.0; steeper falloff here
    shot.max_distance = 1500.0    # documented default is 2000.0
    shot.panning_strength = 1.0
    shot.max_polyphony = 4        # documented default is 1; allow 4 overlapping shots
    shot.bus = &"SFX"
    add_child(shot)
    shot.play()
```

### 3. Tune 3D falloff

`AudioStreamPlayer3D.attenuation_model` (default 0) is documented as: "Decides if audio should get quieter with distance linearly, quadratically, logarithmically, or not be affected by distance, effectively disabling attenuation." The four documented modes:

- `ATTENUATION_INVERSE_DISTANCE = 0` - "Attenuation of loudness according to linear distance."
- `ATTENUATION_INVERSE_SQUARE_DISTANCE = 1` - "Attenuation of loudness according to squared distance."
- `ATTENUATION_LOGARITHMIC = 2` - "Attenuation of loudness according to logarithmic distance."
- `ATTENUATION_DISABLED = 3` - "No attenuation of loudness according to distance. The sound will still be heard positionally, unlike an AudioStreamPlayer. ATTENUATION_DISABLED can be combined with a max_distance value greater than 0.0 to achieve linear attenuation clamped to a sphere of a defined size."

`unit_size` (default 10.0) and `max_distance` (default 0.0) work together, per the class page: "max_distance works in tandem with unit_size. However, unlike unit_size whose behavior depends on the attenuation_model, max_distance always works in a linear fashion. This can be used to prevent the AudioStreamPlayer3D from requiring audio mixing when the listener is far away, which saves CPU resources."

```gdscript
func _spawn_explosion(pos: Vector3) -> void:
    var boom := AudioStreamPlayer3D.new()
    boom.stream = preload("res://audio/explosion.wav")
    boom.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_SQUARE_DISTANCE
    boom.unit_size = 10.0
    boom.max_distance = 0.0
    boom.max_db = 3.0
    boom.emission_angle_enabled = true
    boom.emission_angle_degrees = 45.0
    boom.bus = &"SFX"
    add_child(boom)
    boom.global_position = pos
    boom.play()
    # Practical GDScript convention for spawned one-shot players: free the node once it finishes.
    boom.finished.connect(boom.queue_free)
```

The emission cone is controlled by `emission_angle_enabled` (default false, documented as: "If true, the audio should be attenuated according to the direction of the sound.") together with `emission_angle_degrees` (default 45.0) and `emission_angle_filter_attenuation_db` (default -12.0).

### 4. Doppler tracking

`AudioStreamPlayer3D.doppler_tracking` (default 0) has three documented modes: `DOPPLER_TRACKING_DISABLED = 0` ("Disables doppler tracking."), `DOPPLER_TRACKING_IDLE_STEP = 1` ("Executes doppler tracking during process frames"), and `DOPPLER_TRACKING_PHYSICS_STEP = 2` ("Executes doppler tracking during physics frames"). Both ends have to agree: when the player's tracking is enabled but "the current Camera3D / AudioListener3D has doppler tracking disabled, the Doppler effect will be heard but will not take the movement of the current listener into account." In practice, set it on the player and the listener together:

```gdscript
boom.doppler_tracking = AudioStreamPlayer3D.DOPPLER_TRACKING_PHYSICS_STEP
listener.doppler_tracking = AudioListener3D.DOPPLER_TRACKING_PHYSICS_STEP
```

`AudioListener3D` carries its own `doppler_tracking` property, documented with `DOPPLER_TRACKING_DISABLED = 0` as "Disables Doppler effect simulation (default)."

### 5. Listener switching

For 2D, the fallback is simple: "If there is no active AudioListener2D in the current Viewport, center of the screen will be used as a hearing point for the audio." `make_current()` "Makes the AudioListener2D active, setting it as the hearing point for the sounds. If there is already another active AudioListener2D, it will be disabled." `clear_current()` "Disables the AudioListener2D. If it's not set as current, this method will have no effect." Only one `AudioListener2D` can be current, and calling `make_current()` disables the previous one.

For 3D, listeners work against the camera. `make_current()` "Enables the listener. This will override the current camera's listener," and `clear_current()` "Disables the listener to use the current camera's listener instead." `get_listener_transform()` "Returns the listener's global orthonormalized Transform3D." One documented subtlety: "There may be more than one AudioListener3D marked as 'current' in the scene tree, but only the one that was made current last will be used."

```gdscript
extends Node3D

@onready var boom_listener := AudioListener3D.new()
@onready var cam := Camera3D.new()

func _ready() -> void:
    boom_listener.position = Vector3(0, 5, 0)
    add_child(boom_listener)
    add_child(cam)
    boom_listener.make_current()  # hear from the boom, not the camera

func _process(_delta: float) -> void:
    if Input.is_action_just_pressed("swap"):
        boom_listener.clear_current()  # fall back to the camera's listener
        cam.make_current()
```

The `'swap'` action used above is an example custom InputMap action -- define it under Project Settings > Input Maps before reusing this snippet.

### 6. Bus routing

Both player classes expose `bus` (StringName, default &"Master"), documented as: "Bus on which this audio is playing." with this caveat: "When setting this property, keep in mind that no validation is performed to see if the given name matches an existing bus. This is because audio bus layouts might be loaded after this property is set. If this given name can't be resolved at runtime, it will fall back to 'Master'."

The audio buses tutorial explains why buses are referenced by name: buses use "bus names to identify a bus, which allows adding, removing and moving buses around while the reference to them is kept. However, if a bus is renamed, the reference will be lost and the Stream Player will output to Master. This system was chosen because rearranging buses is a more common process than renaming them."

The tutorial's end-to-end test recipe: "To test passing audio to a bus, create an AudioStreamPlayer node, load an AudioStream and select a target bus for playback: Finally, toggle the Playing property to On and sound will flow."

Area-driven routing uses `area_mask` (default 0 on both players -- the class reference pages and the Godot source both document the default as 0). On `AudioStreamPlayer2D` it "Determines which Area2D layers affect the sound for reverb and audio bus effects. Areas can be used to redirect AudioStreams so that they play in a certain audio bus." The 3D class page says the same for Area3D layers. At the documented default of 0 the player queries no areas, so bus redirection stays off until you set a mask. A common pattern is a "water" area that swaps the bus for everything inside it:

```gdscript
# Practical convention layered on top of the documented area_mask property: this maps the
# water Area2D, which sits on collision layer 1. The documented default for area_mask is 0.
shot.area_mask = 1
```

## 2D vs 3D Property Comparison

| Topic | AudioStreamPlayer2D | AudioStreamPlayer3D |
| --- | --- | --- |
| Falloff control | `attenuation`, float exponent, default 1.0 | `attenuation_model`, enum, default ATTENUATION_INVERSE_DISTANCE = 0, plus `unit_size`, default 10.0 |
| Hard cutoff | `max_distance`, default 2000.0, "Maximum distance from which audio is still hearable." | `max_distance`, default 0.0, "Only has an effect if set to a value greater than 0.0" |
| Level cap | no separate cap property on the 2D class page | `max_db`, default 3.0, "Sets the absolute maximum of the sound level, in decibels." |
| Stereo panning | `panning_strength`, default 1.0 | `panning_strength`, default 1.0 |
| Area-driven effects | `area_mask`, default 0, matches Area2D layers | `area_mask`, default 0, matches Area3D layers |
| Doppler | not on the 2D class page | `doppler_tracking`, default DOPPLER_TRACKING_DISABLED = 0 |
| Emission cone | not on the 2D class page | `emission_angle_enabled` default false, `emission_angle_degrees` default 45.0, `emission_angle_filter_attenuation_db` default -12.0 |
| Polyphony | `max_polyphony`, default 1 | `max_polyphony`, default 1 |
| Output bus | `bus`, default &"Master" | `bus`, default &"Master" |

## Common Failure Modes & Practical Fixes

| Failure | Documented cause | Practical fix |
| --- | --- | --- |
| Sound goes completely silent past a point | `max_distance` reached (2D default 2000.0; 3D default 0.0 means no cutoff) | Raise `max_distance`, or set it to 0.0 on the 3D player to remove the hard cutoff |
| Custom listener never takes over | `make_current()` was never called, or the listener is not in the SceneTree | `add_child(listener)` before `listener.make_current()`. 2D: calling `make_current()` disables the previous `AudioListener2D`, so only one stays current. 3D: more than one `AudioListener3D` can be marked current, but only the one made current last is used. |
| Bus typo silently falls back to Master | "If this given name can't be resolved at runtime, it will fall back to 'Master'" | Match the bus name exactly; check the AudioBusLayout spelling |
| Renaming a bus breaks old references | "if a bus is renamed, the reference will be lost and the Stream Player will output to Master" | Re-set `bus` on the affected players after the rename |
| Doppler ignores listener movement | Player tracking is enabled but the Camera3D / AudioListener3D has it disabled | Enable `doppler_tracking` on both the player and the listener |
| Rapid fire cuts off the oldest sound | `max_polyphony` defaults to 1; "Playing additional sounds after this value is reached will cut off the oldest sounds." | Raise `max_polyphony` for overlapping one-shots |
| Distant sounds cost too much CPU | `max_distance` mixing overhead for far-away players | Keep `max_distance` greater than 0.0 so distant players skip audio mixing, per the class page note |

## Sources

- [AudioStreamPlayer2D class reference](https://docs.godotengine.org/en/stable/classes/class_audiostreamplayer2d.html) - accessed 2026-12-17
- [AudioStreamPlayer3D class reference](https://docs.godotengine.org/en/stable/classes/class_audiostreamplayer3d.html) - accessed 2026-12-17
- [AudioListener2D class reference](https://docs.godotengine.org/en/stable/classes/class_audiolistener2d.html) - accessed 2026-12-17
- [AudioListener3D class reference](https://docs.godotengine.org/en/stable/classes/class_audiolistener3d.html) - accessed 2026-12-17
- [Audio buses tutorial](https://docs.godotengine.org/en/stable/tutorials/audio/audio_buses.html) - accessed 2026-12-17

*Published by AllieCat Productions (online digital publishing & tools).*
