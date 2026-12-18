---
title: "Godot 4 AnimationPlayer & AnimationTree: State Machines, Blend Spaces & Method Tracks Guide"
date: "2026-12-18"
lane: "16"
slug: "godot4-animationplayer-animationtree-blend-spaces-state-machine-guide"
author: "AllieCat Productions"
description: "Godot 4 AnimationPlayer and AnimationTree: keyframes, tracks, play and queue, blend times, state machines, blend spaces, and root motion from code."
tags: ["godot-4", "animation", "animationplayer", "animationtree", "gdscript", "game-dev"]
draft: false
categories: ["Game Dev Mechanics"]
review_passes: 3
---

# Godot 4 AnimationPlayer & AnimationTree: State Machines, Blend Spaces & Method Tracks Guide

Godot 4 splits animation work across two nodes. The `AnimationPlayer` holds your animations as keyframe data and plays them back. The `AnimationTree` sits on top of it and handles advanced transitions: state machines, blend spaces, and parameter-driven blending controlled from code. This guide walks the documented mechanics end to end -- tracks, playback methods, blend times, the state machine and blend space nodes, root motion, and the `parameters/...` paths you use at runtime.

*Version note: this guide tracks the `godot-docs` `master` branch as of 2026-12-18 -- it is doc-grounded rather than runtime-tested against a live Godot project, and newer APIs such as `AnimationNodeObserverTransition` (in the observers section below) depend on recent Godot 4 builds.*

## Quick Copy-Paste Summary

A minimal playback setup combining the pieces covered below:

```gdscript
# AnimationPlayer: play an animation, queue the next one.
$AnimationPlayer.play("idle")
$AnimationPlayer.queue("walk")

# Speed control: negative plays backwards, 0 stops advancement.
$AnimationPlayer.speed_scale = 2.0

# Custom blend time between two animations, in seconds.
$AnimationPlayer.set_blend_time("idle", "walk", 0.25)
```

And the runtime control surface of an `AnimationTree`:

```gdscript
# Fire a one-shot state connected to the "shot" port.
animation_tree.set("parameters/OneShot/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)

# Get current state (read-only).
var active: bool = animation_tree.get("parameters/OneShot/active")

# Travel the state machine to a state.
var state_machine = animation_tree["parameters/playback"]
state_machine.travel("SomeState")
```

## AnimationPlayer: the data container for your animations

The AnimationPlayer node type is the data container for your animations. One AnimationPlayer node can hold multiple animations, which can automatically transition to one another. After you create an AnimationPlayer node, click on it to open the Animation Panel at the bottom of the viewport. The panel gives you animation controls (add, load, save, and delete animations), the tracks listing, the timeline with keyframes, and the timeline and track controls for zooming and editing.

Per the class reference, AnimationPlayer is "a node used for animation playback" that "contains a dictionary of `AnimationLibrary` resources and custom blend times between animation transitions." It inherits from AnimationMixer, and "updating the target properties of animations occurs at the process frame."

Animations are addressed by keys. "These keys are formatted as the key for the library, followed by a forward slash, then the key for the animation within the library, for example `movement/run`. If the library's key is an empty string (known as the default library), the forward slash is omitted, being the same key used by the library." When you add an animation without specifying settings, it is registered in the [Global] animation library that AnimationPlayer has by default. For reusability, the animation is registered in a list in the animation library resource.

AnimationPlayer is better-suited than `Tween` for more complex animations, for example ones with non-trivial timings, and it wins whenever the animation track editor is more convenient than doing it in code.

## Keyframes and tracks

A keyframe defines the value of a property at a point in time. Diamond shapes represent keyframes in the timeline; a line between two keyframes indicates that the value doesn't change between them. When the animation runs, the engine interpolates the values between the keyframes, resulting in them gradually changing over time. Two keyframes are all it takes to obtain a smooth motion. The timeline defines how long the animation will take -- you insert keyframes at various points and change their timing.

Each line in the Animation Panel is an animation track that references a Normal or Transform property of a node. Each track stores a path to a node and its affected property -- for example, a position track refers to the `position` property of a Sprite2D node. If you animate the wrong property, you can edit a track's path at any time by double-clicking on it and typing the new path; pressing Shift + D plays the animation from the beginning so you see the changes instantly.

One structural caution from the tutorial: it is not recommended to add nodes that have a 2D/3D transform as a child of an AnimationPlayer node.

Method tracks exist for calling methods at keyframe moments. The call mode used for "Call Method" tracks is exposed through `get_method_call_mode()` and `set_method_call_mode()` -- both deprecated in favor of AnimationMixer's `callback_mode_method`, but the "Call Method" track type itself is the documented mechanism.

## Playing: play(), queue(), and the signals

`play(name: StringName = &"", custom_blend: float = -1, custom_speed: float = 1.0, from_end: bool = false)` plays the animation with key `name`. Custom blend times and speed can be set per call. The `from_end` option only affects when switching to a new animation track, or if the same track but at the start or end -- it does not affect resuming playback that was paused in the middle of an animation. If `custom_speed` is negative and `from_end` is `true`, playback starts from the end and runs backwards.

`queue(name: StringName)` queues an animation for playback once the current animation and all previously queued animations are done. Note: if a looped animation is currently playing, the queued animation will never play unless the looped animation is stopped somehow.

The `animation_changed(old_name, new_name)` signal is emitted when a queued animation plays after the previous animation finished. It is not emitted when the animation is changed via `play()` or by an `AnimationTree`. The `current_animation_changed(anim_name)` signal fires whenever `current_animation` changes.

Playback state lives on two properties. `current_animation` is the key of the currently playing animation -- an empty string when nothing is playing. `assigned_animation` is the current animation's key if playing, otherwise the animation last played; setting it changes the animation.

`seek(seconds: float, update: bool = false, update_only: bool = false)` seeks the animation to the `seconds` point in time. If `update` is `true`, the animation updates too; otherwise it updates at process time. Events between the current frame and `seconds` are skipped, and if `update_only` is `true`, method/audio/playback tracks are not processed. One documented gotcha: seeking to the end of the animation doesn't emit AnimationMixer's `animation_finished` signal -- if you want to skip animation and emit the signal, use AnimationMixer's `advance()` instead.

There is also `playback_auto_capture` (default `true`), which captures playback state automatically; `play_with_capture(name, duration, custom_blend, custom_speed, from_end, trans_type, ease_type)` gives you more detailed control over that capture. Note that the `duration` takes `speed_scale` into account, but `custom_speed` does not, because the capture cache is interpolated with the blend result.

## Speed and blend times

`speed_scale` (default `1.0`) is the speed scaling ratio: at `1` the animation plays at normal speed, at `0.5` it plays at half speed, at `2` it plays at double speed. A negative value plays it in reverse; `0` means the animation will not advance.

Blend times control the crossfade between animations. `playback_default_blend_time` (default `0.0`) sets the default crossfade. `set_blend_time(animation_from: StringName, animation_to: StringName, sec: float)` specifies a blend time in seconds between two animations, referenced by their keys, and `get_blend_time(animation_from, animation_to)` reads one back. Scope note: the AnimationPlayer class page documents blend time through these properties and methods; it does not carry a dictionary property literally named `blend_times`, so treat `playback_default_blend_time` plus `set_blend_time()`/`get_blend_time()` as the documented API surface.

## Editor workflow: autoplay, loops, RESET, markers

You can make an animation play automatically when the AnimationPlayer's scene starts, or joins another scene: click the "Autoplay on load" button in the animation editor, right next to the edit button.

Each property track has a settings panel at the end, where you set its update mode, track interpolation, and loop mode. Godot supports two loop modes, which affect the animation when it's set to loop:

- **Clamp loop interpolation:** the animation stops after the last keyframe for this track; when the first keyframe is reached again, the animation resets to its values.
- **Wrap loop interpolation:** Godot calculates the animation after the last keyframe to reach the values of the first keyframe again.

You can set up a special RESET animation to contain the "default pose". For existing tracks, you can add an animation called "RESET" (case-sensitive), then add tracks for each property you want to reset. The only keyframe should be at time 0, with the desired default value for each track. RESET tracks are also used as reference values for blending (see "For better blending" below).

Animation markers let you play a specific part of an animation rather than the whole thing -- for example, one file holding two distinct actions that the game needs both whole and individually. Right click the space above the timeline and select **Insert Marker...**. All markers require a unique name within the animation, and you can set their color. To play the part between two markers, use `play_section_with_markers()` and `play_section_with_markers_backwards()`; if no start marker is specified the beginning of the animation is used, and if no end marker is specified the end is used. If the end marker is after the end of the animation, the AnimationPlayer clamps the end of the section so it does not go past the end of the animation.

## AnimationTree: advanced transitions

Blending via `AnimationPlayer` alone is limited -- you can only set a fixed cross-fade transition time. `AnimationTree` is the node designed to deal with advanced transitions.

To use an AnimationTree, you have to set a root node. An animation root node is a class that contains and evaluates sub-nodes and outputs an animation. There are 3 types of sub-nodes:

1. Animation nodes, which reference an animation from the linked AnimationPlayer.
2. Animation Root nodes, which are used to blend sub-nodes and can be nested.
3. Animation Blend nodes, which are used in an `AnimationNodeBlendTree`, a 2D graph of nodes. Blend nodes take multiple input ports and give one output port.

The available root node types:

- `AnimationNodeAnimation`: selects an animation from the list and plays it. This is the simplest root node, and generally not used as a root.
- `AnimationNodeBlendTree`: contains multiple nodes as children in a graph. Many blend nodes are available, such as mix, blend2, blend3, one shot, etc.
- `AnimationNodeBlendSpace1D`: allows linear blending between two animation nodes. Control the blend position in a 1D blend space to mix between animations.
- `AnimationNodeBlendSpace2D`: allows linear blending between three animation nodes. Control the blend position in a 2D blend space to mix between animations.
- `AnimationNodeStateMachine`: contains multiple nodes as children in a graph. Each node is used as a state, with multiple functions used to alternate between states.

When you make an `AnimationNodeBlendTree`, you get an empty 2D graph in the bottom panel, under the AnimationTree tab. It contains only an `Output` node by default. In order for animations to play, a node has to be connected to the output. You can add nodes from the **Add Node..** menu or by right clicking an empty space. The simplest connection is an `Animation` node wired directly to the output, which just plays back the animation.

## Blend nodes: Blend2/Blend3, OneShot, TimeSeek, TimeScale, Transition

Blend2 and Blend3 blend between two or three inputs by a user-specified blend value. Blending can use filters to control individually which tracks get blended and which do not -- useful for layering animations on top of each other.

The OneShot node plays a child animation connected to its "shot" port on demand:

```gdscript
# Play child animation connected to "shot" port.
animation_tree.set("parameters/OneShot/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE)
# Alternative syntax (same result).
animation_tree["parameters/OneShot/request"] = AnimationNodeOneShot.ONE_SHOT_REQUEST_FIRE

# Abort child animation connected to "shot" port.
animation_tree.set("parameters/OneShot/request", AnimationNodeOneShot.ONE_SHOT_REQUEST_ABORT)

# Get current state (read-only).
var active: bool = animation_tree.get("parameters/OneShot/active")
```

The TimeSeek node starts a child animation from a given timestamp:

```gdscript
# Play child animation from the start.
animation_tree.set("parameters/TimeSeek/seek_request", 0.0)

# Play child animation from 12 second timestamp.
animation_tree.set("parameters/TimeSeek/seek_request", 12.0)
```

The TimeScale node scales the speed of the animation connected to its `in` input. The speed is multiplied by the number in the `scale` parameter: setting the scale to `0.0` pauses the animation, and a negative number plays it backwards.

The Transition node is a simplified version of a StateMachine: you connect animations to the inputs, and the current state index determines which animation to play. You may specify a crossfade transition time. In the Inspector, you can change the number of input ports, rearrange inputs, or delete inputs.

Decision cue: since the docs describe Transition as a simplified StateMachine, use Transition when you just need to switch between a few animations with an optional crossfade, and a full StateMachine when you need named states, `travel()`, advance conditions, and transition priority.

```gdscript
# Play child animation connected to "state_2" port.
animation_tree.set("parameters/Transition/transition_request", "state_2")

# Get current state name (read-only).
var name: String = animation_tree.get("parameters/Transition/current_state")

# Get current state index (read-only).
var index: int = animation_tree.get("parameters/Transition/current_index")
```

## State machines: transitions, advance modes, travel()

Before the StateMachine can do anything useful, the states must be connected with transitions. To add a transition, click the **connect nodes** button -- a line with a right-facing arrow -- and drag between two states. You can create 2 transitions between states, one going in each direction.

There are 3 types of transitions:

- **Immediate:** will switch to the next state immediately.
- **Sync:** will switch to the next state immediately, but will seek the new state to the playback position of the old state.
- **At End:** will wait for the current state playback to end, then switch to the beginning of the next state animation.

Transitions carry inspector properties:

- **Xfade Time** is the time to cross-fade between this state and the next.
- **Xfade Curve** is a cross-fade following a curve rather than a linear blend.
- **Reset** determines whether the state you are switching into plays from the beginning (true) or not (false).
- **Priority** is used together with the `travel()` function from code. Lower priority transitions are preferred when travelling through the tree.
- **Switch Mode** is the transition type; it can be changed after creation.
- **Advance Mode** determines when the transition is used: `Disabled` means it will not be used, `Enabled` means it will only be used during `travel()`, and `Auto` means it will be used if the advance condition and expression are true, or if there are no advanced checks.

The last two properties are the Advance Condition and Advance Expression. When Advance Mode is set to Auto, these determine if the transition will advance or not. Advance Condition is a true/false check: you put a custom variable name in the text field, and when the StateMachine reaches this transition it checks if your variable is true -- if so, the transition continues. The advance condition **only** checks if a variable is true, and it cannot check for falseness. That limitation is why, in Godot 4, the Advance Expression was added: it lets you write an expression instead of needing two variables with opposite values for back-and-forth transitions.

Traveling through the tree from code uses the `parameters/playback` path:

```gdscript
var state_machine = animation_tree["parameters/playback"]
state_machine.travel("SomeState")
```

## Blend spaces: BlendSpace1D and BlendSpace2D

`BlendSpace2D` is a node to do advanced blending in two dimensions. Points representing animations are added to a 2D space, and a position between them is controlled to determine the blending. You may insert these points anywhere on the graph by right-clicking or using the **add point** button in the toolbar. On creation, a point gets its name from the chosen animation or AnimationRootNode type; it can then be renamed by clicking on its name, or repositioned by clicking and dragging. If **Auto Triangles** is enabled, a blend triangle between inserted points is automatically generated using Delaunay triangulation. `BlendSpace1D` does the same job linearly between two animation nodes.

## Sync mode and blend mode

Both `BlendSpace1D` and `BlendSpace2D` have a **Sync Mode** property that controls how animations advance when they are blended. It replaces the older boolean `sync` property and offers more precise control. There are four modes available:

- **None** (default): inactive animations are frozen and do not advance. Only the currently active (highest-weight) animation moves forward.
- **Independent**: inactive animations advance with a weight of `0`. This matches the behavior of the old `sync = true` setting.
- **Cyclic Mutable:** all animations are time-scaled so their phases stay aligned. The shared cycle length is computed dynamically from the active blend weights, which means a single unblended animation plays at its normal speed. Useful when all animations share the same logical cycle (e.g. locomotion loops) but may differ slightly in length.
- **Cyclic Constant:** all animations are time-scaled to complete one full cycle in exactly Cyclic Length seconds, regardless of their individual lengths. Set the `cyclic_length` property to your desired cycle duration (must be greater than `0`).

Warning from the docs: cyclic sync modes require that all blend points use `AnimationNodeAnimation` with a finite, immutable length. If any blend point uses a different node type, a warning is shown and cyclic sync will not take effect.

By default, blending happens in the **Continuous** mode, by interpolating points inside the closest triangle in `BlendSpace2D`, or in the line between points in `BlendSpace1D`. For frame-by-frame 2D animations you may want **Discrete** mode, in which the intermediate states of the blend do not appear in the result. If you want to retain the current play position when switching between discrete animations, the **Carry** mode allows you to do so.

## For better blending: RESET and Bone Rest

For blending results to be deterministic -- reproducible and always consistent -- the blended property values must have a specific initial value. When blending two animations, if one animation has a property track and the other does not, the blended animation is calculated as if the latter had a property track with the initial value.

When using Position/Rotation/Scale 3D tracks for Skeleton3D bones, the initial value is Bone Rest. For other properties, the initial value is `0`, and if the track is present in the RESET animation, the value of its first keyframe is used instead. This is exactly where the editor-side RESET animation from earlier pays off: it becomes the reference pose for every blend.

## Root motion

When working with 3D animations, a popular technique is for animators to use the root skeleton bone to give motion to the rest of the skeleton. This allows animating characters in a way where steps actually match the floor below, and allows precise interaction with objects during cinematics.

When playing back the animation in Godot, it is possible to select this bone as the root motion track. Doing so will cancel the bone transformation visually -- the animation will stay in place. Afterwards, the actual motion can be retrieved via the AnimationTree API as a transform:

```gdscript
# Get the motion delta.
var delta_pos: Vector3 = animation_tree.get_root_motion_position()
var delta_rot: Quaternion = animation_tree.get_root_motion_rotation()
var delta_scl: Vector3 = animation_tree.get_root_motion_scale()

# Get the actual blended value of the animation.
var pos_acc: Vector3 = animation_tree.get_root_motion_position_accumulator()
var rot_acc: Quaternion = animation_tree.get_root_motion_rotation_accumulator()
var scl_acc: Vector3 = animation_tree.get_root_motion_scale_accumulator()
```

## Controlling from code and observers

After building the tree and previewing it, the only question remaining is how all of this is controlled from code. Keep in mind that the animation nodes are just resources, so they are shared between all instances using them. Setting values in the nodes directly will affect all instances of the scene that uses this AnimationTree -- generally undesirable, but with real use cases like copying and pasting parts of your animation tree, or reusing nodes with a complex layout (such as a StateMachine or blend space) in different animation trees.

The actual animation data is contained in the AnimationTree node and is accessed via properties. Check the "Parameters" section of the AnimationTree node to see all the parameters that can be modified in real-time. This makes it possible to animate them from an AnimationPlayer, or even the AnimationTree itself, allowing very complex animation logic. To modify these values from code, you must obtain the property path -- you can find them by hovering your mouse over any of the parameters:

```gdscript
animation_tree.set("parameters/eye_blend/blend_amount", 1.0)
# Alternate syntax (same result)
animation_tree["parameters/eye_blend/blend_amount"] = 1.0
```

Certain animation node types support an AnimationNodeObserver parameter which relays animation events through signals. For example, the Transition node can be configured with an `AnimationNodeObserverTransition` which emits signals when a transition state starts and finishes:

```gdscript
var observer := tree.get("parameters/Transition/observer") as AnimationNodeObserverTransition
if observer:
    observer.state_started.connect(on_state_started)
    observer.state_finished.connect(on_state_finished)
```

## Sources

- [Introduction to the animation features](https://raw.githubusercontent.com/godotengine/godot-docs/master/tutorials/animation/introduction.rst) (accessed 2026-12-18)
- [Using AnimationTree](https://raw.githubusercontent.com/godotengine/godot-docs/master/tutorials/animation/animation_tree.rst) (accessed 2026-12-18)
- [AnimationPlayer class reference](https://raw.githubusercontent.com/godotengine/godot-docs/master/classes/class_animationplayer.rst) (accessed 2026-12-18)

*Published by AllieCat Productions (online digital publishing & tools).*
