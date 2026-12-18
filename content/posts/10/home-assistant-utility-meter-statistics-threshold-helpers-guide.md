---
title: "Home Assistant Utility Meter, Statistics & Threshold Helpers Guide"
date: "2026-12-17"
lane: "10"
slug: "home-assistant-utility-meter-statistics-threshold-helpers-guide"
author: "AllieCat Productions"
description: "Home Assistant utility_meter, statistics and threshold helpers: billing cycles, tariffs, state characteristics, sampling limits and hysteresis."
tags: ["home-assistant", "utility-meter", "statistics", "threshold", "yaml", "smart-home"]
draft: false
categories: ["Smart Home Utility"]
review_passes: 3
---

# Home Assistant Utility Meter, Statistics & Threshold Helpers Guide

Three helper integrations turn raw sensor states into something you can actually use: `utility_meter` totalizes consumption over billing cycles, `statistics` reduces a noisy source sensor to stable aggregate characteristics, and `threshold` converts a numeric sensor into a binary sensor that stops flapping around its boundaries. Everything below is grounded in the official Home Assistant integration documentation for `utility_meter`, `statistics`, and `threshold`.

## utility_meter: Billing Cycles, Tariffs and Resets

A utility meter reads a source sensor (usually an accumulating counter like energy) and reports the consumption per cycle. The core configuration keys are `source`, `name`, `unique_id`, `cycle`, `offset`, `cron`, `tariffs`, `delta_values`, `net_consumption`, `periodically_resetting`, and `always_available`.

### cycle, offset and cron

The `cycle` key sets the reset rhythm: "How often to reset the counter. Valid values are `quarter-hourly`, `hourly`, `daily`, `weekly`, `monthly`, `bimonthly`, `quarterly` and `yearly`." That is eight named cycles. The docs add: "Cycle value `bimonthly` will reset the counter once in two months."

The `offset` key shifts when the reset lands: "Cycle reset occur at the beginning of the period (0 minutes, 0h00 hours, Monday, day 1, January). This option enables the offsetting of these beginnings. Supported formats: `offset: 'HH:MM:SS'`, `offset: 'HH:MM'` and Time period dictionary (see example below)." One documented constraint to respect: when using `offset`, the defined period must not be longer than 28 days.

The `cron` key replaces both of the above with a scheduling expression: "This option is *mutually exclusive* of `cycle` and `offset`. It provides an advanced method of defining when should the counter be reset. It follows common crontab syntax but extended to support more advanced scheduling." Under the hood it relies on the croniter library.

```yaml
utility_meter:
  daily_energy:
    source: sensor.energy
    name: Daily Energy
    cycle: daily
    tariffs:
      - peak
      - offpeak
  monthly_energy:
    source: sensor.energy
    name: Monthly Energy
    cycle: monthly
    offset: "06:00:00"
```

In this example both meters track the same `sensor.energy`, and the select entities `select.daily_energy` and `select.monthly_energy` are created automatically.

### tariffs and select entities

`tariffs` takes "List of tariffs supported by the utility meter." Each configured tariff produces its own sensor per cycle: with two tariffs and two meters you get `sensor.daily_energy_peak`, `sensor.daily_energy_offpeak`, `sensor.monthly_energy_peak`, and `sensor.monthly_energy_offpeak`. A matching select entity tracks the current tariff and lets you change it. The documented automation pattern switches tariffs on a time schedule with `select.select_option`:

```yaml
alias: Switch energy tariff by time of day
trigger:
  - trigger: time
    at: "09:00:00"
    variables:
      tariff: "peak"
  - trigger: time
    at: "21:00:00"
    variables:
      tariff: "offpeak"
action:
  - action: select.select_option
    target:
      entity_id: select.daily_energy
    data:
      option: "{{ tariff }}"
```

A practical convention (not a documented rule): keep tariff names stable, because renaming a tariff orphans the per-tariff history sensors that were already created.

### delta_values, net_consumption and periodically_resetting

`delta_values` changes how new readings are interpreted: "Set this to True if the source values are delta values since the last reading instead of absolute values. When this option is enabled, each new value received will be added as-is to the utility meter instead of adding the _difference_ between the new value and previous value. For example, you should enable this when the source sensor returns readings like "1", "0.5", "0.75" versus "1", "1.5", "2.25"." Enable it when your device reports consumption per interval rather than a running total.

`net_consumption` treats the source as a net meter: "Set this to True if you would like to treat the source as a net meter. This will allow your counter to go both positive and negative." It defaults to false.

`periodically_resetting` marks the source sensor itself as resetting: "Enable this if the source sensor can reset, for example, a smart plug that resets on boot. The reset does not have to be to `0`; when `net_consumption` is disabled, decreases in the source value are ignored. When `net_consumption` is enabled, negative differences are treated as valid consumption. When this option is disabled, the _difference_ between the new value and the last valid value is added to the utility meter." It defaults to true. `always_available` keeps the meter readable even when the source drops out: "If activated, the sensor will always be available with the last totalized value, even if the source entity is unavailable or unknown." It defaults to false.

### Reset and calibrate services

Two services operate on utility meters, both defined in the integration's core `services.py` rather than in the integration markdown: `utility_meter.reset` resets all sensors of the meters you target, and `utility_meter.calibrate` takes a required `value` argument and sets the meter to that value. A typical use is recalibrating a tariffed meter after replacing a device:

```yaml
action: utility_meter.calibrate
target:
  entity_id: sensor.daily_energy_peak
data:
  value: 12.5
```

## statistics: Aggregated State Characteristics

The statistics integration observes a source sensor and provides aggregated characteristics. `entity_id` accepts the source: "The source sensor to observe and compute statistical characteristics for. Only sensors and binary sensors are supported."

### The state_characteristic catalog

`state_characteristic` picks the aggregate that becomes the sensor's state. The documentation lists 27 characteristics for numeric source sensors and 8 for binary source sensors (counts as tabulated in the 2026-12-17 documentation snapshot). Useful numeric characteristics include `mean`, `median`, `value_max`, `value_min`, `change`, `sum`, `standard_deviation`, `noisiness`, `percentile`, and `mean_circular` (the circular mean for angular measurements such as wind direction). The short documented descriptions:

- `change`: "The difference between the newest and the oldest measurement."
- `value_max`: "The largest value among the number of measurements."
- `value_min`: "The smallest value among the number of measurements."

For binary sources, the catalog includes `count_on`, `count_off`, `mean`, `count`, `average_step`, and `average_timeless`. Two conditional attributes round out the picture: `age_coverage_ratio` applies "Only when `max_age` is defined" and `buffer_usage_ratio` applies "Only when `sampling_size` is defined".

When `percentile` is selected, a `percentiles` parameter applies: "Only relevant in combination with the `percentile` characteristic. Must be a value between 1 and 99."

### sampling_size, max_age and their interaction

`sampling_size` is the buffer cap: "Maximum number of source sensor measurements stored. Be sure to choose a reasonably high number or omit if the samples should be driven by `max_age` instead."

`max_age` is the time cap: "Maximum age of source sensor measurements stored. Setting this to a time period will cause older values to be discarded. If omitted, the number of considered source sensor measurements is limited by `sampling_size` only. Set both parameters appropriately to create suited limits for your use case. The sensor value will become `unknown` if the source sensor is not updated within the time period. A statistics sensor requires `sampling_size`, `max_age`, or both to be defined."

The documented interaction rule is precise: "If both `max_age` and `sampling_size` are given, the considered samples are those within the `max_age` time window but limited to the number of `sampling_size` newest samples." The docs warn to size the buffer for the window: with a `max_age` of 1 hour, a sensor producing one measurement per minute needs a `sampling_size` of at least 60 to use all samples. And: "If only `sampling_size` is given there is no time limit. If only `max_age` is given the considered number of samples is unlimited."

### precision and keep_last_sample

`precision` rounds the output: "Defines the number of decimal places of the calculated sensor value." `keep_last_sample` prevents the state from going stale: "Defines whether the most recent sampled value should be preserved regardless of the `max_age` setting."

### Examples

```yaml
sensor:
  - platform: statistics
    name: "Living room humidity mean"
    entity_id: sensor.living_room_humidity
    state_characteristic: mean
    sampling_size: 100
    precision: 1

  - platform: statistics
    name: "Bathroom humidity change over 5 minutes"
    entity_id: sensor.bathroom_humidity
    state_characteristic: change
    max_age:
      minutes: 5
    sampling_size: 50
    precision: 1

  - platform: statistics
    name: "Motion events per hour"
    entity_id: binary_sensor.motion
    state_characteristic: count_on
    sampling_size: 100
```

A practical convention (not a documented rule): set `unique_id` on statistics sensors you plan to customize through the UI, because the docs note the unique ID allows customization and should be changed deliberately after switching characteristics.

## threshold: Lower, Upper and Hysteresis

The threshold integration observes a numeric sensor and exposes it as a binary sensor with configurable boundaries. The keys are `entity_id`, `lower`, `upper`, `hysteresis`, `name`, and the binary sensor device class.

The boundary semantics, straight from the docs:

- `lower`: "The lower threshold which the observed value is compared against."
- `upper`: "The upper threshold which the observed value is compared against."
- `hysteresis`: "The distance the observed value must be from the threshold before the state is changed."

Without hysteresis there is an edge case worth knowing: "If the sensor is configured with no hysteresis and the sensor value is equal to the threshold, the sensor is turned off since it is not upper or lower with respect to the threshold." So an exact-boundary reading reads as off.

The headline use of `hysteresis` is flapping control: "The hysteresis parameter can be used in this use-case to avoid frequent state changes around the maximum or the minimum of a temperature curve."

```yaml
binary_sensor:
  - platform: threshold
    name: "Freezing risk"
    entity_id: sensor.outside_temperature
    lower: 0
    hysteresis: 0.5

  - platform: threshold
    name: "Room comfort band"
    entity_id: sensor.living_room_temperature
    lower: 20
    upper: 24
    hysteresis: 0.3
```

With only `lower` configured, the documented transition logic is: the sensor turns on when the value drops below `lower - hysteresis` and turns off when it rises above `lower + hysteresis` (never the other way round). With both bounds, the official Matrix of state change behavior tabulates all six cases:

| Set           | Sensor value rising                                          | Sensor value falling                                          |
| ------------- | ------------------------------------------------------------ | ------------------------------------------------------------- |
| only upper    | on when sensor > (upper + hyst); off: never                  | on: never; off when sensor < (upper - hyst)                   |
| only lower    | on: never; off when sensor > (lower + hyst)                  | on when sensor < (lower - hyst); off: never                   |
| upper & lower | on when sensor > (lower + hyst); off when sensor > (upper + hyst) | on when sensor < (upper - hyst); off when sensor < (lower - hyst) |

So with both bounds the sensor is on inside the range and off outside it, with hysteresis shifting each edge. In practice (this is a practical convention, not a documented rule): pick hysteresis at roughly half the width of the noise band you want to filter out.

## Putting the Three Together

A common pattern: feed a raw accumulating counter into a `utility_meter` with a `monthly` cycle and two tariffs, reduce a fast-changing environmental sensor with a `statistics` sensor using `mean` and `sampling_size`, and drive a `threshold` binary sensor off the statistics output with `hysteresis` so dashboards and automations stop flickering at the boundaries.

## Sources

- [utility_meter integration documentation](https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/utility_meter.markdown) (accessed 2026-12-17)
- [statistics integration documentation](https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/statistics.markdown) (accessed 2026-12-17)
- [threshold integration documentation](https://raw.githubusercontent.com/home-assistant/home-assistant.io/current/source/_integrations/threshold.markdown) (accessed 2026-12-17)
- [utility_meter core services.py](https://raw.githubusercontent.com/home-assistant/core/dev/homeassistant/components/utility_meter/services.py) (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
