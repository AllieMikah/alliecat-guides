---
title: "Godot 4 Tweens and Timers: Procedural Juice, Easing, and Safe Cleanup"
date: "2026-12-17"
lane: "16"
slug: "godot4-tweens-timers-animation-easing-coroutines-guide"
author: "AllieCat Productions"
description: "Build Godot 4 tweens and timers using the officially documented methods: chaining, easing, loops, callbacks, and safe cleanup with exact code."
tags: ["godot4", "tween", "timer", "animation", "gamedev", "gdscript"]
draft: false
categories: ["Game Dev Mechanics"]
review_passes: 3
---

# Godot 4 Tweens and Timers: Procedural Juice, Easing, and Safe Cleanup

Everything below comes from the official Godot 4 class reference pages for `Tween` and `Timer` (RST source, master branch, accessed 2026-12-17). Two objects carry most of the engine's time-based juice: the `Tween` interpolates values over time, and the `Timer` counts down.

## Quick Copy-Paste Summary / Deliverable

```gdscript
# Tween: create, bind to node lifetime, set transition, chain steps
var tween = get_tree().create_tween().bind_node(self).set_trans(Tween.TRANS_ELASTIC)
tween.tween_property($Sprite, "modulate", Color.RED, 1.0)
tween.tween_property($Sprite, "scale", Vector2(), 1.0)
tween.tween_callback($Sprite.queue_free)
```

```gdscript
# Timer: one-shot countdown, then a callback
var timer = Timer.new()
timer.wait_time = 2.0
timer.one_shot = true
timer.timeout.connect(_on_timer_timeout)
add_child(timer)
timer.start()
```

```gdscript
func _on_timer_timeout():
    print("Time to attack!")
```

Documented defaults worth memorizing:

- Tweeners execute one after another by default: "Tweeners are executed one after another by default. This behavior can be changed using parallel() and set_parallel()."
- Default transition type is `TRANS_LINEAR` and default ease type is `EASE_IN_OUT` (stated in the `set_trans()` and `set_ease()` descriptions).
- `Timer.wait_time` defaults to `1.0`; `one_shot` defaults to `false`; `process_callback` defaults to `1` (`TIMER_PROCESS_IDLE`).
- `set_process_mode()` defaults to `TWEEN_PROCESS_IDLE`; `set_pause_mode()` defaults to `TWEEN_PAUSE_BOUND`.

## Exact Configuration / Step-by-Step Walkthrough

### Step 1: Create the Tween

> A Tween can be created by using either SceneTree.create_tween() or Node.create_tween(). Tweens created manually (i.e. by using Tween.new()) are invalid and can't be used for tweening values.

So the two legal entry points are `get_tree().create_tween()` and `create_tween()` from any `Node`.

### Step 2: Bind the tween's lifetime

> Binds this Tween with the given node. Tweens are processed directly by the SceneTree, so they run independently of the animated nodes. When you bind a Node with the Tween, the Tween will halt the animation when the object is not inside tree and the Tween will be automatically killed when the bound object is freed.

> For a shorter way to create and bind a Tween, you can use Node.create_tween().

Because tweens are driven by the SceneTree and not by the animated node, `bind_node()` is how you tie the animation's fate to a node's fate.

### Step 3: Append Tweeners

> A Tween animation is created by adding Tweeners to the Tween object, using tween_property(), tween_interval(), tween_callback(), tween_method(), tween_subtween(), or tween_await():

```gdscript
var tween = get_tree().create_tween()
tween.tween_property($Sprite, "modulate", Color.RED, 1.0)
tween.tween_property($Sprite, "scale", Vector2(), 1.0)
tween.tween_callback($Sprite.queue_free)
```

> This sequence will make the $Sprite node turn red, then shrink, before finally calling Node.queue_free() to free the sprite.

The six applier methods, with signatures exactly as documented:

- `tween_property(object: Object, property: NodePath, final_val: Variant, duration: float) -> PropertyTweener` -- "This method tweens a property of an object between an initial value and final_val in a span of time equal to duration, in seconds. The initial value by default is the property's value at the time the tweening of the PropertyTweener starts."
- `tween_callback(callback: Callable) -> CallbackTweener` -- "This method can be used to call an arbitrary method in any object. Use Callable.bind() to bind additional arguments for the call."
- `tween_interval(time: float) -> IntervalTweener` -- "This method can be used to create delays in the tween animation, as an alternative to using the delay in other Tweeners, or when there's no animation (in which case the Tween acts as a timer). time is the length of the interval, in seconds."
- `tween_method(method: Callable, from: Variant, to: Variant, duration: float) -> MethodTweener` -- "This method is similar to a combination of tween_callback() and tween_property(). It calls a method over time with a tweened value provided as an argument. The value is tweened between from and to over the time specified by duration, in seconds."
- `tween_await(signal: Signal) -> AwaitTweener` -- "This method can be used to await a signal to be emitted and create asynchronous animations or cutscenes." Also: "The animation will not progress to the next step until the awaited signal is emitted or the connection becomes invalid (e.g. as a result of freeing the target object)."
- `tween_subtween(subtween: Tween) -> SubtweenTweener` -- "This method can be used to nest subtween within this Tween, allowing for the creation of more complex and composable sequences."

Each applier returns a Tweener subclass -- `PropertyTweener`, `CallbackTweener`, `IntervalTweener`, `MethodTweener`, `AwaitTweener`, `SubtweenTweener` -- and each subclass has its own class-reference page with extra methods (for example `AwaitTweener.set_timeout()`). This guide's completeness is strictly class-level for `Tween` and `Timer`; treat the `PropertyTweener`, `MethodTweener`, and `AwaitTweener` pages as follow-on reference, outside the scope of this guide.

A documented one-liner for pausing execution without a Timer node:

```gdscript
await create_tween().tween_interval(2).finished
```

And for periodic logic, the docs point at a looped CallbackTweener: "You can e.g. make something shoot periodically by using a looped CallbackTweener with a delay."

### Step 4: Sequential vs parallel vs chain

- `parallel() -> Tween` -- "Makes the next Tweener run parallelly to the previous one."
- `set_parallel(parallel: bool = true) -> Tween` -- "If parallel is true, the Tweeners appended after this method will by default run simultaneously, as opposed to sequentially."
- `chain() -> Tween` -- "Used to chain two Tweeners after set_parallel() is called with true."

```gdscript
var tween = create_tween()
tween.tween_property($Sprite, "position", Vector2(100, 0), 1.0)
tween.set_parallel(true)
tween.tween_property($Sprite, "modulate", Color.RED, 1.0)
tween.tween_property($Sprite, "scale", Vector2(1.5), 1.0)
```

### Step 5: Easing and transitions

- `set_trans(trans: TransitionType) -> Tween` -- "Sets the default transition type for PropertyTweeners and MethodTweeners appended after this method. Before this method is called, the default transition type is TRANS_LINEAR."
- `set_ease(ease: EaseType) -> Tween` -- "Sets the default ease type for PropertyTweeners and MethodTweeners appended after this method. Before this method is called, the default ease type is EASE_IN_OUT."

Both can be chained per-Tweener instead of set globally:

```gdscript
var tween = get_tree().create_tween()
tween.tween_property($Sprite, "modulate", Color.RED, 1.0).set_trans(Tween.TRANS_SINE)
tween.tween_property($Sprite, "scale", Vector2(), 1.0).set_trans(Tween.TRANS_BOUNCE)
tween.tween_callback($Sprite.queue_free)
```

### Step 6: Loops and completion signals

- `set_loops(loops: int = 0) -> Tween` -- "Sets the number of times the tweening sequence will be repeated, i.e. set_loops(2) will run the animation twice." The default `loops = 0` is what makes a Tween loop infinitely: "Calling this method without arguments will make the Tween run infinitely, until either it is killed with kill(), the Tween's bound node is freed, or all the animated objects have been freed (which makes further animation impossible)." Documented warning: "Make sure to always add some duration/delay when using infinite loops. To prevent the game freezing, 0-duration looped animations (e.g. a single CallbackTweener with no delay) are stopped after a small number of loops, which may produce unexpected results. If a Tween's lifetime depends on some node, always use bind_node()."
- `get_loops_left() -> int` -- "Returns the number of remaining loops for this Tween (see set_loops()). A return value of -1 indicates an infinitely looping Tween, and a return value of 0 indicates that the Tween has already finished."

Signals on `Tween`:

- `finished()` -- "Emitted when the Tween has finished all tweening. Never emitted when the Tween is set to infinite looping (see set_loops())."
- `loop_finished(loop_count: int)` -- "Emitted when a full loop is complete (see set_loops()), providing the loop index. This signal is not emitted after the final loop, use finished instead for this case."
- `step_finished(idx: int)` -- "Emitted when one step of the Tween is complete, providing the step index. One step is either a single Tweener or a group of Tweeners running in parallel."

### Step 7: Playback control and lifecycle

- `kill()` -- "Aborts all tweening operations and invalidates the Tween." Use it when replacing an active tween.
- `stop()` -- "Stops the tweening and resets the Tween to its initial state. This will not remove any appended Tweeners."
- `pause()` -- "Pauses the tweening. The animation can be resumed by using play()."
- `play()` -- "Resumes a paused or stopped Tween."
- `set_speed_scale(speed: float) -> Tween` -- "Scales the speed of tweening. This affects all Tweeners and their delays."
- `set_ignore_time_scale(ignore: bool = true) -> Tween` -- "If ignore is true, the tween will ignore Engine.time_scale and update with the real, elapsed time. This affects all Tweeners and their delays. Default value is false." (Practical note: the signature shows the parameter defaulting to `true` while the description states the tween's default is `false` -- the documented default *state* is `false`.)
- `set_process_mode(mode: TweenProcessMode) -> Tween` -- "Determines whether the Tween should run after process frames (see Node._process()) or physics frames (see Node._physics_process())."
- `set_pause_mode(mode: TweenPauseMode) -> Tween` -- "Determines the behavior of the Tween when the SceneTree is paused."
- `is_running() -> bool` -- "Returns whether the Tween is currently running, i.e. it wasn't paused and it's not finished."
- `is_valid() -> bool` -- "Returns whether the Tween is valid. A valid Tween is a Tween contained by the scene tree (i.e. the array from SceneTree.get_processed_tweens() will contain this Tween). A Tween might become invalid when it has finished tweening, is killed, or when created with Tween.new(). Invalid Tweens can't have Tweeners appended."
- `has_tweeners() -> bool` -- "Returns true if any Tweener has been added to the Tween and the Tween is valid. Useful when tweeners are added dynamically and the tween can end up empty. Killing an empty tween before it starts will prevent errors."
- `custom_step(delta: float) -> bool` -- "Processes the Tween by the given delta value, in seconds. This is mostly useful for manual control when the Tween is paused. It can also be used to end the Tween animation immediately, by setting delta longer than the whole duration of the Tween animation. Returns true if the Tween still has Tweeners that haven't finished."
- `get_total_elapsed_time() -> float` -- "Returns the total time in seconds the Tween has been animating (i.e. the time since it started, not counting pauses etc.). The time is affected by set_speed_scale(), and stop() will reset it to 0." Documented caveat: "As it results from accumulating frame deltas, the time returned after the Tween has finished animating will be slightly greater than the actual Tween duration."
- `interpolate_value(initial_value: Variant, delta_value: Variant, elapsed_time: float, duration: float, trans_type: TransitionType, ease_type: EaseType) -> Variant` -- manual interpolation using the tween's transition and ease types.

### Step 8: The Timer node

> The Timer node is a countdown timer and is the simplest way to handle time-based logic in the engine. When a timer reaches the end of its wait_time, it will emit the timeout signal.

> After a timer enters the scene tree, it can be manually started with start(). A timer node is also started automatically if autostart is true.

> To create a one-shot timer without instantiating a node, use SceneTree.create_timer().

> Timers are affected by Engine.time_scale unless ignore_time_scale is true. The higher the time scale, the sooner timers will end. How often a timer processes may depend on the framerate or Engine.physics_ticks_per_second.

Property behavior, as documented:

- `autostart = false` -- "If true, the timer will start immediately when it enters the scene tree." Two notes: "After the timer enters the tree, this property is automatically set to false." and "This property does nothing when the timer is running in the editor."
- `ignore_time_scale = false` -- "If true, the timer will ignore Engine.time_scale and update with the real, elapsed time."
- `one_shot = false` -- "If true, the timer will stop after reaching the end. Otherwise, as by default, the timer will automatically restart."
- `paused` -- "If true, the timer is paused. A paused timer does not process until this property is set back to false, even when start() is called. See also stop()."
- `process_callback = 1` -- "Specifies when the timer is updated during the main loop."
- `time_left` -- "The timer's remaining time in seconds. This is always 0 if the timer is stopped." Also: "This property is read-only and cannot be modified. It is based on wait_time."
- `wait_time = 1.0` -- "The time required for the timer to end, in seconds. This property can also be set every time start() is called."

The short-timer caveat, verbatim:

> Timers can only process once per physics or process frame (depending on the process_callback). An unstable framerate may cause the timer to end inconsistently, which is especially noticeable if the wait time is lower than roughly 0.05 seconds. For very short timers, it is recommended to write your own code instead of using a Timer node. Timers are also affected by Engine.time_scale.

Methods and signal:

- `is_stopped() -> bool` -- "Returns true if the timer is stopped or has not started."
- `start(time_sec: float = -1)` -- "Starts the timer, or resets the timer if it was started already. Fails if the timer is not inside the scene tree. If time_sec is greater than 0, this value is used for the wait_time." Also: "This method does not resume a paused timer. See paused."
- `stop()` -- "Stops the timer. See also paused. Unlike start(), this can safely be called if the timer is not inside the scene tree." Also: "Calling stop() does not emit the timeout signal, as the timer is not considered to have timed out. If this is desired, use $Timer.timeout.emit() after calling stop() to manually emit the signal."
- `timeout()` -- "Emitted when the timer reaches the end."

## Reference Tables

### Tween methods

| Method | Signature | Documented purpose |
|---|---|---|
| bind_node | bind_node(node: Node) -> Tween | Binds tween to a node; halts animation when the object is not inside tree; auto-killed when the bound object is freed. |
| chain | chain() -> Tween | Chains two Tweeners after set_parallel(true). |
| custom_step | custom_step(delta: float) -> bool | Manual processing by delta seconds; returns true if Tweeners remain unfinished. |
| get_loops_left | get_loops_left() -> int | Remaining loops; -1 means infinite, 0 means already finished. |
| get_total_elapsed_time | get_total_elapsed_time() -> float | Total animating time in seconds; reset to 0 by stop(). |
| has_tweeners | has_tweeners() -> bool | True if any Tweener was added and the tween is valid. |
| interpolate_value | interpolate_value(initial_value: Variant, delta_value: Variant, elapsed_time: float, duration: float, trans_type: TransitionType, ease_type: EaseType) -> Variant | Manual interpolation using transition and ease types. |
| is_running | is_running() -> bool | True when not paused and not finished. |
| is_valid | is_valid() -> bool | True when contained by the scene tree; invalid after finishing, kill(), or Tween.new(). |
| kill | kill() | Aborts all tweening operations and invalidates the Tween. |
| parallel | parallel() -> Tween | Next Tweener runs parallel to the previous one. |
| pause | pause() | Pauses tweening; resume with play(). |
| play | play() | Resumes a paused or stopped Tween. |
| set_ease | set_ease(ease: EaseType) -> Tween | Default ease for PropertyTweeners and MethodTweeners appended after it. |
| set_ignore_time_scale | set_ignore_time_scale(ignore: bool = true) -> Tween | Ignores Engine.time_scale; documented default state is false. |
| set_loops | set_loops(loops: int = 0) -> Tween | Repeat count for the whole sequence; default loops=0 runs infinitely until killed, the bound node is freed, or all animated objects are freed. |
| set_parallel | set_parallel(parallel: bool = true) -> Tween | Subsequent Tweeners run simultaneously by default. |
| set_pause_mode | set_pause_mode(mode: TweenPauseMode) -> Tween | Behavior when the SceneTree is paused; default TWEEN_PAUSE_BOUND. |
| set_process_mode | set_process_mode(mode: TweenProcessMode) -> Tween | Process vs physics frames; default TWEEN_PROCESS_IDLE. |
| set_speed_scale | set_speed_scale(speed: float) -> Tween | Scales tweening speed for all Tweeners and delays. |
| set_trans | set_trans(trans: TransitionType) -> Tween | Default transition for PropertyTweeners and MethodTweeners appended after it. |
| stop | stop() | Stops and resets to initial state; keeps appended Tweeners. |
| tween_await | tween_await(signal: Signal) -> AwaitTweener | Appends a step that awaits a signal. |
| tween_callback | tween_callback(callback: Callable) -> CallbackTweener | Appends a call to an arbitrary method. |
| tween_interval | tween_interval(time: float) -> IntervalTweener | Appends a delay; acts as a timer when there is no animation. |
| tween_method | tween_method(method: Callable, from: Variant, to: Variant, duration: float) -> MethodTweener | Calls a method over time with a tweened argument. |
| tween_property | tween_property(object: Object, property: NodePath, final_val: Variant, duration: float) -> PropertyTweener | Tweens an object property to final_val over duration seconds. |
| tween_subtween | tween_subtween(subtween: Tween) -> SubtweenTweener | Nests a subtween for composable sequences. |

### Tween signals

| Signal | Arguments | Documented behavior |
|---|---|---|
| finished | () | Emitted when the Tween has finished all tweening; never emitted on infinite looping. |
| loop_finished | loop_count: int | Emitted when a full loop completes; not emitted after the final loop. |
| step_finished | idx: int | Emitted when one step completes; a step is one Tweener or a parallel group. |

### Tween enums

| Enum | Values |
|---|---|
| TransitionType | TRANS_LINEAR=0, TRANS_SINE=1, TRANS_QUINT=2, TRANS_QUART=3, TRANS_QUAD=4, TRANS_EXPO=5, TRANS_ELASTIC=6, TRANS_CUBIC=7, TRANS_CIRC=8, TRANS_BOUNCE=9, TRANS_BACK=10, TRANS_SPRING=11 |
| EaseType | EASE_IN=0, EASE_OUT=1, EASE_IN_OUT=2, EASE_OUT_IN=3 |
| TweenProcessMode | TWEEN_PROCESS_PHYSICS=0, TWEEN_PROCESS_IDLE=1 |
| TweenPauseMode | TWEEN_PAUSE_BOUND=0, TWEEN_PAUSE_STOP=1, TWEEN_PAUSE_PROCESS=2 |

### Timer properties

| Type | Property | Default | Documented behavior |
|---|---|---|---|
| bool | autostart | false | Starts immediately on entering the scene tree; auto-set to false after entering the tree; no effect in the editor. |
| bool | ignore_time_scale | false | Ignores Engine.time_scale and updates with real elapsed time. |
| bool | one_shot | false | Stops after reaching the end; otherwise the timer automatically restarts. |
| bool | paused | (none listed) | A paused timer does not process until set back to false, even when start() is called. |
| TimerProcessCallback | process_callback | 1 | Specifies when the timer updates during the main loop. |
| float | time_left | (read-only) | Remaining time in seconds; always 0 if stopped; based on wait_time. |
| float | wait_time | 1.0 | Time required to end in seconds; can be set on every start() call. |

### Timer methods and callback enum

| Method | Signature | Documented behavior |
|---|---|---|
| is_stopped | is_stopped() -> bool | Returns true if the timer is stopped or has not started. |
| start | start(time_sec: float = -1) | Starts or resets the timer; fails if not inside the scene tree; time_sec > 0 becomes the wait_time; does not resume a paused timer. |
| stop | stop() | Stops the timer; safe outside the scene tree; does not emit the timeout signal. |

`TimerProcessCallback`: `TIMER_PROCESS_PHYSICS = 0` ("Update the timer every physics process frame"), `TIMER_PROCESS_IDLE = 1` ("Update the timer every process (rendered) frame"). The `timeout` signal is emitted when the timer reaches the end.

## Common Failure Modes & Practical Fixes

| Symptom | Documented cause | Fix |
|---|---|---|
| A manually created tween never animates | Tweens created with Tween.new() are invalid and can't be used for tweening values | Create it with SceneTree.create_tween() or Node.create_tween(). |
| Steps fire one after another when you wanted overlap | Tweeners are executed one after another by default | Call parallel() before the next tweener, or set_parallel(true); use chain() to return to sequential. |
| Timer keeps firing instead of running once | one_shot defaults to false, so the timer automatically restarts | Set one_shot = true before start(). |
| Timer ends inconsistently at short waits | Timers process once per physics or process frame; noticeable below roughly 0.05 seconds | Write your own code for very short timers, per the docs. |
| finished never fires on a looping tween | finished is never emitted when the Tween is set to infinite looping | Use loop_finished for each completed loop instead. |
| autostart seems ignored | After the timer enters the tree, autostart is automatically set to false | Set autostart before adding the timer to the tree, or just call start() manually. |
| start() does not resume a paused timer | This method does not resume a paused timer | Set paused back to false; for Tween objects, play() resumes a paused or stopped tween. |
| stop() produces no timeout | Calling stop() does not emit the timeout signal | Manually emit $Timer.timeout.emit() after calling stop(). |
| Dynamically built tween errors when empty | A tween can end up empty when tweeners are added dynamically | Check has_tweeners(); killing an empty tween before it starts prevents errors. |
| Timer speed drifts with game speed | Timers are affected by Engine.time_scale | Set ignore_time_scale = true to update with real, elapsed time. |

## Sources

- [Tween class reference -- official Godot 4 documentation, RST source, master branch](https://raw.githubusercontent.com/godotengine/godot-docs/master/classes/class_tween.rst) -- accessed 2026-12-17
- [Timer class reference -- official Godot 4 documentation, RST source, master branch](https://raw.githubusercontent.com/godotengine/godot-docs/master/classes/class_timer.rst) -- accessed 2026-12-17

*Published by AllieCat Productions (online digital publishing & tools).*
