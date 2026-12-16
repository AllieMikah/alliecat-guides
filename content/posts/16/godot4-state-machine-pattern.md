---
title: "Godot 4 Finite State Machine Pattern (GDScript): Node-Based Architecture, Transitions & Input Guards"
date: "2026-12-16"
lane: "16"
slug: "godot4-state-machine-pattern"
author: "AllieCat Productions"
description: "Godot 4 finite state machine pattern in GDScript: State base class, StateMachine controller, clean transitions, and input guards on documented nodes."
tags: ["godot", "godot4", "gdscript", "state-machine", "gamedev"]
draft: false
categories: ["Game Dev Mechanics"]
review_passes: 3
---

# Godot 4 Finite State Machine Pattern (GDScript): Node-Based Architecture, Transitions & Input Guards

A finite state machine (FSM) splits a character's behaviour into a small set of named states plus one controller that swaps between them. In Godot 4 the node-based version fits the engine grain: every state is a Node child of a StateMachine controller, and the controller forwards the documented Node virtual methods to whichever state is active. One honesty note up front: Godot ships no built-in "FSM class". This pattern is an architectural convention built on documented Godot primitives -- Node's virtual methods, `@export`, `class_name`, and the signal system -- not an engine feature you import.

## Quick Copy-Paste Summary / Deliverable

Four files. Paste them, wire the node tree, run.

**State.gd** -- the base class every state inherits:

```gdscript
class_name State
extends Node
## Base class for every state. States live as children of the StateMachine
## and are driven by it -- they never run their own _process loop.

func enter() -> void:
    pass

func exit() -> void:
    pass

func handle_input(_event: InputEvent) -> void:
    pass

func update(_delta: float) -> void:
    pass

func physics_update(_delta: float) -> void:
    pass
```

**StateMachine.gd** -- the controller that forwards Node virtuals to the current state:

```gdscript
class_name StateMachine
extends Node
## Forwards the documented Node virtual methods to the current state.

@export var initial_state: State

var current_state: State

func _ready() -> void:
    if initial_state == null:
        push_error("StateMachine: initial_state is not assigned")
        return
    change_state(initial_state)

func change_state(new_state: State) -> void:
    if new_state == null or current_state == new_state:
        return
    if current_state != null:
        current_state.exit()
    current_state = new_state
    current_state.enter()

func _unhandled_input(event: InputEvent) -> void:
    if current_state != null:
        current_state.handle_input(event)

func _process(delta: float) -> void:
    if current_state != null:
        current_state.update(delta)

func _physics_process(delta: float) -> void:
    if current_state != null:
        current_state.physics_update(delta)
```

**IdleState.gd** -- one example state: stand still, hand off on input:

```gdscript
class_name IdleState
extends State
## Example state: stand still, hand off to the run state on input.

@export var run_state: State

func enter() -> void:
    var player := get_parent().get_parent()
    if player is CharacterBody2D:
        (player as CharacterBody2D).velocity = Vector2.ZERO

func exit() -> void:
    pass

func handle_input(event: InputEvent) -> void:
    if event.is_action_pressed("run"):
        get_parent().change_state(run_state)
```

**Wiring example** -- node tree plus the player script:

```gdscript
# Node tree (build this in the editor):
#   Player (CharacterBody2D)
#     +-- StateMachine (StateMachine)
#           +-- IdleState (IdleState)
#           +-- RunState  (RunState)
#
# Add an input map action called "run" (Project Settings > Input Map).

# player.gd -- attached to the CharacterBody2D
extends CharacterBody2D

@onready var machine: StateMachine = $StateMachine

# Godot readies children before their parent -- the Node docs put the order
# at "_enter_tree() of the parent, _enter_tree() of the children, _ready() of
# the children and finally _ready() of the parent" -- so StateMachine._ready()
# has already run by the time player.gd's _ready() executes. Assign
# initial_state (on the StateMachine node) and run_state (on the IdleState
# node) in the Inspector instead: inspector values are set before any
# _ready() runs, so the machine enters IdleState on the first frame.
#
# Code-wiring alternative, only if you intentionally leave initial_state
# null in the Inspector (omit the push_error in StateMachine._ready() if you
# use this path so the machine waits quietly for your explicit call). Note:
# wiring BOTH the Inspector and this call is harmless only because
# change_state()'s same-state early-return guard makes the second call a
# silent no-op -- pick one path to keep startup clear:
#
# func _ready() -> void:
#     $StateMachine/IdleState.run_state = $StateMachine/RunState
#     machine.change_state($StateMachine/IdleState)

# run_state.gd -- attached to the RunState node
class_name RunState
extends State

func physics_update(delta: float) -> void:
    var player := get_parent().get_parent() as CharacterBody2D
    if player == null:
        return
    var target := Vector2(220.0, player.velocity.y)
    player.velocity = player.velocity.move_toward(target, 600.0 * delta)
    player.move_and_slide()
```

## Exact Configuration / Step-by-Step Walkthrough

1. Create a 2D scene. Root node: `CharacterBody2D`, named `Player`.
2. Add a child node of type `Node`, named `StateMachine`. Add two more children under it: `IdleState` and `RunState`.
3. Add an input map action called `run` (Project Settings, Input Map tab) bound to whatever key you like.
4. Save `state.gd` with the State.gd contents anywhere in the project -- `class_name State` registers it globally, so `extends State` resolves everywhere.
5. Attach `StateMachine.gd` to the StateMachine node, `IdleState.gd` to IdleState, `run_state.gd` (sketch shown in the wiring block above) to RunState, and `player.gd` to Player. Then select the StateMachine node and assign `IdleState` to its `Initial State` export, and select the IdleState node and assign `RunState` to its `Run State` export -- inspector values are set before any `_ready()` runs, which matters because Godot readies children before their parent.
6. Run the scene and press `run`. The machine enters IdleState at `_ready()` (via the `Initial State` Inspector assignment from step 5), zeroes velocity, and hands off to RunState when the action fires.

Why each primitive is where it is (all from the official Godot 4 stable docs, accessed 2026-12-16):

- The machine overrides `_ready()`, `_process(delta)`, `_physics_process(delta)`, and `_unhandled_input(event)` -- all documented virtual methods on the Node class: https://docs.godotengine.org/en/stable/classes/class_node.html
- `@export` on `initial_state` and `run_state` exposes them in the inspector, as documented here: https://docs.godotengine.org/en/stable/tutorials/scripting/gdscript/gdscript_exports.html
- `class_name State` / `class_name StateMachine` register the scripts as globally reusable classes, per the GDScript reference: https://docs.godotengine.org/en/stable/tutorials/scripting/gdscript/gdscript_basics.html
- The signal system has its own intro page: signals are "messages that nodes emit when something specific happens to them", a built-in delegation mechanism that lets one node react to another "without them referencing one another" -- Godot's version of the observer pattern (https://docs.godotengine.org/en/stable/getting_started/step_by_step/signals.html). The `signal` keyword and `connect()` are documented on the Object class reference: https://docs.godotengine.org/en/stable/classes/class_object.html -- hook a `state_changed` signal if your UI or audio needs to react to transitions without hard references
- Using `_unhandled_input` for state input means the GUI gets the first pass at an event; the Node docs note `_unhandled_input()` is called for input the rest of the tree did not consume: https://docs.godotengine.org/en/stable/classes/class_node.html

One naming caution: the docs index also lists `AnimationNodeStateMachine`, `AnimationNodeStateMachinePlayback`, and `AnimationNodeStateMachineTransition` -- those are AnimationTree classes for blending animation states, not gameplay states. They live at https://docs.godotengine.org/en/stable/genindex.html (entries under "AnimationNodeStateMachine"). Scope boundary: `change_state()` in this guide is a plain method on this guide's StateMachine controller, not a Godot API; `AnimationNodeStateMachinePlayback` is the AnimationTree-side playback API -- it exposes `travel()`, `is_playing()`, and `get_current_node()` (https://docs.godotengine.org/en/stable/classes/class_animationnodestatemachineplayback.html). The pattern above is the gameplay-side convention built on plain Nodes.

## Common Failure Modes & Practical Fixes

| Failure mode | Symptom | Practical fix | Source |
|---|---|---|---|
| `initial_state` left unassigned | Machine enters no state; `push_error` fires at `_ready()` | Assign `initial_state` in the inspector (primary path), or leave it null and call `change_state()` from the parent's `_ready()` as shown in the wiring example | This guide |
| State node not parented under StateMachine | `get_parent()` chain breaks; transitions throw | Keep every State node a direct child of the machine | This guide |
| `exit()` cleanup skipped | Timers or signal connections from the old state leak into the next | Disconnect signals and stop timers inside `exit()` | This guide |
| Transition fired every frame from `update()` | States re-enter in a loop | `change_state` already guards same-state swaps; otherwise transition from input events only | This guide |
| `_input` used instead of `_unhandled_input` | States steal input the UI already consumed | Use `_unhandled_input` for state input so the GUI gets the first pass | This guide |
| `@export` State reference left `null` | Null deref on transition | Validate in `enter()`; wire references in the inspector or from the parent's `_ready()` as shown above | This guide |

*Published by AllieCat Productions (online digital publishing & tools).*
