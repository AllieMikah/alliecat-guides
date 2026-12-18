---
title: "Home Assistant Time-Driven Helpers Guide: Timer, Counter, Schedule & History Stats"
date: "2026-12-18"
lane: "10"
slug: "home-assistant-timer-counter-schedule-history-stats-helpers-guide"
author: "AllieCat Productions"
description: "Home Assistant time-driven helpers guide: timer states and actions, counter limits, weekly schedule blocks, and history stats windows, doc-grounded."
tags: ["home-assistant", "timer", "counter", "schedule", "history-stats"]
draft: false
categories: ["Smart Home Utility"]
review_passes: 3
---

# Home Assistant Time-Driven Helpers Guide: Timer, Counter, Schedule & History Stats

Four integrations cover most of the time-driven half of a Home Assistant setup: the timer counts something down, the counter tracks a number that moves in steps, the schedule turns the week into an on/off entity, and history stats turns the recorder's history into a sensor you can automate on. This guide walks through all four exactly as the official Home Assistant integration docs describe them, including the states, actions, events, and configuration options that decide how each one behaves. Everything below is doc-grounded from official Home Assistant documentation as of 2026-12-18; not runtime-tested.

## Timer: countdown entities with real states

The timer integration creates entities that run for a set duration. The official docs describe three states: `idle`, `active`, and `paused`. The docs' remark, verbatim: a timer returns to idle when it finishes, is canceled, or has not been started yet.

The smallest useful configuration is a duration. From the docs' example configuration:

```yaml
timer:
  laundry:
    duration: "00:01:00"
```

That timer starts when you trigger it, can be paused mid-run, and fires events as it moves through its states. The docs list five actions you can call against a timer: `timer.start` (starts a timer, or restarts it with a new duration), `timer.pause` (pauses a running timer, keeping the remaining time), `timer.cancel` (cancels a running or paused timer without firing the finished event), `timer.finish` (finishes a running or paused timer earlier than scheduled), and `timer.change` (adds or subtracts time on a running timer). Note the cancel/finish distinction: `timer.cancel` cancels without firing the finished event, whereas `timer.finish` finishes a running or paused timer earlier than scheduled.

The matching triggers are what automations actually consume: `timer.started` fires when one or more timers are started, `timer.cancelled` fires when one or more timers are cancelled, and `timer.finished` fires when one or more timers finish. There is also a `timer.restarted` trigger that fires when one or more timers are restarted (for example, when `timer.start` restarts a timer with a new duration).

Two practical notes straight from the docs:

- Configure the `restore` option and timers will be restored to their correct state and time on Home Assistant startup and restarts.
- Automations using the `timer.finished` event will not trigger on startup if the timer expires while Home Assistant is not running. Plan around that gap if the countdown matters more than the exact moment.

## Counter: numbers that move in steps

The counter integration creates an entity that holds a number and moves it in fixed steps. Configuration variables from the docs: `initial` sets the starting value -- the docs define it as the initial value when Home Assistant starts or the counter is reset -- `step` sets the incremental value, and `minimum` and `maximum` (both optional integers) clamp the range the counter will have. There is also a `restore` option (boolean, default true): when true, the counter tries to restore its last known value when Home Assistant starts, so `initial` is only used when no previous state exists or when the counter is reset.

The docs' example configuration:

```yaml
counter:
  my_custom_counter:
    initial: 30
    step: 1
```

Four actions drive a counter: `counter.increment` increases a counter by its step size, `counter.decrement` decreases it by its step size, `counter.reset` resets a counter to its initial value, and `counter.set_value` sets a counter to a specific value.

The docs also expose matching triggers, which is what makes counters useful as automation inputs: `counter.incremented` fires when one or more counters increment, `counter.decremented` fires when one or more counters decrement, `counter.minimum_reached` fires when one or more counters reach their minimum value, `counter.maximum_reached` fires when one or more counters reach their maximum value, and `counter.reset` fires when one or more counters are reset. A counter that counts laundry loads or plugin restarts can therefore start, stop, or notify automations purely by crossing a boundary you configured.

## Schedule: the week as an on/off entity

The schedule integration lets you create a weekly schedule entity: a single tracked item whose state shows whether the schedule is currently on or off. The docs ground that behavior like this: the schedule is active when a time block starts and becomes inactive when it ends, so you can use it as a trigger or condition in automations and scripts. Time blocks are defined per day of the week using the `monday`, `tuesday`, `wednesday`, `thursday`, `friday`, `saturday`, and `sunday` options, each an optional list that defaults to an empty list.

The docs include a step-by-step UI walkthrough: build the weekly blocks in the interface, then copy the time blocks under Response into a `schedule:` section in your configuration.yaml. That gives you the same result in either direction, UI or YAML.

Two details matter for automations:

- The `next_event` attribute is a datetime object containing the next time the schedule is going to change state. That is enough to preview or log upcoming transitions without waiting for them.
- The `schedule.reload` action reloads schedules from your YAML configuration, so edits to the file take effect without a full restart.

One behavior worth knowing before you build conditions on it: time blocks use an inclusive start and an exclusive end, and when two time blocks on the same day touch (one block from 07:00 to 10:00 and another from 10:00 to 12:00), the schedule transitions cleanly: the state stays on across the boundary and does not briefly flip to off between two touching blocks. An automation triggering on the state changing to off does not fire at a boundary between two touching blocks.

The docs' example use case is a good pattern: start the robot vacuum only when both quiet-time schedules are off. Because the entity state is simply on or off, schedule conditions compose cleanly inside automations.

## History Stats: turning history into a sensor

The history stats integration creates sensors computed from the stored history of another entity. The configuration variables from the docs:

- Entity: the entity that provides the input.
- States: which states of the input entity are counted in the statistics.
- Type: any of `time`, `ratio`, or `count` (`time` is the default).
- Start: when to start the measure (timestamp or datetime). Can be a template.
- End: when to stop the measure (timestamp or datetime). Can be a template.
- Duration: the length of the measurement window.

The docs define the three types precisely: with `type: time` (the default) you get the tracked time, in hours; with `type: ratio` you get the tracked time divided by the length of your period, as a percentage -- not a fraction; with `type: count` you get how many times the tracked entity matched the configured state during the time period. Start and end accept timestamps or datetimes and can be templates, so windows can slide relative to the current moment instead of being pinned to fixed clock times.

For the measurement window, the docs require you to provide exactly 2 of `start`, `end`, and `duration`. The supported duration syntaxes: `duration: "06:00"` for 6 hours, `duration: "00:01:30"` for 1 minute and 30 seconds, or a map that supports seconds, minutes, hours, and days (for example `hours: 2` and `minutes: 30` for 2 hours and 30 minutes). There is also `min_state_duration` (optional, default 0): the minimum duration of the measurement to be considered for calculations, used as a filter to remove short state changes from statistics.

One dependency to plan for: history stats reads from what the recorder integration has kept. The docs note that if the duration exceeds the number of days of history stored by the recorder (`purge_keep_days`), the history statistics sensor will not have all the information it needs to look at the entire duration. Size `purge_keep_days` for the longest window you intend to measure.

## Sources

- [Timer integration -- Home Assistant](https://www.home-assistant.io/integrations/timer/) (accessed 2026-12-18; doc-grounded, not runtime-tested)
- [Counter integration -- Home Assistant](https://www.home-assistant.io/integrations/counter/) (accessed 2026-12-18; doc-grounded, not runtime-tested)
- [Schedule integration -- Home Assistant](https://www.home-assistant.io/integrations/schedule/) (accessed 2026-12-18; doc-grounded, not runtime-tested)
- [History Stats integration -- Home Assistant](https://www.home-assistant.io/integrations/history_stats/) (accessed 2026-12-18; doc-grounded, not runtime-tested)

*Published by AllieCat Productions (online digital publishing & tools).*
