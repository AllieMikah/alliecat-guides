---
title: "Home Assistant Scripts, Scenes & Execution Modes Guide"
date: "2026-12-17"
lane: "10"
slug: "home-assistant-scripts-scenes-automation-modes-guide"
author: "AllieCat Productions"
description: "Copy-paste Home Assistant guide: script fields and sequences, single, restart, queued and parallel execution modes, scene snapshots, blueprints."
tags: ["home assistant", "scripts", "scenes", "automation", "yaml"]
draft: false
categories: ["Smart Home Utility"]
review_passes: 3
---

# Home Assistant Scripts, Scenes & Execution Modes Guide

Home Assistant gives you three reuse tools: scripts, scenes, and execution modes. A script is a saved list of steps that runs when you start it, from a dashboard, with Assist, or from an automation. A scene captures the states of a group of entities so you can restore them later. Execution modes decide what happens when something re-triggers while a run is still going. This guide walks through all of it with copy-paste YAML, taken from the official Home Assistant documentation (accessed 2026-12-17).

## Quick Copy-Paste Summary / Deliverable

A motion light script in `restart` mode, so every new motion trigger resets the timer instead of being dropped:

```yaml
script:
  motion_light:
    alias: Motion light
    mode: restart
    fields:
      minutes:
        name: Minutes
        selector:
          number:
            min: 1
            max: 60
        default: 5
    sequence:
      - action: light.turn_on
        target:
          entity_id: light.hallway
      - delay:
          minutes: "{{ minutes | int(5) }}"
      - action: light.turn_off
        target:
          entity_id: light.hallway
```

A temporary scene snapshot you create on the fly and restore later:

```yaml
automation:
  - alias: Save states before window opens
    triggers:
      - trigger: state
        entity_id: binary_sensor.window
        to: "on"
    actions:
      - action: scene.create
        data:
          scene_id: "before"
          snapshot_entities:
            - climate.thermostat
            - light.ceiling_lights
      - action: light.turn_off
        target:
          entity_id: light.ceiling_lights
  - alias: Restore states when window closes
    triggers:
      - trigger: state
        entity_id: binary_sensor.window
        to: "off"
    actions:
      - action: scene.turn_on
        target:
          entity_id: scene.before
```

## Exact Configuration / Step-by-Step Walkthrough

### Step 1: Write the script with fields, variables, and a mode

In YAML, each script has a key, such as `motion_light`. The key is also the name of the script's action, for example, `script.motion_light`. A script is a saved list of steps that runs when you start it, for example, from a dashboard, with Assist, or from an automation. Unlike an automation, a script has no triggers, so it doesn't start by itself.

The configuration variables that matter most:

- `alias` (string, optional): the name of the script.
- `variables` (map, optional, default `{}`): variables available in the templates of the script.
- `fields` (map, optional, default `{}`): the input fields of the script. Each field has a `name`, a `selector` that defines how the input is shown in the UI, and an `example` and `default`.
- `mode` (string, optional, default `single`): what happens when the script is started while it's still running: `single`, `restart`, `queued`, or `parallel`.
- `max` (integer, optional, default `10`): the maximum number of runs that can run or wait at the same time. Only for the `queued` and `parallel` modes. The minimum is `2`.
- `max_exceeded`: the log level of the message logged when `max` is exceeded. To turn off the message, use `silent`.
- `sequence` (list, required): the steps of the script.

Each script has an entity, for example, `script.motion_light`. Its state is `on` while the script is running, and `off` otherwise. The entity also carries `last_triggered`, `mode`, `current` (how many runs there are right now), `max` (only for `queued` and `parallel` modes), and `last_action`.

Documented requirement: script keys can only contain lowercase letters, numbers, and underscores (_). They can't be `reload`, `turn_on`, `turn_off`, or `toggle`, because those are the names of the script actions.

### Step 2: Call the script, and decide whether to wait

An automation can start a script when something happens, give the script's fields a value, or stop a script that is still running.

The docs' wake-up example calls the script's action directly, and because the automation runs the script itself, the script's field appears as an input in the action:

```yaml
automation:
  - alias: Hallway motion
    triggers:
      - trigger: state
        entity_id: binary_sensor.hallway_motion
        to: "on"
    actions:
      - action: script.motion_light
        data:
          minutes: 3
```

If you want to do other steps while the script runs, and still wait for it later, the docs' "Waiting for a script to finish in YAML" section gives the documented pattern: start it with `script.turn_on` and wait until its entity is off again:

```yaml
script:
  script_1:
    sequence:
      - action: script.turn_on
        target:
          entity_id: script.script_2
      # Perform some other steps here while the second script runs
      # Now wait for the second script to finish
      - wait_template: "{{ is_state('script.script_2', 'off') }}"
  script_2:
    sequence:
      - delay: 5
```

The docs list `script.turn_on` as the action that runs the sequence of actions defined in a script. The wait pattern has a documented benefit: "This way, the first script also isn't stopped if the second one fails."

### Step 3: Pick the right execution mode

Automation and script runs share the same four modes. The default mode is `single`: "Doesn't start a new run while the automation is running, and logs a warning. This is the default."

- `restart`: "Stops the current run, including a delay or a wait that is running, and starts a new run."
- `queued`: "Starts the new run after all previous runs have finished. The runs start in the order in which the automation was started."
- `parallel`: "Starts a new, independent run right away, next to the previous runs."

For the `queued` and `parallel` modes, you can set the maximum number of runs. In `queued` mode, the limit includes the run that is executing and the runs waiting in the queue. In `parallel` mode, it includes all runs executing at the same time. The default is 10, and the minimum is 2. When the automation starts while the maximum is reached, the new run doesn't start. For the `single` mode, the maximum is effectively 1.

When a new run can't start, Home Assistant logs a warning. In the `single` mode, the warning is `Already running`. In the `queued` and `parallel` modes, it is `Maximum number of runs exceeded`. You can change that warning with the `max_exceeded` option, and use `silent` to not log the message at all.

| Mode | What happens on a new start | Run limit | Warning when the limit is hit |
| --- | --- | --- | --- |
| single | Doesn't start a new run while the automation is running, and logs a warning | Effectively 1, per the docs | Already running |
| restart | Stops the current run, including a delay or a wait that is running, and starts a new run | Practical summary: `max` is documented as "Only for the queued and parallel modes", so restart carries no run limit | Practical summary: no documented warning for restart; the old run is replaced |
| queued | Starts after all previous runs have finished, in start order | max option, default 10, minimum 2 | Maximum number of runs exceeded |
| parallel | Starts a new, independent run right away, next to previous runs | max option, default 10, minimum 2 | Maximum number of runs exceeded |

Two documented examples worth copying: a throttled automation uses `single` mode with a delay at the end and `max_exceeded: silent` so ignored starts stay quiet; a queued automation uses `mode: queued` with `max: 25` for a device that can't handle several commands at the same time.

One caveat that bites everyone: when Home Assistant restarts, for example to install an update, all runs stop. A delay, a wait, or a trigger duration such as `For at least` that was in progress is lost. The automation doesn't continue after the restart. A documented workaround is to replace a long delay with a timer helper, which keeps its remaining time across a restart.

### Step 4: Use scenes, including snapshots created on the fly

A scene doesn't have an `on` or `off` state. Activating a scene sets the states of its entities, and the state of a scene entity is the date and time when the scene was last activated.

The scene actions that matter:

- `scene.turn_on`: activates a scene.
- `scene.create`: creates a new scene on the fly.
- `scene.delete`: deletes a scene that was created on the fly.
- `scene.reload`: reloads the scenes from the YAML configuration.
- `scene.apply`: activates a set of entity states without defining a scene first.

The window example in Quick Copy-Paste Summary follows the documented pattern from the Scenes integration page: when the window opens, one automation saves the current states of the entities with `scene.create` and a `snapshot_entities` list, then turns the lights off; when the window closes, a second automation runs `scene.turn_on` on `scene.before` to restore them.

Two practical gotchas from the docs: reloading also removes the scenes that you created with the `scene.create` action, so recreate your snapshot after a reload; and `entities` and `snapshot_entities` must not overlap, or you get the error "entities and snapshot_entities must not overlap".

### Step 5: Promote a repeated pattern into a blueprint

Blueprints are the easiest way to add automations, scripts, or template entities to your Home Assistant. A blueprint is a configuration where some parts have been left blank, ready for you to fill in. That way, the same blueprint can be reused: you can use that same blueprint twice, once for the hallway and once for the bathroom, and end up with two completely independent automations that each behave the way you configured them.

Practical convention for deciding when to promote: if you have copied the same automation or script shape more than twice and only the entity names change, turn it into a blueprint with input selectors for the entities and thresholds. Automations inherit from the blueprint they were built on, so if the blueprint is updated, all automations using it pick up the change the next time Home Assistant reloads them. For almost any common use case there is already a community blueprint: motion-activated lights, low-battery notifications, holiday lighting, presence-based heating, and many more.

## Common Failure Modes & Practical Fixes

| Failure | Why it happens | Fix |
| --- | --- | --- |
| A re-trigger is dropped while the script is still running | `single` mode does not start a new run while running | Use `mode: restart` so each trigger stops the current run and starts fresh |
| Runs pile up without bound | `queued` or `parallel` without a sensible `max` | Set `max` (default 10, minimum 2); silence the log message with `max_exceeded: silent` |
| The calling automation continues before the script finishes | `script.turn_on` starts the script and returns right away, so the automation moves on | Use the docs' pattern: add `wait_template: "{{ is_state('script.name', 'off') }}"` after starting it |
| A temporary scene is missing after a reload | `scene.reload` removes scenes created with `scene.create` | Recreate the snapshot after reloading |
| "entities and snapshot_entities must not overlap" | The same entity appears in both lists | Keep the two lists disjoint |
| "The scene scene.my_scene is not created with action scene.create" | The scene entity id was never created on the fly | Run `scene.create` with that `scene_id` first |
| Script keys rejected or clashing with action names | Script keys must be lowercase letters, numbers, and underscores, and can't be `reload`, `turn_on`, `turn_off`, or `toggle` | Rename the script key |
| Long delays vanish after an update restart | All runs stop when Home Assistant restarts | Replace the long delay with a timer helper that keeps its remaining time |

## Sources

- Scripts integration: https://home-assistant.io/integrations/script/ (accessed 2026-12-17)
- Building blocks in automations and scripts: https://home-assistant.io/docs/automation/building-blocks/ (accessed 2026-12-17)
- Scene integration: https://home-assistant.io/integrations/scene/ (accessed 2026-12-17)
- Automation modes: https://home-assistant.io/docs/automation/modes/ (accessed 2026-12-17)
- About blueprints: https://home-assistant.io/docs/blueprint/ (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
