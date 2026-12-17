---
title: "Unreal Engine 5 Enhanced Input System Guide: Input Actions, Mapping Contexts, Triggers & Modifiers"
date: "2026-12-17"
lane: "04"
slug: "ue5-enhanced-input-actions-mapping-contexts-triggers-guide"
author: "AllieCat Productions"
description: "Build Unreal Engine 5 Enhanced Input: actions, mapping contexts, triggers and modifiers, with copy-paste C++ setup and reference tables for UE 5.9."
tags: ["unreal-engine", "ue5", "enhanced-input", "input-system", "gamedev"]
draft: false
categories: ["Game Optimization"]
review_passes: 3
---

# Unreal Engine 5 Enhanced Input System Guide: Input Actions, Mapping Contexts, Triggers & Modifiers

Documented against the Epic Games page "Enhanced Input in Unreal Engine" from the Unreal Engine 5.9 documentation (accessed 2026-12-17; the page as served that day is titled "Enhanced Input in Unreal Engine | Unreal Engine 5.9 Documentation", so the modifier names and examples below are anchored to the 5.9 docs -- readers on UE 5.5/5.6 should expect naming or example differences). Every quote below comes from that page. Anything marked as practical convention is workshop habit layered on top of the documented behavior, not a documented requirement.

## Quick Copy-Paste Summary / Deliverable

- The Enhanced Input system has four main concepts: Input Actions, Input Mapping Contexts, Input Modifiers, and Input Triggers.
- Value types: "Boolean actions have a simple bool value, an Axis1D is a float value, an Axis2D is an FVector2D, and Axis3D is a whole FVector." In the editor's value-type dropdown the bool type shows as "Digital (bool)" -- practical convention: the docs text itself just says bool/Boolean actions.
- Mapping contexts stack by priority: "If you have multiple contexts mapped to the same Input Action, then, when the Input Action is triggered, the context with the highest priority will be considered and the others ignored."
- Trigger states you can bind to: Started, Ongoing, Triggered, Completed, and Canceled. "You can bind to specific states in both C++ and Blueprint."
- Modifiers pre-process raw input: "Input Modifiers are pre-processors that alter the raw input values that UE receives before sending them on to Input Triggers."
- Custom modifiers: subclass UInputModifier and override ModifyRaw_Implementation, or create a Blueprint Child Class using Input Modifier as the parent.

## Exact Configuration / Step-by-Step Walkthrough

### Step 1: Create your Input Actions

Input Actions are data assets, not code identifiers: "Input Actions are the conceptual equivalent to Action and Axis mapping names, except they are data assets. Each Input Action should represent something that the user can do, like 'Crouch' or 'Fire Weapon'." One action per discrete player intent. "You can add Input Listeners in either Blueprints or C++ when the Input Action's state changes."

### Step 2: Pick the right value type per action

- On/off inputs (jump, crouch, fire): bool actions. "You should use bool actions for inputs that have an on or off state. This is the equivalent of the older Action mappings in the legacy input system."
- Single continuous axes (mouse X, throttle): Axis1D (float).
- Thumbsticks and 2D vectors: Axis2D (FVector2D). The docs recommend 2D axis actions "for controls like gamepad thumbstick values."
- Full 3D directions: Axis3D (FVector).

### Step 3: Add the mapping context with a priority (C++)

The documented setup path gets the Enhanced Input subsystem off the local player and registers the context with an explicit priority:

```cpp
if (ULocalPlayer* LocalPlayer = Cast<ULocalPlayer>(Player))
{
    if (UEnhancedInputLocalPlayerSubsystem* InputSystem = LocalPlayer->GetSubsystem<UEnhancedInputLocalPlayerSubsystem>())
    {
        if (!InputMapping.IsNull())
        {
            InputSystem->AddMappingContext(InputMapping.LoadSynchronous(), Priority);
        }
    }
}
```

Practical convention: this typically lives in SetupPlayerInputComponent (the accessed page shows the snippet under "In your cpp" without naming the enclosing function). Priority decides which context wins when several map the same action: the highest-priority context "will be considered and the others ignored." The docs' example use case is a character who can swim, walk, and drive vehicles carrying multiple Input Mapping Contexts.

### Step 4: Bind actions to trigger events (C++)

```cpp
void AFooBar::SetupPlayerInputComponent(UInputComponent* PlayerInputComponent)
{
    UEnhancedInputComponent* Input = Cast<UEnhancedInputComponent>(PlayerInputComponent);
    // You can bind to any of the trigger events here by changing the "ETriggerEvent" enum value
    Input->BindAction(AimingInputAction, ETriggerEvent::Triggered, this, &AFooBar::SomeCallbackFunc);
}
```

Practical note: `Cast<UEnhancedInputComponent>` returns nullptr when the project's InputComponent is not an Enhanced Input component, so copy-paste readers should guard the pointer before binding, e.g. `if (UEnhancedInputComponent* Input = Cast<UEnhancedInputComponent>(PlayerInputComponent)) { ... }`, to avoid a null dereference.

The callback receives an FInputActionInstance, which carries the current value and trigger state. Swap ETriggerEvent::Triggered for Started, Completed, or Canceled to change when your callback fires.

### Step 5: Add modifiers and triggers

Modifiers run before triggers: "Input Modifiers are useful for applying sensitivity settings, smoothing input over multiple frames, or changing how input behaves based on the state of the player." The plugin ships modifiers "to perform tasks like changing the order of axes, implementing 'dead zones', and converting axial input to world space."

The documented modifier signature:

```cpp
virtual FInputActionValue ModifyRaw_Implementation(const UEnhancedPlayerInput* PlayerInput, FInputActionValue CurrentValue, float DeltaTime) override
```

"You can make your own Input Modifiers in C++ or Blueprints by creating a subclass of the UInputModifier class and overriding the ModifyRaw_Implementation function." In Blueprint: create a Child Class with Input Modifier as the parent, then "navigate to My Blueprint > Functions > Override and from the dropdown menu select the Modify Raw function." The output parameter is an Input Action Value containing three float values, much like a Vector. The value you return from Modify Raw "will go to the next Input Modifier, if there is one, or to the first Input Trigger."

The docs' worked WASD example shows the two named modifiers in action: W maps to Positive Y-Axis via Swizzle Input Axis Values (YXZ or ZXY), A maps to Negative X-Axis via Negate, S maps to Negative Y-Axis via Negate plus Swizzle Input Axis Values, and D stays Positive X-Axis with no modifier. Practical convention for sensitivity: a Scalar-style modifier that multiplies the incoming value by a constant is the standard way to expose a sensitivity slider; the accessed overview page does not name a Scalar modifier, so treat this line as convention, not a quote.

## Reference Tables

### Core concepts

| Concept | Documented definition | Practical use |
| --- | --- | --- |
| Input Actions | "the communication link between the Enhanced Input system and your project's code"; data assets representing things the user can do | One action per player intent: Crouch, Fire Weapon, Aiming |
| Input Mapping Contexts | Contexts map input devices to actions and carry a priority | One context per stance/vehicle mode; highest priority wins on conflicts |
| Input Modifiers | "pre-processors that alter the raw input values that UE receives before sending them on to Input Triggers" | Sensitivity, dead zones, axis reordering, smoothing |
| Input Triggers | Evaluate raw values into state events; bindable in C++ and Blueprint | Press-and-hold, double-tap, press-and-release behaviors |

### Input Action value types

| Value type | Underlying value | When to use |
| --- | --- | --- |
| Boolean (bool) -- shown as "Digital (bool)" in the editor dropdown (practical convention; not named on the accessed page) | simple bool value | On/off inputs; equivalent of legacy Action mappings |
| Axis1D | float value | Single continuous axis: mouse X, throttle, zoom |
| Axis2D | FVector2D | Thumbsticks and 2D vector controls |
| Axis3D | whole FVector | Full 3D direction input |

### Trigger states

| State | Documented meaning |
| --- | --- |
| Started | "An event occurred that began trigger evaluation. For example, the first press of a 'Double tap' trigger will call the 'Started' state once." |
| Ongoing | "The trigger is still being processed. For example, a 'Press and hold' action is ongoing while the user is holding down the button before the specified duration is reached. Depending on the triggers, this event will fire every tick while the action is evaluated once it receives an input value." |
| Triggered | "The action was triggered. This means that it has completed the evaluation of all trigger requirements. For example, a 'Press and Release' trigger is sent when the user releases the key." |
| Completed | "The trigger evaluation process is completed." |
| Canceled | "The triggering was canceled. For example, a user lets go of a button before a 'Press and Hold' action can be triggered." |

### Modifiers and mechanisms

| Modifier / mechanism | What it does |
| --- | --- |
| Negate | Makes input register as negative; the WASD example maps A (Left) to Negative X-Axis |
| Swizzle Input Axis Values | Reorders axes (YXZ or ZXY); the WASD example maps W (Up) to Positive Y-Axis |
| Dead zones | Documented as a modifier task: modifiers perform tasks like implementing "dead zones" |
| Sensitivity / smoothing | Modifiers are useful for applying sensitivity settings and smoothing input over multiple frames |
| Custom modifier | Subclass UInputModifier and override ModifyRaw_Implementation, or use a Blueprint child class |
| Scalar-style scaling | Practical convention: multiply the value by a constant for a sensitivity slider; not named on the accessed page |

## Common Failure Modes & Practical Fixes

1. Nothing fires. Check that SetupPlayerInputComponent actually reaches the AddMappingContext call: the documented path is GetSubsystem<UEnhancedInputLocalPlayerSubsystem>() on the local player, then AddMappingContext(mapping, Priority). A context that was never added never activates.
2. Two contexts fighting over one action. Documented behavior: the highest-priority context is considered and the others are ignored. Fix by adjusting priority numbers or splitting the actions so each context owns distinct actions.
3. Callbacks fire at the wrong moment. "Often, you will use the 'Triggered' state" -- if your ability should start on press rather than on full evaluation, bind ETriggerEvent::Started instead; use Completed or Canceled for cleanup paths.
4. Input feels floaty or has stick drift. Add a dead-zone style modifier or a sensitivity modifier; this is exactly the documented job of modifiers ("implementing 'dead zones'", "applying sensitivity settings").
5. Bool actions behaving like axes or vice versa. Match the value type to the input: bool for on/off states, Axis1D/Axis2D/Axis3D for continuous control. The value type determines the value your callback receives.
6. Custom modifier not taking effect. Verify you overrode Modify Raw (Blueprint: My Blueprint > Functions > Override > Modify Raw) and that you return an Input Action Value -- the returned value chains into the next modifier or the first trigger.

## Sources

- Epic Games, "Enhanced Input in Unreal Engine", Unreal Engine 5.9 documentation: https://dev.epicgames.com/documentation/en-us/unreal-engine/enhanced-input-in-unreal-engine (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
