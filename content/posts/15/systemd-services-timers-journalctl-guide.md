---
title: "systemd Service Units, Timers & journalctl Guide: Copy-Paste Templates, Restart Policies & Log Triage"
date: "2026-12-17"
lane: "15"
slug: "systemd-services-timers-journalctl-guide"
author: "AllieCat Productions"
description: "systemd service and timer guide: copy-paste unit templates, Restart= policies, timer schedules, journalctl triage commands, and failure-mode fixes."
tags: ["systemd", "linux", "journalctl", "timers", "homelab"]
draft: false
categories: ["Home-Lab Infrastructure"]
review_passes: 3
---

# systemd Service Units, Timers & journalctl Guide: Copy-Paste Templates, Restart Policies & Log Triage

A `.service` unit tells systemd how to run and supervise one process. A `.timer`
unit tells systemd when to activate another unit. `journalctl` is how you read
back what actually happened. This guide quotes the official freedesktop.org systemd man pages directly (systemd 262 man pages, accessed 2026-12-17), marks every practical convention as a convention, and ends with
copy-paste unit templates, a Restart/Timer directive reference, and the failure
table that covers the mistakes people actually hit. Everything uses generic
names -- `myapp.service`, `myapp-backup.timer`, `appuser`, `/opt/myapp` -- so you
can paste and rename.

## Quick Copy-Paste Summary / Deliverables

You end up with one long-running service, one matching scheduled timer, and the
`journalctl` commands that triage both. Paste, rename `myapp` to your app, and
go.

### 1. The long-running service unit

```ini
# /etc/systemd/system/myapp.service
[Unit]
Description=MyApp application service
After=network-online.target
Wants=network-online.target

[Service]
Type=exec
User=appuser
WorkingDirectory=/opt/myapp
ExecStart=/opt/myapp/run.sh
Restart=on-failure
RestartSec=10s

[Install]
WantedBy=multi-user.target
```

The `After=network-online.target` / `Wants=network-online.target` pairing in the template above is practical convention for network-dependent services: it orders the service after `network-online.target` and pulls that target in. It only does real work once something (for example a distribution's network wait or resolver service) actually pulls `network-online.target` up.

### 2. The matching timer unit (nightly backup job)

```ini
# /etc/systemd/system/myapp-backup.service
[Unit]
Description=Nightly backup job for MyApp

[Service]
Type=oneshot
User=appuser
ExecStart=/opt/myapp/backup.sh
```

```ini
# /etc/systemd/system/myapp-backup.timer
[Unit]
Description=Run the MyApp backup job nightly

[Timer]
OnCalendar=*-*-* 03:00:00
Persistent=true
RandomizedDelaySec=300
Unit=myapp-backup.service

[Install]
WantedBy=timers.target
```

### 3. Enable, reload, and triage

```bash
# load unit files after creating/editing them (systemctl(1))
sudo systemctl daemon-reload

# start the app now, and make it start on boot
sudo systemctl start myapp.service
sudo systemctl enable myapp.service

# arm the nightly timer, and make it survive reboot
sudo systemctl start myapp-backup.timer
sudo systemctl enable myapp-backup.timer

# triage: follow the app's logs live
journalctl -u myapp.service -f

# triage: last 50 lines, errors and above, since boot
journalctl -u myapp.service -n 50 -p err -b
```

The `daemon-reload`, `start`, and `enable` calls are the standard
`systemctl(1)` workflow; which units you pair together is practical convention,
not a systemd requirement.

## Exact Configuration / Step-by-Step Walkthrough

### Step 1: understand the three unit sections

From the service man page: "A unit configuration file whose name ends in
`.service` encodes information about a process controlled and supervised by
systemd." The common configuration items live in the generic `[Unit]` and
`[Install]` sections; "The service specific configuration options are configured
in the `[Service]` section." The timer man page mirrors this: timer options go in
the `[Timer]` section.

### Step 2: pick the right `Type=` for your process

Documented, verbatim: `Type=` "Configures the mechanism via which the service
notifies the manager that the service start-up has finished. One of `simple`,
`exec`, `forking`, `oneshot`, `dbus`, `notify`, `notify-reload`, or `idle`."

The two you will use most, documented behavior:

- `simple` -- "the service manager will consider the unit started immediately
  after the main service process has been forked off." Watch the caveat: "this
  means `systemctl start` command lines for `simple` services will report success
  even if the service's binary cannot be invoked successfully (for example because
  the selected `User=` does not exist, or the service binary is missing)."
- `exec` -- "similar to `simple`, but the service manager will consider the unit
  started immediately after the main service binary has been executed." And the
  flip side: "`systemctl start` command lines for `exec` services will report
  failure when the service's binary cannot be invoked successfully."

Practical convention, not a systemd requirement: prefer `Type=exec` for a
long-running daemon so a missing binary or bad `User=` fails loudly at start
instead of reporting false success.

`Type=oneshot` is the scheduled-job shape. Documented: "Behavior of `oneshot` is
similar to `exec`; however, the service manager will consider the unit up after
the main process exits." And: "`Type=oneshot` are the only service units that may
have more than one `ExecStart=` specified." One documented constraint to respect:
"For `Type=oneshot`, `Restart=always` and `Restart=on-success` are not allowed."

### Step 3: wire up the command lifecycle

Documented: `ExecStart=` takes "Commands that are executed when this service is
started. Unless `Type=` is `oneshot`, exactly one command must be given." The
surrounding hooks, documented:

- `ExecStartPre=`, `ExecStartPost=` -- "Additional commands that are executed
  before or after the command in `ExecStart=`, respectively."
- `ExecStop=` -- "Commands to execute to stop the service started via
  `ExecStart=`."
- `ExecStopPost=` -- "Additional commands that are executed after the service is
  stopped."
- `ExecReload=` -- "Commands to execute to trigger a configuration reload in the
  service."

Practical convention: keep `ExecStart=` as a single foreground command for a
daemon; use `ExecStartPre=`/`ExecStartPost=` for setup and teardown around a
`oneshot` job.

### Step 4: set the restart policy

Documented, verbatim: `Restart=` "Configures whether the service shall be
restarted when the service process exits, is killed, or a timeout is reached."
It "Takes one of `no`, `on-success`, `on-failure`, `on-abnormal`, `on-watchdog`,
`on-abort`, or `always`. If set to `no` (the default), the service will not be
restarted."

The workhorse value, documented: "If set to `on-failure`, the service will be
restarted when the process exits with a non-zero exit code, is terminated by a
signal (including on core dump, but excluding the aforementioned four signals),
when an operation (such as service reload) times out, and when the configured
watchdog timeout is triggered."

The delay, documented: `RestartSec=` "Configures the time to sleep before
restarting a service (as configured with `Restart=`). Takes a unit-less value in
seconds, or a time span value such as `5min 20s`. Defaults to 100ms."

Practical convention: raise `RestartSec=` from the 100ms default to something like
`10s` for a networked app so a crash does not turn into a hot restart loop.

Version note (systemd 262, documented 2026-12-17): the `RestartSec=` default of `100ms` and the `Type=oneshot` constraint that `Restart=always` and `Restart=on-success` are not allowed are scoped to systemd 262. Older systemd versions and third-party guides may differ, and distributions commonly override `RestartSec=` to values like `5s`-`10s`.

### Step 5: make the unit start on boot with `[Install]`

Documented: `WantedBy=`, `RequiredBy=`, and `UpheldBy=` "are used in the
`[Install]` section to create symlinks in `.wants/`, `.requires/`, and
`.upholds/` directories." And: "A symbolic link is created in the `.wants/`,
`.requires/`, or `.upholds/` directory of each of the listed units when this unit
is installed by `systemctl enable`."

So `WantedBy=multi-user.target` plus `systemctl enable myapp.service` is the
documented way to make a unit come up at boot. Practical convention: use
`multi-user.target` for services and `timers.target` for timers.

### Step 6: schedule the job with a timer

Documented, verbatim: "A unit configuration file whose name ends in `.timer`
encodes information about a timer controlled and supervised by systemd, for
timer-based activation." The matching rule: "For each timer file, a matching unit
file must exist, describing the unit to activate when the timer elapses. By
default, a service by the same name as the timer (except for the suffix) is
activated. Example: a timer file `foo.timer` activates a matching service
`foo.service`. The unit to activate may be controlled by `Unit=`."

The calendar schedule, documented: `OnCalendar=` "Defines realtime (i.e. wallclock)
timers with calendar event expressions." Note the precision caveat: "timers do not
necessarily expire at the precise time configured with this setting, as it is
subject to the `AccuracySec=` setting below." `AccuracySec=` "Defaults to 1min."

The catch-up knob, documented: `Persistent=` "Takes a boolean argument. If true,
the time when the service unit was last triggered is stored on disk. When the
timer is activated, the service unit is triggered immediately if it would have
been triggered at least once during the time when the timer was inactive. Such
triggering is nonetheless subject to the delay imposed by `RandomizedDelaySec=`.
This is useful to catch up on missed runs of the service when the system was
powered down. Note that this setting only has an effect on timers configured with
`OnCalendar=`. Defaults to false."

The jitter knob, documented: `RandomizedDelaySec=` "Delay the timer by a randomly
selected, evenly distributed amount of time between 0 and the specified time
value. Defaults to 0." Practical convention: set it to a few minutes so several
timers do not all fire at the same instant.

Monotonic alternatives, documented: `OnBootSec=`, `OnStartupSec=`,
`OnUnitActiveSec=`, and `OnUnitInactiveSec=` "Define monotonic timers relative to
different starting points" -- for example `OnBootSec=` "Defines a timer relative
to when the machine was booted up" and `OnUnitActiveSec=` "Defines a timer
relative to when the unit the timer unit is activating was last activated." Use
these for "every N seconds after boot" or "every N seconds after the last run"
instead of wall-clock schedules.

### Step 7: triage with journalctl

Documented filters, verbatim:

- `--unit=` -- "Show messages for the specified systemd unit UNIT (such as a
  service unit), or for any of the units matched by PATTERN." Under the hood,
  "`journalctl -u name` expands to a complex filter similar to
  `_SYSTEMD_UNIT=name.service`."
- `--follow` -- "Show only the most recent journal entries, and continuously
  print new entries as they are appended to the journal, until Ctrl-C is hit."
- `--lines=` -- "Show the most recent journal events and limit the number of
  events shown. The argument is a positive integer or `all` to disable the limit.
  ... The default value is 10 if no argument is given." Two defaults to keep straight: unfiltered `journalctl` (no `-n`) shows all entries; passing `-n` with no argument -- or using `-f`, which implies `--lines=` -- defaults to 10.
- `--since=`, `--until=` -- "Start showing entries on or newer than the specified
  date, or on or older than the specified date, respectively." Accepted strings
  include `"yesterday"`, `"today"`, `"now"`, and relative times "prefixed with
  `-` or `+`".
- `--priority=` -- "Filter output by message priorities or priority ranges. Takes
  either a single numeric or textual log level (i.e. between 0/`emerg` and
  7/`debug`), or a range."
- `--boot=` -- search "within the specified boot." The argument may be empty, in which case logs for the current boot will be shown. So unfiltered `journalctl` spans all boots, and passing `-b` with no argument restricts output to the current boot.

The triage cheat sheet, all documented flags:

```bash
# live-follow one unit
journalctl -u myapp.service -f

# last 100 lines of a unit, newest last
journalctl -u myapp.service -n 100

# everything at error priority or higher since yesterday
journalctl -u myapp.service --since yesterday -p err

# only this boot's messages for a unit
journalctl -u myapp.service -b

# a time window, explicit dates
journalctl -u myapp.service --since "2026-12-17 03:00:00" --until "2026-12-17 04:00:00"
```

Practical convention: reach for `-u <unit> -f` first when something misbehaves,
then narrow with `-p err` and `--since` once you know the window.

## Restart & Timer Directive Reference

| Directive | Documented default | Documented behavior | Source |
| --- | --- | --- | --- |
| Type= | simple (when ExecStart= is set, Type=/BusName= unset, and credentials are not used) | Start-up notification mechanism: simple, exec, forking, oneshot, dbus, notify, notify-reload, idle | systemd.service(5) |
| Restart= | no | Restart on exit/kill/timeout: no, on-success, on-failure, on-abnormal, on-watchdog, on-abort, always | systemd.service(5) |
| RestartSec= | 100ms | Time to sleep before restarting a service | systemd.service(5) |
| ExecStart= | none | Command executed when the service starts (exactly one unless Type=oneshot) | systemd.service(5) |
| ExecStartPre= / ExecStartPost= | none | Commands run before/after ExecStart= | systemd.service(5) |
| ExecStop= / ExecStopPost= | none | Commands run to stop the service / after it stops | systemd.service(5) |
| ExecReload= | none | Command that triggers a configuration reload | systemd.service(5) |
| WantedBy= | none | [Install] symlink target created by systemctl enable | systemd.unit(5) |
| daemon-reload | n/a | Reload manager config, reload all unit files, recreate dependency tree | systemctl(1) |
| OnCalendar= | none | Realtime (wallclock) timer with a calendar event expression | systemd.timer(5) |
| OnBootSec= / OnStartupSec= | none | Monotonic timer relative to boot / manager start | systemd.timer(5) |
| OnUnitActiveSec= / OnUnitInactiveSec= | none | Monotonic timer relative to last activation / deactivation | systemd.timer(5) |
| Persistent= | false | Catch up on missed OnCalendar= runs after downtime | systemd.timer(5) |
| RandomizedDelaySec= | 0 | Random evenly distributed delay up to the specified value | systemd.timer(5) |
| AccuracySec= | 1min | Timer expiry window; timers do not fire at the precise instant | systemd.timer(5) |
| Unit= | same-named service | The unit to activate when the timer elapses | systemd.timer(5) |
| journalctl -u / --unit= | all units | Filter to one unit or a pattern | journalctl(1) |
| journalctl -f / --follow | off | Continuously print new entries as appended | journalctl(1) |
| journalctl -n / --lines= | 10 when passed with no argument | Limit to the most recent N events | journalctl(1) |
| journalctl --since= / --until= | none | Restrict to a date/time window | journalctl(1) |
| journalctl -p / --priority= | all | Filter by syslog log level (emerg..debug) | journalctl(1) |
| journalctl -b / --boot= | current boot when passed with no argument | Restrict to a specific boot | journalctl(1) |

The defaults shown in the tables above are scoped to systemd 262 as documented on 2026-12-17; older systemd versions may differ.

## Common Failure Modes & Practical Fixes

The mechanisms below come from the documented behavior quoted above; mapping them to a specific fix is practical convention, not a documented requirement. The Source column cites where each documented mechanism comes from; it does not imply the practical fix itself is an engine requirement.

| Symptom | Documented mechanism | Practical fix | Source |
| --- | --- | --- | --- |
| Edited a unit file but nothing changed | Unit files are reloaded only when the manager reloads its config | Run `sudo systemctl daemon-reload` after every edit | systemctl(1) |
| Timer never fires the service | A timer activates the unit named by `Unit=`, defaulting to the same-named service | Enable the `.timer` unit, and make sure `Unit=` (or the name) points at the service you want | systemd.timer(5) |
| `systemctl start` says success but the app is dead | `simple` services report success even if the binary cannot be invoked | Use `Type=exec` so a missing binary or bad `User=` fails loudly | systemd.service(5) |
| Oneshot job loops or never re-runs | `Type=oneshot` considers the unit up only after the main process exits; `Restart=always`/`on-success` are not allowed for it | Keep the script short-lived; schedule re-runs with a timer instead of `Restart=` | systemd.service(5) |
| Nightly job missed while the box was off | Timers only fire while active unless catch-up is enabled | Set `Persistent=true` on an `OnCalendar=` timer to run missed jobs after boot | systemd.timer(5) |
| Timer fires a minute late | Timer expiry is subject to the `AccuracySec=` window (default 1min) | Accept the window, or lower `AccuracySec=` if precision matters | systemd.timer(5) |
| Several timers hammer the disk at once | Timers with the same schedule all expire together | Add `RandomizedDelaySec=` to spread dispatching | systemd.timer(5) |
| Logs scroll past before you can read them | Unfiltered `journalctl` shows all entries; `-n` with no argument -- or `-f`, which implies it -- defaults to 10 | Use `-n 100` (or `-n all`) for history and `-f` to follow live | journalctl(1) |

## Sources

All official freedesktop.org systemd man pages (systemd 262 man pages, accessed 2026-12-17):

- https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html
- https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html
- https://www.freedesktop.org/software/systemd/man/latest/journalctl.html
- https://www.freedesktop.org/software/systemd/man/latest/systemctl.html
- https://www.freedesktop.org/software/systemd/man/latest/systemd.unit.html

*Published by AllieCat Productions (online digital publishing & tools).*
