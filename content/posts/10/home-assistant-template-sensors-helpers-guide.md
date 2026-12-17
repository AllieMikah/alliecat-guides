---
title: "Home Assistant Template Sensors & Input Helpers Guide: Copy-Paste Modern YAML, Availability Guards & Unit Classes"
date: "2026-12-16"
lane: "10"
slug: "home-assistant-template-sensors-helpers-guide"
author: "AllieCat Productions"
description: "Home Assistant template sensors & input helpers: copy-paste modern YAML with availability guards, unit classes, triggers, and a failure-mode table."
tags: ["home-assistant", "template-sensor", "yaml", "jinja", "input-helpers", "smart-home"]
draft: false
categories: ["Smart Home Utility"]
review_passes: 3
---

# Home Assistant Template Sensors & Input Helpers Guide

Template sensors turn any Jinja expression into a first-class sensor, and input helpers give you manual switches and numeric setpoints without wiring a physical device. This guide uses the modern `template:` YAML exactly as the official Home Assistant documentation writes it, with availability guards and unit classes wired in from the start. Every URL cited here was live-checked on 2026-12-17 and returned HTTP 200.

## Quick Copy-Paste Summary / Deliverable

### 1. State-based template sensor with an availability guard

```yaml
template:
  - sensor:
      - name: "Living room power (rounded)"
        unique_id: living_room_power_rounded_sensor
        unit_of_measurement: "W"
        device_class: power
        state_class: measurement
        availability: "{{ has_value('sensor.living_room_plug_power') }}"
        state: >
          {{ states('sensor.living_room_plug_power') | float(0) | round(1, default=0) }}
```

The `availability` line is optional (docs: `availability` is Optional, default: true) and defines a template for the available state of the entity: the docs say a template returning True (or `"1"`, `"true"`, `"yes"`, `"on"`, `"enable"`, or a non-zero number) keeps the entity available, and any other value marks it unavailable. The docs' own guard example passes the entity id straight to `has_value` -- `has_value('switch.target')` -- and `has_value` returns false when the entity is missing, unavailable, or unknown, so the sensor goes unavailable cleanly when the source drops instead of leaking `unknown` into your history. One trap: the argument is the entity id, not the rendered state -- `states('sensor.x') | has_value` looks up an entity literally named after the state string (like `"42.5"`), which never exists, so the guard would read false forever.

### 2. Trigger-based template sensor (recomputed on a schedule)

```yaml
template:
  - triggers:
      - trigger: time_pattern
        hours: 3
        minutes: 0
    sensor:
      - name: "Office temperature"
        unit_of_measurement: "°C"
        device_class: temperature
        state_class: measurement
        state: >
          {{ states('sensor.office_temp') | float(0) | round(1, default=0) }}
```

Docs quote: each template block "can define entities of any of the supported types, and can contain optional update triggers." The docs' own example pairs `trigger: time_pattern` with `hours` and `minutes` to refresh a sensor on a schedule. Unit note: for `device_class: temperature` the valid `unit_of_measurement` strings are `°C`, `°F`, and `K` (the docs' own temperature example uses `"°C"`); a bare `"C"` trips the sensor unit-validation warning. The four `state_class` values are `measurement`, `measurement_angle`, `total`, and `total_increasing` -- there is no `measurement_increasing`.

### 3. Input helpers: `input_boolean` and `input_number`

```yaml
input_boolean:
  guest_mode:
    name: Guest mode
    initial: off
    icon: mdi:account-group

input_number:
  target_temp:
    name: Target temperature
    initial: 21
    min: 15
    max: 30
    step: 0.5
    unit_of_measurement: "°C"
```

Docs notes: `input_boolean` supports `name` (friendly name), `initial` (boolean, Optional), `icon`, and `restored`; with `default_config` enabled (the default), the helper entities are created automatically. `input_number` examples in the docs use `name`, `initial`, `min`, `max`, `step`, and an optional `unit_of_measurement` string. Naming helpers `guest_mode` / `target_temp` and wiring them into automations is a practical smart-home convention, not a Home Assistant requirement.

## Template Sensor Key Reference

| Key | Type | What the docs say |
|---|---|---|
| `name` | string | Friendly name of the sensor; appears in every docs example. |
| `unique_id` | string | Stable identifier for the sensor; used in the docs' availability example. |
| `state` | template | "Defines a template to get the state of the sensor. If the sensor is numeric, that is, it has a state_class or a unit_of_measurement, the state template must render to a number or to none." |
| `unit_of_measurement` | string | Optional; docs example uses `"Days"`. Pair it with `state_class` so the history graph treats the sensor as numeric. |
| `device_class` | string (Optional) | The docs' variables example is a binary_sensor alert and uses `device_class: problem` -- `problem` is a binary_sensor class (Problem on / OK off). Numeric `sensor` entities use classes like `power`, `temperature`, or `energy` instead. Note: `device_class`, `state_class`, and `last_reset` are not allowed inside the `attributes` map -- use the options with the same names instead. |
| `state_class` | string (Optional, default: None) | "The state_class of the sensor. This also displays the value based on the user profile number format setting and influences the graphical presentation in the history visualization." Four values: `measurement`, `measurement_angle`, `total`, `total_increasing` (the sensor docs call them Measurement, Measurement angle, Total, and Total increasing; there is no `measurement_increasing`). |
| `availability` | template (Optional, default: true) | "Defines a template to get the available state of the entity." Docs guard example: `{{ my_entity | has_value }}`. |
| `variables` | mapping | Define reusable values once; docs example sets `my_entity: sensor.watts` and reuses it in `availability`, `icon`, `name`, and `state`. |
| `triggers` | list | Optional update triggers per template block; docs example uses `trigger: time_pattern` with `hours`/`minutes`. |

Legacy syntax, straight from the docs: "The older format, with `platform: template` under a platform key such as `sensor:`, isn't supported anymore. If your configuration still uses it, Home Assistant shows a repair." Use the top-level `template:` form everywhere.

## Exact Configuration / Step-by-Step Walkthrough

1. Add a top-level `template:` block to your `configuration.yaml` (modern form -- no `platform:` key).
2. List sensors under `- sensor:` with `name`, `unique_id`, and the entity-specific options (`unit_of_measurement`, `device_class`, `state_class`).
3. Guard the source entity twice: `availability: "{{ has_value('source.entity') }}"` (the docs pass the entity id directly to `has_value`), and coerce inside `state` with `| float(0)` so a missing value becomes 0 instead of breaking the template.
4. Round with a fallback: `| round(1, default=0)` renders one decimal and falls back to 0 on bad input.
5. Add `input_boolean:` / `input_number:` blocks for manual helpers; both are created automatically when `default_config` is enabled.
6. Jinja building blocks used above, all from the official docs:
   - `states('sensor.office_temp')` returns the current state as a string.
   - `is_state('light.kitchen', 'on')` tests a state and returns a boolean (docs templating example).
   - `| float(0)` coerces to a float with a 0 default (docs template example).
   - `| round(1, default=0)` rounds with a fallback (docs example).
   - `has_value('sensor.x')` is the availability guard from the docs' sensor example; it takes the entity id and returns false when the entity is missing, unavailable, or unknown.

## Common Failure Modes & Practical Fixes

| Failure | Practical fix | Source |
|---|---|---|
| Numeric sensor renders `unknown` / `unavailable` as a string | Docs: when `state_class` or `unit_of_measurement` is set, the state template must render to a number or to none; wrap the source with `states(...) | float(0)` | home-assistant.io/integrations/template/ |
| Source entity drops and the sensor records a fake `0` spike in history | Add `availability: "{{ has_value('source.entity') }}"` so the sensor is cleanly marked unavailable when the source drops -- the availability guard does not stop unavailability, it makes it clean, and `float(0)` never records a fake zero | home-assistant.io/integrations/template/ |
| Old `platform: template` config stops loading | Docs: the older format isn't supported anymore and Home Assistant shows a repair; move to top-level `template:` keys | home-assistant.io/integrations/template/ |
| `round()` errors on non-numeric input | Use `round(1, default=0)` so bad input falls back to 0 | home-assistant.io/integrations/template/ |
| `initial` on an `input_boolean` rejects non-boolean values | `initial` is typed boolean (Optional); use `on` / `off` | home-assistant.io/integrations/input_boolean/ |
| Helper entities never appear | With `default_config` enabled (the default), helpers are created automatically; check that `default_config` is still present | home-assistant.io/integrations/input_boolean/ |
| Unit strings differ between your sensor and dashboard | `unit_of_measurement` is an optional string; pick the unit your history graphs expect (This guide) | This guide |

## Sources & Access Dates

All URLs checked 2026-12-17, HTTP 200 (the `home-assistant.io` form canonical-redirects with HTTP 301 to the same path on the `www.` host):

- https://home-assistant.io/integrations/template/
- https://home-assistant.io/docs/templating/
- https://home-assistant.io/integrations/sensor/
- https://home-assistant.io/integrations/input_boolean/
- https://home-assistant.io/integrations/input_number/

*Published by AllieCat Productions (online digital publishing & tools).*
