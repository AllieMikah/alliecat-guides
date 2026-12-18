---
title: "Linux journalctl & systemd-journald Log Filtering, Persistence & Vacuuming Guide"
date: "2026-12-18"
lane: "05"
slug: "linux-journalctl-systemd-journald-log-filtering-vacuum-guide"
author: "AllieCat Productions"
description: "Filter journald logs with journalctl: units, boots, priorities, time ranges, follow, vacuum options, and journald.conf size and rate-limit settings."
tags: ["journalctl", "journald", "log-filtering", "log-vacuuming", "journald-config", "linux-logging"]
draft: false
categories: ["PC Build Physics"]
review_passes: 3
---

# Linux journalctl & systemd-journald Log Filtering, Persistence & Vacuuming Guide

systemd-journald collects and stores everything systemd services log, and journalctl is the tool that reads it back. This guide covers the documented filtering options (-u, -b, --list-boots, -p, --since/--until, -f, -k, -o), the disk cleanup switches (--disk-usage, --vacuum-size, --vacuum-time, --vacuum-files, --rotate), and the journald.conf settings that control persistence, size limits, and rate limiting. Every flag and default below tracks the official [journalctl(1) man page](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) and [journald.conf(5) man page](https://www.freedesktop.org/software/systemd/man/latest/journald.conf.html) on freedesktop.org ('latest' series), accessed 2026-12-18; the CLI and INI examples in this guide are constructed combinations of those documented options.

## Quick Copy-Paste Summary

```bash
journalctl -u nginx -b --since today -p warning
journalctl -k --no-pager
journalctl --disk-usage
journalctl --rotate --vacuum-size=500M --vacuum-time=2weeks
```

What each line delivers:

- `journalctl -u nginx -b --since today -p warning` -- messages from the nginx unit, current boot only, since midnight today, priority warning (4) or more severe (emerg through warning, 0..4).
- `journalctl -k --no-pager` -- kernel messages only, without the pager.
- `journalctl --disk-usage` -- total disk usage of all archived and active journal files.
- `journalctl --rotate --vacuum-size=500M --vacuum-time=2weeks` -- rotate active files first, then delete archived files until they fall below 500 MiB (500M) and anything older than two weeks is gone.

## Filtering Entries

### Units: -u / --unit

`-u` and `--unit=` filter output by unit. Per the man page, `journalctl -u name` expands to a complex filter built around the unit name, so unit filtering matches more than a single field match.

### Boots: -b / --boot and --list-boots

`-b` and `--boot[=[ID][+/-offset]|all]` show messages from a specific boot. This adds a match for `_BOOT_ID=`. The argument may be empty, in which case logs for the current boot will be shown. If the boot ID is omitted, a positive offset will look up the boots starting from the beginning of the journal, and an equal-or-less-than zero offset will look up boots starting from the end of the journal -- so 1 means the first boot found in the journal in chronological order, 2 the second and so on, while -0 is the last boot and -1 the boot before that. An empty offset is equivalent to specifying -0, except when the current boot is not the last boot. If a 32-character boot ID is specified, it may optionally be followed by an offset that identifies the boot relative to the one given by the ID; if no offset is specified, a value of zero is assumed. The special argument all can be used to negate the effect of an earlier use of -b. `--list-boots` shows a tabular list of boot numbers (relative to the current boot), their IDs, and the timestamps of the first and last message pertaining to the boot.

### Priority: -p / --priority

`-p` and `--priority=` filter output by message priorities or priority ranges. It takes either a single numeric or textual log level (i.e. between 0/"emerg" and 7/"debug"), or a range of numeric/text log levels in the form FROM..TO. The log levels are the usual syslog log levels: emerg (0), alert (1), crit (2), err (3), warning (4), notice (5), info (6), debug (7). If a single log level is specified, all messages with this log level or a lower (hence more important) log level are shown. If a range is specified, all messages within the range are shown, including both the start and the end value of the range.

### Time Range: --since / --until

`-S`/`--since=` and `-U`/`--until=` start showing entries on or newer than the specified date, or on or older than the specified date, respectively. Date specifications should be of the format "2012-10-30 18:17:16". If the time part is omitted, "00:00:00" is assumed. If only the seconds component is omitted, ":00" is assumed. If the date component is omitted, the current day is assumed. Alternatively the strings "yesterday", "today", "tomorrow" are understood, which refer to 00:00:00 of the day before the current day, the current day, or the day after the current day, respectively. "now" refers to the current time. Finally, relative times may be specified, prefixed with "-" or "+".

### Follow Mode: -f / --follow

`-f` and `--follow` show only the most recent journal entries, and continuously print new entries as they are appended to the journal, until Ctrl-C is hit (or the tool is otherwise terminated). journalctl will send an sd_notify(3) "READY=1" message once it initialized and successfully established its watch on the journal.

### Kernel Messages: -k / --dmesg

`-k` and `--dmesg` show only kernel messages. This adds the match `_TRANSPORT=kernel`. This implies `--boot=0` unless explicitly specified otherwise.

### Output Formats: -o / --output

`-o` and `--output=` control the formatting of the journal entries that are shown. `short` is the default and generates an output that is mostly identical to the formatting of classic syslog files, showing one line per journal entry. `short-full` is very similar, but shows timestamps in the format the --since= and --until= options accept, and unlike the timestamp information shown in short output mode this mode includes weekday, year and timezone information in the output, and is locale-independent. JSON-oriented modes (json, json-sse, json-seq) are available for machine processing.

## Disk Usage and Cleanup

`--disk-usage` shows the current disk usage of all journal files. This shows the sum of the disk usage of all archived and active journal files.

The three vacuum switches clean up archived journal files:

- `--vacuum-size=` removes the oldest archived journal files until the disk space they use falls below the specified size. It accepts the usual "K", "M", "G" and "T" suffixes (to the base of 1024).
- `--vacuum-time=` removes archived journal files older than the specified timespan. It accepts the usual "s" (default), "m", "h", "days", "weeks", "months" and "years" suffixes; see systemd.time(7) for details.
- `--vacuum-files=` leaves only the specified number of separate journal files.

Three gotchas worth knowing:

- Vacuuming has only an indirect effect on `--disk-usage`, because the latter includes active journal files, while the vacuuming operation only operates on archived journal files.
- `--vacuum-files=` might not actually reduce the number of journal files to below the specified number, as it will not remove active journal files.
- The three switches may be combined in a single invocation to enforce any combination of a size, a time and a number of files limit on the archived journal files. Specifying any of these three parameters as zero is equivalent to not enforcing the specific limit, and is thus redundant.

`--rotate` asks the journal daemon to rotate journal files. This call does not return until the rotation operation is complete. Journal file rotation has the effect that all currently active journal files are marked as archived and renamed, so that they are never written to in future. New (empty) journal files are then created in their place. Combined with the vacuum switches into one command, all active files are rotated first and the requested vacuuming operation is executed right after, so it has the greatest effect as it can take all log data written so far into account.

## journald.conf: Persistence, Size Limits, Rate Limiting

All options are configured in the `[Journal]` section of /etc/systemd/journald.conf, with drop-in snippets in /etc/systemd/journald.conf.d/*.conf taking higher precedence and overriding the main file:

```ini
[Journal]
Storage=persistent
SystemMaxUse=500M
SystemKeepFree=1G
MaxRetentionSec=1month
RateLimitIntervalSec=30s
RateLimitBurst=10000
```

- `Storage=` controls where to store journal data. One of "volatile", "persistent", "auto" and "none". "volatile" stores journal log data only in memory, i.e. below the /run/log/journal hierarchy (which is created if needed). "persistent" stores data preferably on disk, i.e. below the /var/log/journal hierarchy (which is created if needed), with a fallback to /run/log/journal (which is created if needed), during early boot and if the disk is not writable. "auto" behaves like "persistent" if the /var/log/journal directory exists, and "volatile" otherwise (the existence of the directory controls the storage mode). "none" turns off all storage; all log data received will be dropped, though forwarding to other targets, such as the console, the kernel log buffer, or a syslog socket will still work. Defaults to "persistent" in the default journal namespace (this value is determined at compilation time), and "persistent" in all others.
- `SystemMaxUse=` and `SystemKeepFree=` enforce size limits on the stored journal files. The options prefixed with "System" apply to journal files stored on the persistent file system, specifically /var/log/journal; the options prefixed with "Runtime" apply to volatile in-memory storage, specifically /run/log/journal. systemd-journald will respect both limits and use the smaller of the two values. The first pair defaults to 10% and the second to 5% of the size of the respective file system, but each of the calculated default values is capped to 4G.
- `SystemMaxFileSize=` and `RuntimeMaxFileSize=` control how large individual journal files may grow at most. This influences the granularity in which disk space is made available through rotation, i.e. deletion of historic data. They default to one eighth of the values configured with SystemMaxUse= and RuntimeMaxUse=, capped to 128M, so that usually seven rotated journal files are kept as history.
- `MaxRetentionSec=` is the maximum time to store journal entries. It controls whether journal files containing entries older than the specified time span are deleted. The default is 0, which turns off this feature. Values may be suffixed with the units "year", "month", "week", "day", "h" or "m" to override the default time unit of seconds.
- `RateLimitIntervalSec=` and `RateLimitBurst=` configure the rate limiting that is applied to all messages generated on the system. If, in the time interval defined by RateLimitIntervalSec=, more messages than specified in RateLimitBurst= are logged by a service, all further messages within the interval are dropped until the interval is over. A message about the number of dropped messages is generated. This rate limiting is applied per-service, so that two services which log do not interfere with each other's limits. Defaults to 10000 messages in 30s.

## Failure Modes and Gotchas

- journald will initially use volatile storage, until a call to `journalctl --flush` (or sending SIGUSR1 to journald) causes it to switch to persistent logging; this happens automatically on boot via systemd-journal-flush.service. If /var/log/journal does not exist and Storage= is auto (or unset on a build compiled with auto as its default), logs stay volatile and survive only until reboot.
- When Storage= is changed to "volatile", existing persistent data is not removed; in the other direction, `journalctl --flush` can move volatile data to persistent storage.
- If the file system is nearly full and either SystemKeepFree= or RuntimeKeepFree= is violated when systemd-journald is started, the limit will be raised to the percentage that is actually free. journald will then stop using more space, but it will not remove existing files to reduce the footprint again.
- Only archived files are deleted to reduce the space occupied by journal files. This means that, in effect, there might still be more space used than the SystemMaxUse= or RuntimeMaxUse= limit after a vacuuming operation is complete.
- Size values may be specified in bytes or use K, M, G, T, P, E as units (equal to 1024-based steps).

## Sources

- [journalctl(1) - systemd man page](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html) (accessed 2026-12-18)
- [journald.conf(5) - systemd man page](https://www.freedesktop.org/software/systemd/man/latest/journald.conf.html) (accessed 2026-12-18)

*Published by AllieCat Productions (online digital publishing & tools).*
