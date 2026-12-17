---
title: "Home Assistant Recorder Purge, Database Size Hygiene & Backup Restore Guide"
date: "2026-12-17"
lane: "10"
slug: "home-assistant-recorder-purge-database-backup-guide"
author: "AllieCat Productions"
description: "Keep Home Assistant's recorder database lean: purge_keep_days, auto_purge, auto_repack, recorder.purge actions, and a backup restore checklist."
tags: ["home-assistant", "recorder", "sqlite", "database", "backup", "self-hosted"]
draft: false
categories: ["Smart Home Utility"]
review_passes: 3
---

# Home Assistant Recorder Purge, Database Size Hygiene & Backup Restore Guide

Home Assistant's history lives in one SQLite file, and if you never tell it to
clean itself up, that file grows forever. This guide covers the documented
`recorder:` configuration keys, the purge actions, and the Backup integration
workflow, so you can keep history useful without letting the database eat your
disk. All URLs below are official home-assistant.io documentation pages,
live-checked with HTTP 200 on 2026-12-17.

Sources cited throughout:
- Recorder integration: https://home-assistant.io/integrations/recorder/
- Backup integration: https://home-assistant.io/integrations/backup/
- Common tasks, backups section: https://home-assistant.io/common-tasks/general/#backups
- Full backup walkthrough: https://home-assistant.io/common-tasks/general/backups/

## Storage Caution -- Read Before Copying

Two documented cautions from the recorder page that matter before you copy
anything (from the official docs, accessed 2026-12-17):

1. **Disk space:** the bare minimum requirement is to have at least as much
   free temporary space available as the size of your database at all times,
   because a table rebuild, repair, or repack can happen at any time and can
   result in a copy of the data on disk during the operation. For corruption
   recovery the docs go further: when SQLite hits unrecoverable corruption,
   Home Assistant moves the database aside and creates a new one, and in that
   case having at least 2.5x the database size available in free disk space is
   essential.
2. **SD card installs:** the recorder constantly saves data to the media Home
   Assistant is installed on. On a Raspberry Pi with an SD card, that can
   affect the system's reaction time and the SD card's life expectancy, so the
   docs recommend setting `commit_interval` to a higher value (e.g. 30s),
   limiting the amount of stored data (e.g. by excluding devices), or storing
   the data elsewhere.

## Quick Copy-Paste Summary / Deliverable

Copy this into your `configuration.yaml`, restart Home Assistant, and you have
a sane baseline: 10 days of history kept, nightly auto-purge on, monthly
auto-repack on, and chatty sensors filtered out before they hit the database.

```yaml
recorder:
  purge_keep_days: 10
  auto_purge: true
  auto_repack: true
  commit_interval: 5
  exclude:
    domains:
      - automation
    entity_globs:
      - sensor.demo_power_*
```

And to purge old data on demand, the docs list `recorder.purge` (cleans up old
data from the recorder database) and `recorder.purge_entities` (removes
recorded data for specific entities, domains, or patterns). Both use the
modern `action:` syntax:

```yaml
# Example: drop history for everything matching sensor.demo_power_*
- action: recorder.purge_entities
  data:
    entity_globs:
      - sensor.demo_power_*

# Or purge everything older than purge_keep_days in one shot, repacking to reclaim disk space
# (caution: repack rewrites the entire DB and needs >= 1x DB free temp space; check disk space first on small/SD installs):
- action: recorder.purge
  data:
    repack: true
```

`recorder.purge_entities` accepts `entity_id`, `domains`, and `entity_globs`
lists -- you must provide at least one -- plus `keep_days`, whose default of 0
removes all matching data right away. `recorder.purge` accepts `keep_days`
(if omitted, the recorder uses the number of days set in its configuration)
and `repack` (default false; a heavy operation that rewrites the entire
database to try to free up disk space -- check that you have at least 1x the
database size in free temporary space before running `repack: true` on tight or
SD-card installs).

## Exact Configuration / Step-by-Step Walkthrough

### Documented recorder keys (official, from the integration page)

These are the documented `recorder:` YAML keys, exactly as listed in the
official docs (accessed 2026-12-17):

> **Snapshot note:** every default quoted in this guide -- the 04:12 auto-purge
> time, the second-Sunday repack schedule, `commit_interval: 5`, and
> `purge_keep_days: 10` -- comes from the Home Assistant documentation snapshot
> of 2026-12-17. Defaults can change between releases, so check your installed
> Home Assistant version before relying on them.

| Key | Type / default | What the docs say |
|---|---|---|
| `purge_keep_days` | integer, optional, default 10 | Number of history days to keep in the recorder database after a purge. |
| `auto_purge` | boolean, optional, default true | Automatically purge the database every night at 04:12 local time. |
| `auto_repack` | boolean, optional, default true | Automatically repack the database on the second Sunday of each month, after the auto purge. |
| `commit_interval` | integer, optional, default 5 | How often (in seconds) events and state changes are committed to the database. |
| `db_retry_wait` | integer, optional, default 3 | Seconds the recorder sleeps when trying to connect to the database. |
| `include` / `exclude` | map, optional | Configure which integrations/entities are recorded, via `domains`, `entity_globs`, and `entities` lists. |

One documented caution worth acting on:

- Without a repack, the database may not decrease in size even after purging,
  which takes up disk space and can make Home Assistant slow. That is exactly
  why `auto_repack: true` is the default -- and why disabling it means you
  should schedule your own repack. The docs note this flag has no effect if
  `auto_purge` is disabled.

(The disk-space minimum, the 2.5x corruption-recovery figure, and the SD-card
guidance are covered in "Storage Caution" above, before the copy-paste block.)

### The default database file

The default, and recommended, database engine is SQLite, which requires no
configuration. The database is stored in your Home Assistant configuration
directory (`/config/`) and is named `home-assistant_v2.db`. If you switch the
recorder to another database engine, expect the existing history to be lost --
migrating data is not supported.

### Documented Backup integration pieces

From the Backup integration page and the full backups walkthrough:

- Actions: `backup.create` (creates a basic local backup) and
  `backup.create_automatic` (creates a backup using your configured automatic
  backup settings).
- Backups are encrypted by default and stored in a compressed archive file
  (`.tar`), stored locally by default.
- Automatic backup setup: go to Settings > System > Backups, select
  Set up backups, and the Encryption key step opens. Under Download emergency
  kit, select Download and store the file somewhere safe -- you need the
  encryption key in the emergency kit to restore your backups. The automatic
  backup process creates a backup on a schedule and also deletes old automatic
  backups.
- Sensors exposed by the integration include Backup Manager state, Next
  scheduled automatic backup, Last attempted automatic backup, and Last
  successful automatic backup -- handy for automations that watch backup
  health.
- Restore behaviour: on the login screen after a restore, enter the credentials
  of the system from which you took the backup; the login password and username
  must match the ones you used at the time the backup was taken.
- A documented failure symptom to watch for: "The provided encryption key was
  incorrect", plus error states like `password_incorrect` and
  `decrypt_on_download_not_supported`.

### Backup Restore Verification Checklist

Work through this list after any restore (practical Home Assistant convention,
not an official requirement, built directly from the documented behaviour
above):

1. The encryption key emergency kit is stored somewhere you can actually reach
   it, and you have tested opening it.
2. After restore, login succeeds with the username and password used at backup
   time.
3. The dashboard shows the elements as they were when the backup was created.
4. Battery-powered devices are woken or re-paired if any show as unavailable.
5. Network storage shares are checked under Settings > System > Storage; if a
   share cannot be reached during restore, its settings are still restored, so
   make sure the share itself is available.
6. If the previous installation had certificates enabled directly for the http
   integration, note that after restore the instance may only respond to
   `https://` requests.
7. Trigger a manual backup with `backup.create` immediately after restore and
   confirm it completes without the "This backup was not created
   successfully. Some data is missing." symptom.

### Documented vs convention, stated plainly

Documented in the official pages: the key names and defaults in the table
above -- including `purge_keep_days: 10`, `auto_purge: true`, and
`auto_repack: true` -- the `recorder.purge` / `recorder.purge_entities`
actions, the `home-assistant_v2.db` filename, the 04:12 auto-purge time, the
second-Sunday repack schedule, the encryption emergency kit, and the restore
login rule.

Practical Home Assistant convention, not an official requirement: the choice
to exclude the `automation` domain from recording, lowering `purge_keep_days`
further on small storage, and the order of the checklist above. The docs
recommend periodic purging when you disable `auto_purge`; how often you do it
yourself is up to you.

## Common Failure Modes & Practical Fixes

| Failure mode | What happens | Practical fix | Source |
|---|---|---|---|
| Runaway SQLite growth from chatty sensors | `home-assistant_v2.db` grows indefinitely and Home Assistant gets slow | Use `exclude.domains` and `exclude.entity_globs` (e.g. `sensor.demo_power_*`) to stop recording noisy entities; lower `purge_keep_days` | Official recorder docs + this guide |
| Disk space not reclaimed after purge | Purging removes rows but the file keeps its size | Keep `auto_repack: true` (default) so the monthly repack runs; if disabled, schedule your own repack | Official recorder docs |
| Losing the Backup encryption key | Backups cannot be restored | Download the emergency kit during the Encryption key step in Settings > System > Backups and store it somewhere safe | Official backup docs |
| Restore blocked or stuck | Restore shows "Not found" or appears stuck; a backup reads as corrupted | Check the documented symptoms list; re-create the backup with `backup.create` and verify it completes | Official backup docs |
| Backing up mid-write | Backup created with errors: "This backup was not created successfully. Some data is missing." | Re-run the backup after the instance is idle; confirm via the Last successful automatic backup sensor | Official backup docs + this guide |

*Published by AllieCat Productions (online digital publishing & tools).*
