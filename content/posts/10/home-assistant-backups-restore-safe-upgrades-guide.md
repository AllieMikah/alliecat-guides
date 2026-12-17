---
title: "Home Assistant Backups, Off-Device Copies & Safe Restore Guide: Upgrade Without Bricking Your Smart Home"
date: "2026-12-17"
lane: "10"
slug: "home-assistant-backups-restore-safe-upgrades-guide"
author: "AllieCat Productions"
description: "Back up Home Assistant before upgrading: automatic vs manual backups, off-device copies, the emergency kit, and a safe step-by-step restore checklist."
tags: ["home-assistant", "backup", "restore", "smart-home", "home-lab"]
draft: false
categories: ["Smart Home Utility"]
review_passes: 3
---

# Home Assistant Backups, Off-Device Copies & Safe Restore Guide: Upgrade Without Bricking Your Smart Home

Upgrading Home Assistant is where smart homes die. A bad update, a corrupted card, or a restore that quietly drops your app (add-on) data and your whole automation stack goes with it. This guide uses only the official Home Assistant documentation (all five official documentation pages accessed 2026-12-17) and separates documented behavior from practical convention, so you always know which is which.

All examples below use generic room and device names (for example, `light.living_room_main`, `sensor.hallway_motion`) and generic paths. Swap in whatever matches your own setup.

## Pre-Upgrade Backup & Restore Verification Checklist

Copy this block into your notes and run it before every upgrade. It is the whole game: backup first, verify the backup, test the restore, then upgrade.

```text
[ ] 1. Create a manual backup right now (do not rely on the automatic schedule alone).
[ ] 2. Note the backup slug name and size from the backup list.
[ ] 3. Download/copy that backup to a second physical device (off-device copy).
[ ] 4. Confirm the copy exists on the second device (file present, size matches).
[ ] 5. Store your backup password / emergency kit key somewhere safe and separate.
[ ] 6. Run a configuration check before upgrading.
[ ] 7. Read the release notes / breaking changes for the target version.
[ ] 8. Upgrade.
[ ] 9. After upgrade: run a configuration check, confirm core services start,
      confirm your critical automations and entities report state.
[ ] 10. Test-restore procedure documented: know the exact restore command/path
       you would use if this upgrade bricks the instance.
```

Why step 1 is manual: the official Backup Manager integration documentation lists two distinct services. `backup.create` "Creates a basic local backup of your Home Assistant instance," and `backup.create_automatic` "Creates a backup using your configured automatic backup settings." Those are two different operations; an automatic schedule you never configured is not a backup.

## Backup Scope Table: What a Backup Includes

Backups are encrypted by default and stored as a compressed archive file (.tar). On Home Assistant OS, "you choose what a backup contains" -- the official Backups docs list these parts:

| Scope | What it covers | Source |
|---|---|---|
| Home Assistant settings | "the bare minimum needed to restore the system. They include the config folder and the SSL certificates in the ssl folder. Automatic backups always include them." | Official Backups docs (accessed 2026-12-17) |
| History | "the historical data of your sensors, including your energy dashboard. It's stored in the default database." A MariaDB or PostgreSQL database on another system is not included. | Official Backups docs (accessed 2026-12-17) |
| Media | "the media folder, for example, with camera recordings." | Official Backups docs (accessed 2026-12-17) |
| Share folder | "the share folder. Apps often use it for custom or older configurations." | Official Backups docs (accessed 2026-12-17) |
| Apps | "lets you include all apps, no apps, or the apps that you select." Installed apps (historically called add-ons in older Home Assistant docs and actions) and their data are backed up under Apps. | Official Backups docs (accessed 2026-12-17) |
| Full vs partial backup | "A full backup contains all of these parts, unless you exclude the history. A partial backup contains only the parts that you choose." | Official Backups docs (accessed 2026-12-17) |
| Data disk scope (Home Assistant OS) | "This data disk contains not only user data but also most of the Home Assistant software, including Home Assistant Core" -- so a disk-level copy and an instance backup are different layers | Official OS common-tasks docs (accessed 2026-12-17) |
| Off-device copy | A copy of the backup file stored on a second physical device or remote location. The docs recommend it: "It is recommended to keep a copy on another system (outside of Home Assistant) and ideally also one off-site." Treating that copy as mandatory is a practical convention, not a hard Home Assistant requirement. | This guide + Official Backups docs (accessed 2026-12-17) |
| Emergency kit | A text file holding the encryption key needed to restore encrypted backups: "The backup emergency kit is a text file with this key." Keeping it safe off-device is a practical convention, not a hard Home Assistant requirement. | This guide + Official emergency kit docs (accessed 2026-12-17) |

Documented behavior worth knowing: the Backup Manager integration exposes sensors for "Next scheduled automatic backup," "Last attempted automatic backup," "Last successful automatic backup," and "Last successful automatic backup size." Those four sensors are your fastest way to confirm backups are actually happening instead of assuming they are.

## Restoring: Documented Paths

- **During onboarding:** the official Backups docs describe "Restoring a backup during onboarding": "You can use a backup during the onboarding process to restore your configuration." The docs note this also works for migration -- "use the backup of the old device on the new device" -- and list the backup emergency kit (the key needed to decrypt the backup) among the prerequisites.
- **From the running instance:** the general common-tasks docs state: "To create, store, download, or restore a backup, refer to Backups." The Backup Manager integration docs list "Restoring a backup" as a documented action section.
- **From the command line (Home Assistant OS):** the OS common-tasks docs give three commands:
  - `ha backups list` -- "lists backups and their slugnames"
  - `ha backups restore slugname` -- "restores a specific backup"
  - `ha backups new --name nameofbackup` -- "create a backup"

Practical convention (not a Home Assistant requirement): before any upgrade, write the exact restore command you would run on this instance on a sticky note. If the upgrade bricks the box, you will not be reading docs at 11pm wondering which slugname to type.

## Moving the System Disk (SD card to SSD and beyond)

The official OS common-tasks docs describe migrating the data disk: you can move the data partition to "a second internal SSD or HDD, or a USB-attached SSD or HDD," and the docs note the data disk contains user data plus most of the Home Assistant software. Two documented cautions from that page:

1. Make sure the new system "has completed the basic onboarding steps, including the last steps where devices are discovered automatically" before swapping the disk.
2. The docs explicitly discuss the situation of the data disk (partition) living on the boot drive, "such as the SD card," at this point -- which is exactly the fragile setup most people start with.

Practical convention: treat the SD card as a consumable. Cards die. An SSD behind the same instance is a durability upgrade, and a backup taken right before the swap is your insurance policy.

## Common Failure Modes & Practical Fixes

| Failure mode | Practical fix | Source |
|---|---|---|
| Backups stored only on the same SD card/SSD that dies | Keep one copy on a second physical device; verify the copy exists before every upgrade (checklist steps 3-4) | This guide |
| Losing the backup password / emergency kit | Store the key separately from the instance; the official emergency kit docs note "The backup emergency kit is a text file with this key" needed to decrypt encrypted backups -- keep a copy off the box | This guide + Official emergency kit docs |
| Upgrading without reading breaking changes or testing the restore | Read release notes first (checklist step 7); test-restore procedure written down before upgrading (checklist step 10) | This guide |
| Restore that misses app (add-on) data | Confirm "Last successful automatic backup size" sensor and the backup list size before and after; on Home Assistant OS a backup covers the apps you select ("A full backup contains all of these parts, unless you exclude the history"), but a broken upload shows up as `upload_failed` or `password_incorrect` error states the Backup Manager integration documents | This guide + Official Backups docs |
| Automatic backups assumed but never configured | Check the "Next scheduled automatic backup" sensor; if it is empty, run `backup.create` manually until the schedule is real | This guide + official backup integration docs |

## Sources (official documentation only)

- https://home-assistant.io/integrations/backup/ -- accessed 2026-12-17
- https://home-assistant.io/common-tasks/os/ -- accessed 2026-12-17
- https://home-assistant.io/common-tasks/general/ -- accessed 2026-12-17
- https://home-assistant.io/common-tasks/general/backups/ -- accessed 2026-12-17
- https://home-assistant.io/more-info/backup-emergency-kit/ -- accessed 2026-12-17

*Published by AllieCat Productions (online digital publishing & tools).*
