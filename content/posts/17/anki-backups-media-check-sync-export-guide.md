---
title: "Anki Backups, Media Hygiene & Safe Sync Recovery Guide: Never Lose Your Review History"
date: "2026-12-17"
lane: "17"
slug: "anki-backups-media-check-sync-export-guide"
author: "AllieCat Productions"
description: "Recover from Anki mistakes: automatic vs manual backups, .colpkg and .apkg exports, Check Media cleanup, AnkiWeb sync conflicts, and safe recovery steps."
tags: ["anki", "backups", "spaced-repetition", "media", "sync", "export"]
draft: false
categories: ["Study Systems"]
review_passes: 3
---

# Anki Backups, Media Hygiene & Safe Sync Recovery Guide: Never Lose Your Review History

Anki keeps your entire review history in one collection file. Lose that file and your
spaced-repetition schedule goes with it: due dates, ease factors, and every lapse you ever
logged. This guide separates what the official Anki manual documents from practical
study-vault habits, so you always know which is which.

All behavior below is documented on docs.ankiweb.net. Every cited URL returned HTTP 200
on access date 2026-12-17:

- Backups: https://docs.ankiweb.net/manual/backups
- Exporting: https://docs.ankiweb.net/manual/exporting
- Media: https://docs.ankiweb.net/manual/media
- Syncing with AnkiWeb: https://docs.ankiweb.net/manual/syncing

## Pre-Migration & Monthly Safety Checklist (copy-paste)

1. File > Export, choose the collection (.colpkg) format, and include media in the export
   options. Store the resulting .colpkg somewhere other than the machine holding your
   collection.
2. Keep at least one dated copy of that .colpkg off-device (external drive or cloud folder).
   Automatic backups live on your local device and do not protect you if the device breaks
   or is stolen.
3. Monthly: Tools > Check Media. Read the report of unused files and of media referenced by
   notes but missing from the media folder.
4. Sync to AnkiWeb and confirm the sync finished without a forced one-way fallback.
5. Once a quarter, confirm your AnkiWeb account is still active. Inactive accounts are
   pruned; the grace window is short.
6. After any restore: Anki disables automatic syncing and backups when you restore from a
   backup. Re-open Anki to return to normal, then run Check Media to confirm media survived.

## Export Format Table

| Format | What it contains | Scheduling | Media | Notes |
|---|---|---|---|---|
| Collection (.colpkg) | Your entire collection, all decks | Included | Optional: include-media export option; if false, no audio, images, or other media | Importing a .colpkg deletes and replaces all current cards. Older Anki called these collection.apkg. |
| Deck (.apkg) | A packaged deck: cards, notes, note types | Optional checkbox: Include Scheduling Information; if false, review history plus marked and leech tags are removed | Optional: include-media option; if false, no audio, images or other media | Use for sharing one deck. |
| Notes in Plain Text | Fields separated by tabs, HTML formatting embedded | Not carried as scheduling state | Not bundled | Re-import into the same note type updates your notes from your edits. |

## Documented Anki Behavior (official manual)

**Automatic backups.** Anki creates automatic backups of your card data. These include the
text on your cards and your scheduling information, but do not include sounds or image
files. They are stored on your local device, so they will not protect you if your device
breaks or is stolen; the manual recommends combining them with manual backups.

**Restoring.** Open Anki, choose Switch Profile from the File menu, click Open Backup, and
select the backup to restore from. Any changes made since the backup was created will be
lost. Anki disables automatic syncing and backups when you restore from a backup; close and
re-open Anki to return to normal.

**Manual .colpkg backups.** The export options for a collection package include whether all
media is included (if false, the .colpkg will not contain any audio, images or other media)
and whether to support older Anki versions (a legacy, slower, larger file versus a modern,
faster, compressed file that older clients cannot read).

**Check Media.** Tools > Check Media scans your notes and media folder. It generates a
report of files in the media folder that are not used by any notes, and media referenced in
notes but missing from your media folder. It lets you delete unused media files, tag notes
that refer to missing media files, empty the operating system's trash folder, and restore deleted files back
to your media folder. It does not scan question or answer templates; name a file with a
leading underscore (for example _dog.jpg) to make Anki ignore it when checking media.
Deleted unused media is moved into your operating system's trash folder, so it is
recoverable. Media added inside Anki (paperclip icon or pasted into a field) is copied from
its original location into the media folder next to the collection.

**Filenames with spaces or special characters.** A file called hello 100%.jpg appears as
hello%20100%25.jpg in the HTML editor, while Anki internally still uses the original
filename. To search for or rename it with Find&Replace, use the name as it appears on disk.
Exporting to a text file is another way to see the underlying representation.

**Syncing.** AnkiWeb keeps your collection synchronized across multiple devices and lets you
study online. Normal syncs merge changes from both ends. The first sync asks whether to
upload or download. If certain problems are detected while syncing, Anki forces a one-way
sync and you choose whether to keep the local collection or the AnkiWeb collection; if
changes were made on both ends, only changes on one end can be preserved. To force a full
upload or download (for example after accidentally deleting a deck on one side), check
"On next sync, force changes in one direction" in Tools > Preferences > Network, then sync
as usual and choose which side to use. Forcing a one-way sync only affects card syncing;
media is synced as normal.

**AnkiWeb inactivity pruning.** If your account has been inactive for 6 months or more and
you used the service for a week or longer, AnkiWeb sends an email that deletion is pending.
To keep the account active, log in to ankiweb.net and study a card, or sync one of your
devices within 30 days.

## Practical Study-Vault Conventions (practical Anki convention, not an Anki requirement)

- Date-stamp every manual .colpkg copy (for example anki-2026-12-17.colpkg) so restores are
  unambiguous.
- Keep two off-device copies of the collection package: one cloud, one external drive.
- Run Check Media right after importing large shared decks, because those decks often carry
  media references that do not resolve on your machine.
- Treat the first-sync upload/download choice as a one-way door: pick the side with the
  complete, current data before you press either button.
- After restoring, immediately sync and run Check Media; the restore flow disables
  automatic syncing and backups until you re-open Anki.

## Common Failure Modes & Practical Fixes

| Failure mode | Practical fix | Source |
|---|---|---|
| Restored an automatic backup and images/audio are missing | Automatic backups carry text and scheduling but no media. Re-syncing only pulls media back if AnkiWeb or another synced device still holds it; otherwise restore from a manual .colpkg exported with media included, then run Tools > Check Media. | Anki manual (Backups, Media) + This guide |
| One-way sync wiped reviews on mobile or desktop | Use Tools > Preferences > Network, check "On next sync, force changes in one direction", sync, and choose the side holding the good data. Media syncs as normal either way. | Anki manual (Syncing) + This guide |
| collection.media bloats after deleting decks | Tools > Check Media lists unused files; delete them (they go to your operating system's trash folder), then empty the trash folder from the same tool. | Anki manual (Media) + This guide |
| Media filenames with spaces or % signs break lookups | The HTML editor shows hello%20100%25.jpg while disk keeps hello 100%.jpg. Use the on-disk name for Find&Replace, or export to text to inspect the raw representation. | Anki manual (Media) + This guide |
| Notes reference media that is missing | Check Media tags notes that refer to missing media files. Restore the file from trash or re-add it via the paperclip icon, then re-check. | Anki manual (Media) + This guide |
| AnkiWeb account vanished after inactivity | Log in to ankiweb.net and study a card, or sync one device, within the 30-day window after the deletion-pending email arrives. | Anki manual (Syncing) + This guide |
| Sync keeps forcing one-way fallbacks | Finish syncing all devices once so normal merging resumes; if it persists, the manual points to the Anki support site. | Anki manual (Syncing) + This guide |

*Published by AllieCat Productions (online digital publishing & tools).*
