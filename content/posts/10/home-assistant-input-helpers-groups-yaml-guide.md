---
title: "Home Assistant Input Helpers and Groups: A Practical YAML Guide"
date: "2026-12-17"
lane: "10"
slug: "home-assistant-input-helpers-groups-yaml-guide"
author: "AllieCat Productions"
description: "Configure input_boolean, input_number, input_select and input_datetime helpers, plus group aggregation semantics, in Home Assistant with YAML examples."
tags: ["home-assistant", "yaml", "helpers", "groups"]
draft: false
categories: ["Smart Home Utility"]
review_passes: 3
---

# Home Assistant Input Helpers and Groups: A Practical YAML Guide

Home Assistant ships a core set of interactive helpers that live in your automations and dashboards: toggles, numeric inputs, dropdowns, and date/time pickers. On top of them sit entity groups, which let you switch or read a whole collection of things as one entity. This guide walks through each helper and the group layer, with every top-level YAML key taken directly from the official integration pages.

## input_boolean: initial versus restored state

The most common surprise with the toggle helper is what happens across restarts. The official page is blunt about it:

> By default, a toggle helper restores the state it had before Home Assistant stopped. If there is no state to restore, the toggle starts as off.

So `initial` only matters when there is nothing to restore. The configuration reference describes it as:

> Initial value when Home Assistant starts.

with the default being:

> a previous value is restored if available

```yaml
input_boolean:
  living_room_ambient:
    initial: off
  guest_mode:
    initial: on
```

Practical convention (not a documented rule): omit the `initial` key for helpers you flip often, so Home Assistant restores their last state across restarts instead of resetting them.

## input_number: min, max, step, and mode

A number helper is an adjustable numeric entity. From the integration page:

> On a dashboard, a number helper appears as a slider or a numeric input box, so you can adjust the value directly.

The mode is what decides which of those two widgets you get. The configuration reference describes it as:

> Can specify `box` or `slider`.

with the default being:

> slider

(The `slider_demo` / `box_demo` entity names below are this guide's own example names, not verbatim upstream names.)

```yaml
input_number:
  slider_demo:
    name: Slider
    min: -20
    max: 35
    step: 1
  box_demo:
    name: Numeric Input Box
    min: -20
    max: 35
    mode: box
```

`unit_of_measurement` is an optional key for labeling the value, and there is a unit-aware twist when a device class is involved:

> When a `device_class` is set, Home Assistant can show the state in another unit, based on your unit system or the unit selected in the entity settings

## input_select: options and actions

The dropdown helper stores one value chosen from a list. The configuration reference says:

> List of options to choose from.

with the default state being:

> First element of options

```yaml
input_select:
  mode_of_day:
    name: Mode Of Day
    options:
      - morning
      - day
      - evening
```

Two actions are documented on the page. The first is the standard pick:

> The following example shows the usage of the `input_select.select_option` action in an automation:

```yaml
- action: input_select.select_option
  target:
    entity_id: input_select.mode_of_day
  data:
    option: evening
```

The second swaps the whole list at runtime:

> To dynamically set the `input_select` options you can call `input_select.set_options` in an automation:

```yaml
- action: input_select.set_options
  target:
    entity_id: input_select.mode_of_day
  data:
    options:
      - morning
      - midday
      - night
```

One extra documented behavior:

> The list of options can also be set in a Scene. In that case, you also need to specify what the new state will be.

## input_datetime: has_date and has_time

The datetime helper lets you choose between time-only, date-only, or both. The reference states the rule outright:

> Set to `true` if the input should have a time. At least one of `has_time` or `has_date` must be defined.

```yaml
input_datetime:
  wake_time:
    name: Wake Time
    has_date: false
    has_time: true
  install_date:
    name: Install Date
    has_date: true
    has_time: false
  full_stamp:
    name: Full Stamp
    has_date: true
    has_time: true
```

To write a value from an automation, use the documented action:

> `input_datetime.set_datetime`. The values for `date`, `time` and/or `datetime` must be in a certain format for the call to be successful.

```yaml
- action: input_datetime.set_datetime
  target:
    entity_id: input_datetime.wake_time
  data:
    time: "06:45:00"
```

## Groups: domain-specific helpers and aggregation

Groups are not one generic entity type. The official group page carries one configuration example per domain -- twelve rows, one per domain:

| Domain | Group example on the official page |
| --- | --- |
| binary_sensor | binary sensor group |
| button | button group |
| calendar | calendar group |
| cover | cover group |
| event | event group |
| fan | fan group |
| light | light group |
| lock | lock group |
| media_player | media_player group |
| sensor | sensor group |
| switch | switch group |
| valve | valve group |

The modern style keys the group under the domain itself, exactly as the page shows it:

```yaml
light:
  - platform: group
    name: "Kitchen Lights"
    entities:
      - light.kitchen_ceiling_lights
      - light.kitchen_under_cabinet_lights
      - light.kitchen_spot_lights
      - light.pendant_lights
```

The older top-level style still appears on the page too, under its own "Old style groups" section. The YAML configuration section opens with:

> Here are example of how to configure groups when using the `configuration.yaml` file.

```yaml
group:
  kitchen:
    name: "Kitchen Group"
    entities:
      - switch.kitchen_pin_3
```

The page carries two `all:` configuration tables, one per style. The modern (domain-keyed) table scopes the key:

> Only available for `binary_sensor`, `light` and `switch` groups. Set this to `true` if the group state should only turn *on* if **all** grouped entities are *on*.

The old-style table describes the same key without the domain scope sentence:

> Set this to `true` if the group state should only turn *on* if **all** grouped entities are *on*.

Both tables mark `all` as optional with a default of `false`.

### Default aggregation versus all entities

The aggregation semantics differ depending on the `all` key. The reference describes it as:

> Set this to `true` if the group state should only turn *on* if **all** grouped entities are *on*.

Two aggregation modes, two rows:

| Mode | Rule |
| --- | --- |
| Default (`all: false`, since the key is optional) | Otherwise, the group state is `on` if at least one group member is `on`. Otherwise, the group state is `off`. |
| `all: true` (the "All entities" option) | When enabled, the group behavior is inverted, and all members of the group have to be `on` for the group to turn `on` as well. |

The page also documents the edge-case rules:

> The group state is `unavailable` if all group members are `unavailable`. Otherwise, the group state is `unknown` if all group members are `unknown` or `unavailable`.

And the calendar group gets its own behavior:

> A calendar group shows the events of all its member calendars together.

Scope note, straight from the reference: the modern configuration table marks the `all` key as "Only available for `binary_sensor`, `light` and `switch` groups." Other domains use their own domain-specific state rules -- for example, a calendar group shows the events of all its member calendars together, and a sensor group combines or calculates its state based on the selected `type`, such as the minimum, maximum, latest (last), first available, mean, median, range, product, standard deviation, or sum of the collected states -- rather than `all: true/false` on/off logic.

## Quick reference

Four helpers, four rows -- one per helper:

| Helper | Core configuration keys | Documented actions |
| --- | --- | --- |
| input_boolean | initial | - |
| input_number | min, max, step, mode, unit_of_measurement | - |
| input_select | options | input_select.select_option, input_select.set_options |
| input_datetime | has_date, has_time | input_datetime.set_datetime |

## Sources

- [Input boolean](https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/input_boolean.markdown) (accessed 2026-12-18)
- [Input number](https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/input_number.markdown) (accessed 2026-12-18)
- [Input select](https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/input_select.markdown) (accessed 2026-12-18)
- [Input datetime](https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/input_datetime.markdown) (accessed 2026-12-18)
- [Group](https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/group.markdown) (accessed 2026-12-18)

*Published by AllieCat Productions (online digital publishing & tools).*
