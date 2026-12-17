---
title: "Godot 4 InputMap, InputEvent & Gamepad Guide: Clean Actions, Deadzones & Unhandled Input"
date: "2026-12-17"
lane: "16"
slug: "godot4-inputmap-actions-inputevent-gamepad-guide"
author: "AllieCat Productions"
description: "Godot 4 input guide: InputMap actions, Input.get_vector deadzones, _unhandled_input, gamepad hotplug signals, and key-repeat fixes in GDScript."
tags: ["godot", "godot4", "gdscript", "input", "inputmap", "gamepad", "gamedev"]
draft: false
categories: ["Game Dev Mechanics"]
review_passes: 3
---

# Godot 4 InputMap, InputEvent & Gamepad Guide: Clean Actions, Deadzones & Unhandled Input

This guide covers Godot 4 input handling using the official stable documentation only (docs.godotengine.org/en/stable, accessed 2026-12-17): named InputMap actions, `Input.get_vector()` movement with circular deadzones, the event-versus-polling split, `_unhandled_input()` for gameplay, and `Input.joy_connection_changed` for gamepad hotplug. Every claim below is either documented Godot 4 behavior or explicitly flagged as a practical convention where the docs leave room.

## Quick Copy-Paste Summary / Deliverable

Three blocks cover most of a PC/keyboard/gamepad game:

1. Normalized 2D movement with a circular deadzone:

```gdscript
extends CharacterBody2D

@export var speed: float = 200.0

func _physics_process(_delta: float) -> void:
	var direction: Vector2 = Input.get_vector("move_left", "move_right", "move_up", "move_down", 0.2)
	velocity = direction * speed
	move_and_slide()
```

2. Pause and interact that do not fight the UI:

```gdscript
extends Node

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS

func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("pause"):
		get_tree().paused = not get_tree().paused
		get_viewport().set_input_as_handled()
	elif not get_tree().paused and event.is_action_pressed("interact"):
		interact_with_world()
		get_viewport().set_input_as_handled()

func interact_with_world() -> void:
	print("interacted")
```

Pause trap, documented (Node class reference): newly created nodes default to PROCESS_MODE_INHERIT (inheriting pausable behavior from the scene root, like PROCESS_MODE_PAUSABLE), so once SceneTree.paused is true they stop receiving _unhandled_input() and the player can never unpause. PROCESS_MODE_ALWAYS "always processes" and ignores SceneTree.paused, which is why the snippet sets it in _ready() -- and why the interact branch checks `not get_tree().paused`.

3. Gamepad connect/disconnect feedback:

```gdscript
extends Node

func _ready() -> void:
	Input.joy_connection_changed.connect(_on_joy_connection_changed)

func _on_joy_connection_changed(device: int, connected: bool) -> void:
	if connected:
		print("gamepad connected: %d" % device)
	else:
		print("gamepad disconnected: %d" % device)
```

## Events versus Polling: What the Docs Actually Say

Documented (Input examples page): "Sometimes you want your game to respond to a certain input event - pressing the 'jump' button, for example. For other situations, you might want something to happen as long as a key is pressed, such as movement."

Documented (Input examples page): actions are "named input actions, to which you can assign any number of input events, such as keypresses or mouse clicks". The page directs you to "open Project -> Project Settings and select the InputMap tab", and its tip reads: "A new Godot project includes a number of default actions already defined. To see them, turn on Show Built-in Actions in the InputMap dialog." The built-in directional actions are ui_left, ui_right, ui_up, and ui_down - bound to the arrow keys, the D-pad, and the left-stick axes - alongside ui_accept (Enter, keypad Enter, or Space), ui_cancel (Escape), and ui_focus_next / ui_focus_prev (Tab and Shift+Tab). move_left, move_right, move_up, and move_down are NOT built-ins: they are the action names used in the docs' own movement examples, so define them yourself in Project Settings -> Input Map before the movement snippet above runs. Until you do, every call to Input.get_vector() with those names logs an engine error ("The InputMap action \"move_left\" doesn't exist."), because the polling helpers reject unknown actions - when called from _physics_process(), that is every physics frame.

Documented (Input class reference): polling methods include `is_action_pressed(action: StringName, exact_match: bool = false)`, `is_action_just_pressed(action: StringName, exact_match: bool = false)`, and `is_action_just_pressed_by_event(action: StringName, event: InputEvent, exact_match: bool = false)`. Poll those inside `_physics_process()` for held-state behavior; use events for discrete actions like jump or pause.

Practical Godot 4 convention, not a Godot requirement: poll movement state in `_physics_process()` and handle discrete actions in `_unhandled_input()` so UI clicks do not double-fire gameplay.

## Input Method Selection Table

| Method | Fires when | Best for | Gotcha |
| --- | --- | --- | --- |
| `_input(event)` | Every node sees every event | Global hotkeys, debug overlays | Fires even when the GUI already consumed the click |
| `Control._gui_input(event)` | GUI control phase | Custom widgets | Consuming here means `_unhandled_input` never sees it |
| `_unhandled_input(event)` | Events the GUI did not consume | Gameplay pause/interact | Call `set_input_as_handled()` to stop further propagation |
| `Input.is_action_pressed()` polling | Every physics frame | Held movement, aiming | Check state inside `_physics_process()` for frame-accurate reads |

Documented (InputEvent page): `get_viewport().set_input_as_handled()` stops the event: "call set_input_as_handled(), and the event will not spread any more. This ensures that you can filter all events of interest". Documented (InputEvent page): GUI events arrive "via the virtual function Control._gui_input() and the signal 'gui_input' will be emitted (this function is re-implementable by script by inheriting from it)". Documented (InputEvent page): propagation follows Godot's node-based design, which "enables specialized child nodes to handle and consume particular events" while ancestors can still react. Documented (InputEvent page), the full propagation order: "If no embedded Window is focused, the event is sent to the nodes of the current viewport in the following order. First of all, the standard Node._input() function will be called in any node that overrides it (and hasn't disabled input processing with Node.set_process_input())." Then, "Second, it will try to feed the input to the GUI, and see if any control can receive it. If so, the Control will be called via the virtual function Control._gui_input() and the signal 'gui_input' will be emitted." If nobody consumed the event there, "the Node._shortcut_input() callback will be called if overridden (and not disabled with Node.set_process_shortcut_input())." and finally "the Node._unhandled_input() callback will be called if overridden (and not disabled with Node.set_process_unhandled_input())." The page adds that "The unhandled input callback is ideal for full-screen gameplay events, so they are not received when a GUI is active."

## Deadzones: Circular vs Square, Per-Action vs Per-Call

Documented (controllers page): `Input.get_vector()` "handles deadzone in a correct way for most use cases", and "The resulting deadzone will have a circular shape as it generally should", while the axis-based alternative "handles the deadzone in a less optimal way. The resulting deadzone will have a square-ish shape when it should ideally have a circular shape." The deadzone "can be specified as an optional 5th parameter. If not specified, it will calculate the average deadzone value from all of the actions in the vector." Documented (Input class reference): that parameter's exact default is `deadzone: float = -1.0`, where a negative value means "average the actions' deadzones". Documented (controllers page): the per-action deadzone system defaults to 0.5 and is adjustable "on a per-action basis in the Project Settings' Input Map tab".

Documented (InputMap class reference): deadzones live on the action itself: `action_get_deadzone(action: StringName)` returns a float, and `action_set_deadzone(action: StringName, deadzone: float)` writes one back.

Practical Godot 4 convention, not a Godot requirement: keep a small explicit deadzone (0.1-0.3) in the `get_vector()` call for analog sticks; below roughly 0.1, worn controllers register stick drift as movement.

## Common Failure Modes & Practical Fixes

| Failure mode | Why it happens | Practical fix | Source |
| --- | --- | --- | --- |
| Clicking a UI button also fires your weapon | Gameplay reads input in `_input()`, which fires for every event including GUI-consumed ones | Move gameplay handling to `_unhandled_input()` and call `get_viewport().set_input_as_handled()` | This guide |
| Diagonal movement is about 1.41x faster than cardinal movement | Adding raw axis values yields a vector of length sqrt(2) when two axes are held | Use `Input.get_vector()`, which returns a normalized direction | This guide |
| Stick drift moves the player on its own | Action deadzone too low for worn analog sticks | Raise the per-action deadzone with `action_set_deadzone()`, or pass an explicit deadzone as `get_vector()`'s 5th parameter | This guide |
| Holding a key re-fires `is_action_pressed()` every repeat | OS key-repeat arrives as echo events | `event.is_action_pressed()` ignores echo events by default (its `allow_echo` parameter defaults to false); pass `allow_echo=true` to count echoes, or filter raw key events with `event.is_echo()` | This guide |

Practical Godot 4 convention, not a Godot doc quote: the 1.41x diagonal figure is sqrt(2) - the length of a vector built from two fully-deflected orthogonal axes - while the Input class reference documents that get_vector()'s result "has its length limited to 1.0 and has a circular deadzone", which is what equalizes diagonal and cardinal speed.

Documented (controllers page, "Echo" events section): "Unlike keyboard input, holding down a controller button such as a D-pad direction will not generate repeated input events at fixed intervals (also known as 'echo' events). This is because the operating system never sends 'echo' events for controller input in the first place."

Documented (InputEvent class reference): `is_action_pressed(action: StringName, allow_echo: bool = false, exact_match: bool = false)` "Returns true if the given action matches this event and is being pressed (and is not an echo event for InputEventKey events, unless allow_echo is true)". So the event-based check already ignores echo by default; `is_echo()` is what you need when inspecting raw `InputEventKey.is_pressed()` events.

Documented (Input class reference): `joy_connection_changed(device: int, connected: bool)` is "Emitted when a joypad device has been connected or disconnected" - the hook for hotplug UI. Documented (controllers page, Linux section): on builds without udev support, "Controllers can still work without udev support, but it is less reliable as regular polling must be used to check for controllers being connected or disconnected during gameplay (hotplugging)." The two do not contradict each other: with udev support, hotplug arrives through the joy_connection_changed signal; without it, fall back to polling.

## Sources

All quotes from docs.godotengine.org/en/stable, accessed 2026-12-17:

- https://docs.godotengine.org/en/stable/tutorials/inputs/input_examples.html
- https://docs.godotengine.org/en/stable/tutorials/inputs/inputevent.html
- https://docs.godotengine.org/en/stable/tutorials/inputs/controllers_gamepads_joysticks.html
- https://docs.godotengine.org/en/stable/classes/class_input.html
- https://docs.godotengine.org/en/stable/classes/class_inputmap.html
- https://docs.godotengine.org/en/stable/classes/class_inputevent.html
- https://docs.godotengine.org/en/stable/classes/class_node.html

*Published by AllieCat Productions (online digital publishing & tools).*
