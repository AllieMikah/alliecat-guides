---
title: "Godot 4 CharacterBody2D Physics Guide: move_and_slide(), Delta Scaling & Collision Layers vs Masks"
date: "2026-12-17"
lane: "16"
slug: "godot4-characterbody-physics-move-and-slide-collision-layers-guide"
author: "AllieCat Productions"
description: "Build Godot 4 CharacterBody2D movement with move_and_slide(), delta scaling, motion modes, floor angles, and collision layers vs masks explained."
tags: ["godot", "godot4", "gdscript", "characterbody2d", "physics", "platformer", "gamedev"]
draft: false
categories: ["Game Dev Mechanics"]
review_passes: 3
---

# Godot 4 CharacterBody2D Physics Guide: move_and_slide(), Delta Scaling & Collision Layers vs Masks

CharacterBody2D is the node Godot 4 uses for player-controlled movement. The official tutorial states the core rule plainly: "When moving a CharacterBody2D, you should not set its position property directly. Instead, you use the move_and_collide() or move_and_slide() methods." This guide covers how `move_and_slide()` works with delta, how `motion_mode` changes behavior, and how `collision_layer` and `collision_mask` decide what your body actually collides with. All quotes come from the official Godot stable documentation, accessed 2026-12-17.

## Quick Copy-Paste Summary

The whole platformer controller in one block. Note the two Godot 4 specifics: `delta` is applied to gravity only, and `move_and_slide()` takes zero arguments.

```gdscript
extends CharacterBody2D

@export var speed := 300.0
@export var jump_speed := -400.0
@export var gravity := 980.0

func _physics_process(delta: float) -> void:
    # Add the gravity. Only acceleration gets multiplied by delta.
    if not is_on_floor():
        velocity.y += gravity * delta

    # Handle Jump. "ui_accept" is a built-in action, so this runs in a
    # fresh project; map a custom "jump" action in Project Settings >
    # Input Map for a real game.
    if Input.is_action_just_pressed("ui_accept") and is_on_floor():
        velocity.y = jump_speed

    # Get the input direction.
    var direction := Input.get_axis("ui_left", "ui_right")
    velocity.x = direction * speed

    # Zero arguments: move_and_slide() reads the velocity property itself.
    move_and_slide()
```

The key facts in one place:

- Movement belongs in `_physics_process(delta)`. The docs warn: "You should handle physics body movement in the _physics_process() callback."
- `velocity` is documented as "the body's velocity vector in pixels per second", and "move_and_slide() will modify this value automatically when colliding."
- `move_and_slide()` takes no arguments in Godot 4. Its one-argument cousin is different: `move_and_collide()` "takes one required parameter: a Vector2 indicating the body's relative movement. Typically, this is your velocity vector multiplied by the frame timestep (delta)."
- `collision_layer` describes "the layers that the object appears in. By default, all bodies are on layer 1." `collision_mask` describes "what layers the body will scan for collisions. If an object isn't in one of the mask layers, the body will ignore it. By default, all bodies scan layer 1."
- "Each CollisionObject2D has 32 different physics layers it can interact with."

## Step-by-Step Walkthrough

**Step 1: Add the node and stop touching position.** Put a CharacterBody2D in the scene. From the tutorial: "When moving a CharacterBody2D, you should not set its position property directly. Instead, you use the move_and_collide() or move_and_slide() methods. These methods move the body along a given vector and detect collisions."

**Step 2: Do movement in `_physics_process()`, not `_process()`.** The docs are explicit: "You should handle physics body movement in the _physics_process() callback." The callback hands you `delta`, the frame timestep, which you need for acceleration and gravity.

**Step 3: Treat velocity as pixels per second.** The `velocity` property "represents the body's velocity vector in pixels per second. move_and_slide() will modify this value automatically when colliding." Because the unit is per-second and `move_and_slide()` consumes it per physics step, you multiply `delta` into acceleration and gravity terms, not into the pre-call velocity. The official platformer example does exactly this: gravity enters as `velocity += get_gravity() * delta`, then `move_and_slide()` is called with zero arguments. The official Godot 4 platformer template wraps that gravity term in `if not is_on_floor():` so downward velocity does not accumulate while grounded -- the quick-start block above follows the template.

**Step 4: Call `move_and_slide()` with zero arguments.** "The move_and_slide() method is intended to simplify the collision response in the common case where you want one body to slide along the other. It is especially useful in platformers or top-down games, for example." The docs frame `move_and_slide()` as a special case of the more general `move_and_collide()`: their comparison snippet pairs `var collision = move_and_collide(velocity * delta)` with a manual `velocity = velocity.slide(collision.get_normal())` line, and that pair produces the same response as a bare `move_and_slide()`. In other words, `move_and_slide()` wraps the multi-step slide response so you do not have to write the slide math manually around `move_and_collide()`. The docs add that `move_and_slide()` "may also recalculate the kinematic body's velocity several times in a loop as, to produce a smooth motion, it moves the character and collides up to five times by default."

**Step 5: Pick your `motion_mode`.** The tutorial: "motion_mode - default value: MOTION_MODE_GROUNDED. This property is typically used to distinguish between side-scrolling and top-down movement. When using the default value, you can use the is_on_floor(), is_on_wall(), and is_on_ceiling() methods to detect what type of surface the body is in contact with, and the body will interact with slopes. When using MOTION_MODE_FLOATING, all collisions will be considered "walls"." The class reference gives the enum values: "MotionMode MOTION_MODE_GROUNDED = 0 -- Apply when notions of walls, ceiling and floor are relevant. In this mode the body motion will react to slopes (acceleration/slowdown). This mode is suitable for sided games like platformers." and "MotionMode MOTION_MODE_FLOATING = 1 -- Apply when there is no notion of floor or ceiling. All collisions will be reported as on_wall. In this mode, when you slide, the speed will always be constant. This mode is suitable for top-down games."

**Step 6: Tune orientation and slope behavior.** `up_direction` "allows you to define what surfaces the engine should consider being the floor. Its value lets you use the is_on_floor(), is_on_wall(), and is_on_ceiling() methods to detect what type of surface the body is in contact with. The default value means that the top side of horizontal surfaces will be considered "ground"." For slopes, `floor_max_angle` has a "default value: 0.785398 (in radians, equivalent to 45 degrees)" and "is the maximum angle before a surface is no longer considered a "floor."" The class reference adds `get_floor_angle()`, which "returns the floor's collision angle at the last collision point according to up_direction, which is Vector2.UP by default. This value is always positive and only valid after calling move_and_slide() and when is_on_floor() returns true."

**Step 7: Read collisions after the move.** "it's possible to have multiple collisions occur, as the slide response is calculated. To process these collisions, use get_slide_collision_count() and get_slide_collision()". The docs snippet iterates them:

```gdscript
move_and_slide()
for i in get_slide_collision_count():
    var collision = get_slide_collision(i)
    print("I collided with ", collision.get_collider().name)
```

**Step 8: Set layers and masks.** Each body has 32 physics layers available. `collision_layer` is which layers the body appears in; `collision_mask` is which layers the body scans for collisions. A body only sees objects that are in one of its mask layers. Layer names can be assigned in "Project Settings > Layer Names > 2D Physics" so the bitfields stay readable.

## Collision Layer vs Mask and Motion Mode Reference Table

| Item | Default | What it controls | Documented behavior |
| --- | --- | --- | --- |
| collision_layer | all bodies on layer 1 | The layers the object appears in | "This describes the layers that the object appears in." |
| collision_mask | all bodies scan layer 1 | The layers the body scans for collisions | "If an object isn't in one of the mask layers, the body will ignore it." |
| motion_mode | MOTION_MODE_GROUNDED | Side-scrolling vs top-down handling | GROUNDED uses is_on_floor(), is_on_wall(), is_on_ceiling() and interacts with slopes; FLOATING treats all collisions as walls |
| MOTION_MODE_GROUNDED | enum value 0 | Platformer-style movement | "the body motion will react to slopes (acceleration/slowdown)" |
| MOTION_MODE_FLOATING | enum value 1 | Top-down movement | "All collisions will be reported as on_wall" and "the speed will always be constant" when sliding |
| up_direction | Vector2(0, -1) | Which surfaces count as floor | "The default value means that the top side of horizontal surfaces will be considered "ground"." |
| floor_max_angle | 0.785398 rad (45 degrees) | Slope limit for floor status | "the maximum angle before a surface is no longer considered a "floor."" |

## Common Godot 4 Physics Failure Modes Table

| Failure mode | What happens | Fix |
| --- | --- | --- |
| Multiplying velocity by delta before move_and_slide() | Movement crawls because velocity gets scaled twice across the frame and the step | Call move_and_slide() with zero arguments; multiply delta into acceleration and gravity only |
| Moving in _process() instead of _physics_process() | Movement decouples from the physics step and collision timing drifts | Move the code into _physics_process(delta) |
| Reading is_on_floor() before the first move_and_slide() | No contact data exists yet, so floor checks return false even while standing | Call move_and_slide() first; get_floor_angle() is "only valid after calling move_and_slide() and when is_on_floor() returns true" |
| collision_mask missing the target layer | The body ignores objects it should hit | Add the target layer to collision_mask; remember mask means "what layers the body will scan for collisions" |
| Setting position directly | Collisions along the move are bypassed | Use move_and_slide() or move_and_collide() as the tutorial instructs |
| Wrong motion_mode for the game style | A top-down game gets floor logic it does not want, or a platformer loses slope behavior | GROUNDED for platformers, MOTION_MODE_FLOATING for top-down games |
| Forgetting slide collisions after a move | Only the first collision gets handled when several occurred | Iterate with get_slide_collision_count() and get_slide_collision(i) |

## Sources

- https://docs.godotengine.org/en/stable/tutorials/physics/using_character_body_2d.html (accessed 2026-12-17)
- https://docs.godotengine.org/en/stable/tutorials/physics/physics_introduction.html (accessed 2026-12-17)
- https://docs.godotengine.org/en/stable/classes/class_characterbody2d.html (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
