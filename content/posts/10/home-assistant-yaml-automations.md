---
title: "Home Assistant Automations Worth Copying: 6 Clean YAML Patterns Using Triggers, Conditions & Modes"
date: "2026-12-16"
lane: "10"
slug: "home-assistant-yaml-automations"
author: "AllieCat Productions"
description: "Six copy-paste Home Assistant automation YAML patterns using current triggers, conditions and modes syntax, plus one failure-modes fixes table."
tags: ["home-assistant", "automation", "yaml", "smart-home", "self-hosted"]
draft: false
categories: ["Smart Home Utility"]
review_passes: 3
---

# Home Assistant Automations Worth Copying: 6 Clean YAML Patterns Using Triggers, Conditions & Modes

Home Assistant automations are three lists: `triggers:`, `conditions:`, and `actions:`. A trigger starts a run, a condition gates it, and an action makes something happen. The syntax you see in older guides is stale -- `service:` became `action:` in Home Assistant 2024.8, and `platform:` became `trigger:` in 2024.10, when the top-level keys also went plural. This guide gives you six clean, copy-paste patterns built on the current syntax, plus the mode table that decides what happens when an automation fires twice before it finishes.

All entity names below are generic placeholders (`light.hallway`, `binary_sensor.front_door`, `climate.living_room`, `sensor.utility_power`, `person.alice`, `person.bob`). Swap in your own entities; nothing here assumes a specific home layout.

## Quick Copy-Paste Summary / Deliverable

The `mode:` key decides what happens when a new trigger fires while a run is already active. Most of the time the default is what you want; the others exist for special cases.

| mode | Behavior | Notes |
| --- | --- | --- |
| `single` | Does not start a new run while the automation is running; logs a warning. | This is the default. Warning text: `Already running`. |
| `restart` | Stops the current run -- including any running delay or wait -- and starts a new run. | Only restarts if the conditions are met. |
| `queued` | Starts the new run after all previous runs have finished, in the order they were started. | Supports `max` (default 10, minimum 2). The limit includes the running run plus the runs waiting in the queue. |
| `parallel` | Starts a new, independent run right away, next to the previous runs. | Supports `max` (default 10, minimum 2). When the limit is hit, the new run does not start and Home Assistant logs `Maximum number of runs exceeded`. |

Two practical notes from the modes docs: when Home Assistant restarts (for example, to install an update), all runs stop and any in-progress delay or `For at least` wait is lost -- a timer helper keeps its remaining time across a restart. And if you want an automation to run at most once every few minutes even when it fires more often, use `single` mode with a delay at the end.

## Exact Configuration / Step-by-Step Walkthrough

First, make sure `configuration.yaml` includes the automation file:

```yaml
# The configuration required for the UI to work
automation: !include automations.yaml
```

`automations.yaml` is always a list. Each entry starts with a line beginning `-`, typically `- id:` or `- alias:`. The `id:` is required for the editor to work; automations created in the editor get one automatically. Optional extras you can add per automation: `initial_state: false` (starts disabled) and `trace: stored_traces: 10` (keeps the last 10 run traces for debugging). Every snippet below is a bare `automations.yaml` list item: it starts with `-` at column 0. Pasted under an `automation:` block in `configuration.yaml` (instead of via `!include`), indent the whole item two spaces further.

**Pattern 1 -- Time trigger with weekday and state conditions.** Run at a set time, but only on weekdays and only when the front door is shut:

```yaml
- id: morning_hallway_light
  alias: "Hallway light on weekday mornings"
  triggers:
    - trigger: time
      at: "07:00:00"
  conditions:
    - condition: time
      weekday:
        - mon
        - tue
        - wed
        - thu
        - fri
    - condition: state
      entity_id: binary_sensor.front_door
      state: "off"
  actions:
    - action: light.turn_on
      target:
        entity_id: light.hallway
      data:
        brightness_pct: 40
```

**Pattern 2 -- Numeric state trigger on an attribute.** Fire when the sun elevation drops below a threshold, gated by a reading from another sensor:

```yaml
- id: exterior_light_when_dark
  alias: "Exterior light when it is properly dark"
  triggers:
    - trigger: numeric_state
      entity_id: sun.sun
      attribute: elevation
      below: -4.0
  conditions:
    - condition: numeric_state
      entity_id: sensor.utility_power
      above: 0
  actions:
    - action: switch.turn_on
      target:
        entity_id: switch.exterior_lighting
```

**Pattern 3 -- State trigger across multiple entities.** Fire when any of several people arrive home, then check again that someone is actually home within an evening window (`person.alice` and `person.bob` are example placeholder people -- replace with your own):

```yaml
- id: evening_lights_on_arrival
  alias: "Lights on in the evening when someone is home"
  triggers:
    - trigger: state
      entity_id:
        - person.alice
        - person.bob
      to: "home"
  conditions:
    - condition: state
      entity_id:
        - person.alice
        - person.bob
      match: any
      state: "home"
    - condition: time
      after: "16:00:00"
      before: "23:00:00"
  actions:
    - action: light.turn_on
      target:
        entity_id:
          - light.living_room
          - light.hallway
```

**Pattern 4 -- Sun trigger with an offset.** Fire 45 minutes before sunset:

```yaml
- id: porch_light_sunset_offset
  alias: "Porch light 45 minutes before sunset"
  triggers:
    - trigger: sun
      event: sunset
      offset: "-00:45:00"
  actions:
    - action: light.turn_on
      target:
        entity_id: light.porch
```

**Pattern 5 -- Queued mode with a max.** For a device that cannot handle several commands at once, queue the runs and cap them:

```yaml
- id: thermostat_queue
  alias: "Thermostat adjustments run one at a time"
  mode: queued
  max: 3
  triggers:
    - trigger: numeric_state
      entity_id: sensor.utility_power
      above: 500
    - trigger: numeric_state
      entity_id: sensor.utility_power
      below: 100
  actions:
    - action: climate.set_temperature
      target:
        entity_id: climate.living_room
      data:
        temperature: 21
```

**Pattern 6 -- Event and MQTT triggers with shared variables.** Combine a custom event and an MQTT topic in one automation, defining the topic once via `trigger_variables`:

```yaml
- id: ac_control_combined
  alias: "AC control from events and MQTT"
  trigger_variables:
    ac_topic: "living_room/switch/ac"
  triggers:
    - trigger: event
      event_type: "my_custom_event"
    - trigger: mqtt
      topic: "{{ ac_topic }}"
      id: ac_on
  actions:
    - action: climate.set_hvac_mode
      target:
        entity_id: climate.living_room
      data:
        hvac_mode: "cool"
```

*Device note: `hvac_mode: "cool"` works only on climate entities that list `cool` in their supported `hvac_modes` (a heating-only thermostat will reject it -- substitute `heat` or `off` to match your device).*

A few mechanics worth knowing while you copy these:

- Each trigger, condition, and action is a list item, so prefix entries with `-`. Within those lists the per-item keys stay singular: `trigger:`, `condition:`, `action:`.
- Do not mix old and new keys in the same place -- an automation cannot have both `trigger:` and `triggers:`. When copying an older example, check which key style it uses.
- An automation with several conditions runs them all; every one must be met. To combine them differently, use the And, Or, and Not blocks, or If-then/Choose for branching.
- Every action step can carry an `alias:` -- the name the editor and the run trace show for that step.
- In scripts, the same steps go under `sequence:` instead of `actions:`. With a single step you can leave out the list.
- You can disable one trigger without disabling the automation with `enabled: false` on that trigger.
- Conditions check the state once, at the moment the trigger reacts. If the state changes right after the check, the condition is not re-checked.

Syntax checked against the official Home Assistant documentation on 2026-12-16: `home-assistant.io/docs/automation/yaml/`, `home-assistant.io/docs/automation/trigger/`, `home-assistant.io/triggers/time/`, `home-assistant.io/triggers/numeric_state/`, `home-assistant.io/triggers/mqtt/`, `home-assistant.io/triggers/event/`, `home-assistant.io/docs/automation/condition/`, `home-assistant.io/conditions/time/`, `home-assistant.io/docs/automation/modes/`, `home-assistant.io/actions/climate.set_hvac_mode/`, and `home-assistant.io/docs/scripts/`.

## Common Failure Modes & Practical Fixes

| Failure | Cause | Fix | Source |
| --- | --- | --- | --- |
| Automation silently does nothing after copying an old guide | Old guides use `service:` and `platform:`; those keys were renamed to `action:` (2024.8) and `trigger:` (2024.10) | Use the plural top-level keys `triggers:`/`conditions:`/`actions:` with singular per-item keys; never mix old and new keys in the same place | This guide |
| Trigger does not fire after a restart | A threshold that is already passed when the trigger is set up does not make the automation react; triggers react to changes, not states | Wait for the next actual change, or add a second trigger for the other direction (for example one trigger for entering and one for leaving) | This guide |
| A long delay disappears after a Home Assistant restart | All runs stop on restart; in-progress delays and `For at least` waits are lost | Use a timer helper -- it keeps its remaining time across a restart | This guide |
| Runs get dropped with `Maximum number of runs exceeded` | Queued or parallel mode hit its `max` limit | Raise `max`, or reduce how often the automation fires; in `single` mode the maximum is effectively 1 | This guide |
| Condition seems ignored | Conditions are checked once, when the trigger reacts; they are not re-checked when state changes later | Reorder so the check happens as late as possible, or move the logic into the trigger | This guide |
| Editor cannot manage the automation | `automations.yaml` entries are missing the required `id:` | Add a unique `id:` to each entry; editor-created automations get one automatically | This guide |
| Lights turn on but something feels off | All conditions must be met; with several conditions, one false condition stops the run | Split the logic into And/Or/Not blocks or If-then/Choose so the combination is explicit | This guide |

*Published by AllieCat Productions (online digital publishing & tools).*
