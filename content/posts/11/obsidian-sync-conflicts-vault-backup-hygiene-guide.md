---
title: "Obsidian Sync Conflicts, Cloud-Folder Collisions & Safe Vault Backup Checklist"
date: "2026-12-17"
lane: "11"
slug: "obsidian-sync-conflicts-vault-backup-hygiene-guide"
author: "AllieCat Productions"
description: "Checklist-first guide to Obsidian Sync conflicts, cloud-folder collisions, and safe vault backup hygiene, using official Obsidian Help docs only."
tags: ["obsidian", "obsidian-sync", "note-taking", "backup", "sync-conflicts"]
draft: false
categories: ["Digital Templates"]
review_passes: 3
---

# Obsidian Sync Conflicts, Cloud-Folder Collisions & Safe Vault Backup Checklist

Obsidian Sync is a first-party paid service, and it behaves differently from putting your vault in iCloud, Dropbox, or OneDrive. This guide sticks to the official Obsidian Help docs (all URLs live-checked HTTP 200 on 2026-12-17) and clearly labels practical conventions where they are conventions, not requirements.

## Quick Copy-Paste Summary / Deliverable

### Pre-Migration & Backup Safety Checklist

Run this before you move a vault or enable a second sync mechanism:

1. **Pick ONE authoritative sync mechanism per vault.** Obsidian Sync OR a cloud folder (iCloud/Dropbox/OneDrive/Google Drive) -- not both on the same vault. The official docs recommend against running Obsidian Sync alongside cloud storage services because it can cause conflicts.
2. **Back up before you move anything.** Copy the whole vault folder (notes plus the `.obsidian/` config folder) to a separate location. Sync is not a backup -- see the matrix below.
3. **Check where the vault actually lives.** Vaults under `Desktop` or `Documents` on Windows, or in the iCloud folder on iOS, are almost always being touched by a third-party service.
4. **Configure conflict resolution on every device.** The setting is device-specific; Obsidian Sync will not propagate your choice to other devices.
5. **Keep filenames safe across operating systems.** Obsidian respects the filename limits of the OS you create the note on; if you sync across devices, use names that are valid everywhere.
6. **Set your deleted-file behavior deliberately** under Settings > Files & Links: System trash, Obsidian trash (`.trash` folder in the vault), or Permanently delete. Note that "Permanently delete" has no restore path.

### Sync vs Backup Matrix

| Need | Mechanism | Why |
| --- | --- | --- |
| Same notes on several devices | Obsidian Sync (or one cloud folder, your choice) | Sync propagates changes and resolves conflicts |
| A restore point you can rewind | Separate copy/backup of the vault folder | Sync pushes deletions and edits to every device immediately |
| Both | Obsidian Sync + a scheduled backup copy | Docs note cloud storage may play a role in a backup strategy |

Obsidian Sync also keeps a version history (live-checked on 2026-12-17): a record of changes you can restore notes and attachments from. Retention depends on your Sync plan -- notes are kept for 1 month on Standard and 12 months on Plus -- and older attachment versions are stored for two weeks. On top of that, the File recovery core plugin keeps local snapshots on each device (7 days by default). These are restore aids, not a scheduled backup copy.

Practical Obsidian convention, not an Obsidian requirement: treat "it synced" as "it propagated," never as "it is safe." A conflict file or a synced deletion is evidence of propagation, not of preservation.

## Exact Configuration / Step-by-Step Walkthrough

### 1. Move the vault out of a third-party cloud folder

The official Switch to Obsidian Sync doc lists where vaults typically get double-synced:

- Windows: `%USERPROFILE%\Desktop` or `%USERPROFILE%\Documents`
- macOS: `~/Desktop` or `~/Documents`
- iOS: the iCloud folder within the Files app
- Any folder under a syncing service, e.g. `Drive/my-vault`, `Dropbox/my-vault`

Recommended vault locations per the docs, in order for Windows: a non-C, non-network drive (e.g. `D:\`), then `C:\Vaults`, then `%USERPROFILE%\Vaults` (with OneDrive set not to remove files). macOS: `~/vaults`. iOS/iPadOS: store the vault On My iPhone or On the Device. Android: the `Documents/` folder on the device.

On desktop, use the built-in vault move (Settings > Manage vaults > Move vault to a different folder). On mobile, Obsidian is sandboxed, so you move the folder with the OS file manager. The documented iOS path: back up the vault, create a new vault on the device with Save in iCloud Drive disabled, force quit Obsidian on all devices to pause Sync, long-press the vault under iCloud Drive > Obsidian in the Files app, move it to On My iPhone/Device > Obsidian, tap Copy, delete the old iCloud folder, then reopen Obsidian -- the vault icon instead of the cloud icon confirms it left iCloud Drive.

### 2. Configure conflict resolution (Obsidian 1.9.7+)

Settings > Sync > Conflict resolution offers two modes:

- **Automatically merge (default):** Sync combines changes from different devices into one file. It saves all edits but may create duplicate text or formatting problems you fix manually.
- **Create conflict file:** Sync leaves a separate file instead of merging. The naming pattern is `original-note-name (Conflicted copy device-name YYYYMMDDHHMM).md` -- for example, `Meeting notes (Conflicted copy MyMacBook2 202411281430).md`. The conflict file holds the changes from the device where the conflict was detected; the original keeps the remote version. Compare and merge manually.

How Obsidian Sync handles conflicts by file type (documented behavior):

- Markdown files: merged using Google's diff-match-patch algorithm.
- All other file types, including canvases: last modified wins.
- Settings files (e.g. plugin settings): JSON merged with local keys applied on top of remote keys.

Conflicts happen more often when you work offline, because there are more changes and longer gaps between syncs. To audit what happened, open the Sync log (Status icon and messages) and filter for "Merge Conflicts" or search "Conflict".

### 3. Recover deleted or lost notes

- Deleted files go to System trash (default), the vault `.trash` folder, or nowhere at all, depending on your Files & Links setting -- check which one you are on before you need it.
- If Sync downloads a remote version over a note you just created locally (common with Daily notes or Templater startup templates), Sync keeps the remote version without merging; the docs point to File recovery for getting the local version back. File recovery is a core plugin (live-checked as a primary source on 2026-12-17): it saves complete snapshots of your notes at regular intervals -- by default a minimum of 5 minutes apart, kept for 7 days, both configurable under Settings > Core plugins > File recovery -- and snapshots capture full file content, so you can restore any previous version. Snapshots live in global settings outside the vault, and the docs note File recovery is not a complete backup solution.
- Restoring a file on one device can make it disappear on another when the filename has illegal characters -- the Sync log marks those messages as skipped.

## Common Failure Modes & Practical Fixes

| Failure mode | What happens | Practical fix | Source |
| --- | --- | --- | --- |
| iCloud/OneDrive/Dropbox run alongside Obsidian Sync on the same vault | Conflicts, duplicate notes, files disappearing | Keep one authoritative sync mechanism; move the vault to a recommended location | This guide + Switch to Obsidian Sync doc |
| Sync mistaken for backup | A synced deletion propagates everywhere instantly | Keep a separate scheduled backup copy of the vault folder | This guide |
| `.obsidian/` config conflicts across devices | Plugin and app settings diverge; JSON merges apply local keys on top of remote | Configure conflict resolution on every device; expect settings merges | Troubleshoot Obsidian Sync doc |
| Missing attachments | Image embeds break when the attachment file is not in the vault or was renamed outside Obsidian | Rename notes inside Obsidian so links update automatically; keep attachments inside the vault | Manage notes doc + this guide |
| Files vanish on Windows right after restore | Windows Defender quarantines files containing code blocks | Check Defender quarantine; restore and add an exclusion if needed | Troubleshoot Obsidian Sync doc |
| Android deletes received attachments | Google/Android Photos manages the files | Add a `.nomedia` file on the Android device (the Android Nomedia plugin automates it; `.nomedia` files are not synced by Obsidian Sync) | Troubleshoot Obsidian Sync doc |
| Note created on startup gets overwritten | Local creation is replaced by the remote version within minutes | Use File recovery to restore the local version | Troubleshoot Obsidian Sync doc |

Practical Obsidian convention, not an Obsidian requirement: run the checklist top-to-bottom after every Obsidian major update -- conflict behavior and settings have changed across versions (conflict resolution options arrived in 1.9.7).

## Sources

All URLs live-checked HTTP 200 on 2026-12-17 (access date), pinned to obsidian-help commit `50c20c5bae8441eb229711dd85c52f9c15f4e4b1` (master at access time) so they cannot drift:

1. Troubleshoot Obsidian Sync -- https://raw.githubusercontent.com/obsidianmd/obsidian-help/50c20c5bae8441eb229711dd85c52f9c15f4e4b1/en/Obsidian%20Sync/Troubleshoot%20Obsidian%20Sync.md
2. Switch to Obsidian Sync -- https://raw.githubusercontent.com/obsidianmd/obsidian-help/50c20c5bae8441eb229711dd85c52f9c15f4e4b1/en/Obsidian%20Sync/Switch%20to%20Obsidian%20Sync.md
3. Manage notes -- https://raw.githubusercontent.com/obsidianmd/obsidian-help/50c20c5bae8441eb229711dd85c52f9c15f4e4b1/en/Files%20and%20folders/Manage%20notes.md
4. File recovery -- https://raw.githubusercontent.com/obsidianmd/obsidian-help/50c20c5bae8441eb229711dd85c52f9c15f4e4b1/en/Plugins/File%20recovery.md
5. Version history -- https://raw.githubusercontent.com/obsidianmd/obsidian-help/50c20c5bae8441eb229711dd85c52f9c15f4e4b1/en/Obsidian%20Sync/Version%20history.md

Canonical equivalents: help.obsidian.md (Sync troubleshooting, switching to Obsidian Sync, managing notes).

*Published by AllieCat Productions (online digital publishing & tools).*
