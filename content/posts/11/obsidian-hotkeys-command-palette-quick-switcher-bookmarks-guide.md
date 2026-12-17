---
title: "Obsidian Keyboard Navigation Guide: Command Palette, Quick Switcher, Bookmarks & Custom Hotkeys"
date: "2026-12-17"
lane: "11"
slug: "obsidian-hotkeys-command-palette-quick-switcher-bookmarks-guide"
author: "AllieCat Productions"
description: "Master Obsidian keyboard navigation: Command Palette, Quick Switcher, Bookmarks and custom hotkeys, with exact shortcuts and a practical cheat sheet."
tags: ["obsidian", "keyboard-shortcuts", "productivity", "note-taking"]
draft: false
categories: ["Digital Templates"]
review_passes: 3
---

# Obsidian Keyboard Navigation Guide: Command Palette, Quick Switcher, Bookmarks & Custom Hotkeys

Obsidian's keyboard navigation runs on four core pieces: the Command palette, the Quick switcher, the Bookmarks plugin, and customizable hotkeys. This guide quotes the official Obsidian help documentation so you can wire the whole navigation layer from your keyboard.

## Quick Copy-Paste Summary

```text
Ctrl+P    (Cmd+P on macOS)   open the Command palette
Ctrl+O    (Cmd+O on macOS)   open the Quick switcher
Ctrl+Enter (Cmd+Enter)       open the selected note in a new tab
Shift+Enter                  create a note with the exact typed name
Enter                        open the selected note (Quick switcher)
```

Quick switcher extras, straight from the docs:

- If the search text matches no notes, press `Enter` to create a note with that name.
- With an empty search term, the Quick switcher shows the most recent notes. Press the `Down` arrow, then `Enter`, to toggle between two notes.
- Hotkeys are managed in **Settings -> Hotkeys**; select the plus (+) icon next to a command, press your combination, and select **Save**.

## Step-by-Step Walkthrough

### 1. Run any command from the Command palette

The Command palette lets you run any command directly from your keyboard. Per the docs:

1. Press `Ctrl+P` (or `Cmd+P` on macOS) to open the Command palette.
2. Type the name of the command you want to run.
3. Navigate to the command using the arrow keys.
4. Press `Enter`.

The Command palette supports fuzzy matching, allowing you to search for commands even if you don't know their exact names. For example, typing "scf" will find the Save current file command.

### 2. Pin your most-used commands

"You can pin frequently used commands at the top of the Command palette to quickly access them without having to type their name." To pin one:

1. Open **Settings**.
2. In the sidebar, click **Command palette** under **Plugin options**.
3. Next to **New pinned command**, click **Select a command**.
4. Select the command you want to pin from the list.
5. Press `Enter`.

To unpin, click the cross icon next to the command under **Pinned commands**. As of version 1.8.3, recently used commands also appear at the top of the palette, though "When you start filtering, shorter commands will be prioritized over recently used ones."

### 3. Search and open notes with the Quick switcher

The Quick switcher "lets you search and open notes using only your keyboard." Open it with `Ctrl+O` (or `Cmd+O` on macOS). On desktop you can also select **File -> Open Quickly...** in the app menu; on mobile, when you're not editing a note, tap the plus icon at the bottom center of the app.

Type to search for a note by name or alias, navigate with the arrow keys, and press `Enter` to open. Fuzzy matching applies: "File suggestions match letters in order, even if you skip some. For example, `dn` can match `Daily notes`."

### 4. Create notes and open them in new tabs

If the text doesn't match any notes, press `Enter` to create a note with that name. Even when similar notes exist, `Shift+Enter` creates a note with the exact name. Press `Ctrl+Enter` (or `Cmd+Enter` on macOS) to open the selected note in a new tab.

### 5. Bookmark anything you use often

Bookmarks is a core plugin. A bookmark is a "shortcut" that immediately takes you to the bookmarked item. You can add bookmarks to Files, Folders, Graphs, Searches, Headings, Blocks, and Links. Open the Bookmarks tab from the left sidebar, or run **Bookmarks: Show bookmarks** from the Command palette. Adding a bookmark opens the **Add bookmark** dialog, where you can set an optional title and assign it to a bookmark group.

Practical routes from the docs:

- File: right-click a file in the File explorer and click **Bookmark**, or press `Ctrl+P`, search for the **Bookmark** command, and press `Enter`.
- Folder: right-click a folder in the File explorer and click **Bookmark**.
- Search: enter a search term, select the three dots icon next to the number of results, and select **Bookmark**.
- Graph: right-click the tab with the graph view and select **Bookmark**. Note: "You can't bookmark local graphs."
- Heading: right-click the heading and select **Bookmark this heading**, or use the **Bookmark heading under cursor** command.
- Block: use the **Bookmark block under cursor** command.

### 6. Organize with bookmark groups

"You can bookmark items and organize them into bookmark groups to find them easier. You can expand and collapse bookmark groups to show or hide the bookmarks in them." Create a group with **New bookmark group** at the top of the Bookmarks tab, drag bookmarks between groups, and right-click a group to select **Remove** (this removes the group and all bookmarks in it). You can also bookmark multiple files at once by pressing `Alt` to select files, or `Shift` to select a range, then right-click and select **Bookmark**. In a tab group, select the down arrow in the upper-right corner and choose **Bookmark 3 tabs**, where 3 is the number of tabs in the group.

### 7. Set and remove custom hotkeys

"Hotkeys are customizable keyboard shortcuts for Obsidian commands. You can assign any keyboard combination to trigger commands like opening files, inserting templates, or toggling plugins." They are different from system shortcuts (like `Ctrl+C`), which come from your operating system and cannot be customized in Obsidian.

To set a hotkey: open **Settings -> Hotkeys**, find the command in the list or use the search filter, select the plus (+) icon next to the command, press the keyboard combination you want, and select **Save**. You can assign multiple hotkey combinations to a single command by selecting the plus (+) icon again. To remove one, select the X icon next to the keyboard combination. To show only commands that have assigned hotkeys, select the filter icon in **Settings -> Hotkeys**.

Non-US keyboard layouts: "Hotkeys are displayed as they would appear on a US keyboard layout. Even if the displayed combination doesn't match your keyboard layout, the hotkey will work based on the actual keys you pressed (as long as you don't change your keyboard layout)."

### 8. The fastest way to check a command's hotkey

"The fastest way to see the hotkey set for a command is to find the command in the Command palette. If there's a hotkey listed for that command, it's set."

## Keyboard Navigation Cheat Sheet

| Action | Windows / Linux | macOS |
| --- | --- | --- |
| Open Command palette | `Ctrl+P` | `Cmd+P` |
| Open Quick switcher | `Ctrl+O` | `Cmd+O` |
| Open selected note | `Enter` | `Enter` |
| Open selected note in a new tab | `Ctrl+Enter` | `Cmd+Enter` |
| Create note with exact typed name | `Shift+Enter` | `Shift+Enter` |
| Toggle between two recent notes | `Down`, then `Enter` | `Down`, then `Enter` |
| Navigate command/note lists | Arrow keys | Arrow keys |
| Manage custom hotkeys | Settings -> Hotkeys | Settings -> Hotkeys |

## Core Navigation Tools Comparison

| Tool | Default shortcut | What it does | Documented specifics |
| --- | --- | --- | --- |
| Command palette | `Ctrl+P` / `Cmd+P` | Run any command from the keyboard | Fuzzy matching; recently used commands at top as of 1.8.3; pin commands under Plugin options |
| Quick switcher | `Ctrl+O` / `Cmd+O` | Search and open notes by name or alias | `Ctrl+Enter` opens in a new tab; `Shift+Enter` creates the exact name; Excluded files patterns are deprioritized |
| Bookmarks | None required (sidebar tab) | Shortcut to files, folders, graphs, searches, headings, blocks, links | Bookmark groups; drag to reorder; Alt/Shift multi-select; local graphs cannot be bookmarked |
| Hotkeys | Configurable per command (manage in Settings -> Hotkeys) | Custom shortcuts for any command | Multiple combos per command; filter shows only assigned hotkeys; displayed as US layout but works on actual keys pressed |

## Common Keyboard-Workflow Failure Modes & Practical Fixes

| Failure mode | What happens | Practical fix |
| --- | --- | --- |
| Quick switcher seems to skip files | Files matching your Excluded files patterns are deprioritized in results | Review Settings -> Excluded files; documented behavior, not a bug |
| Recently used commands sink while typing | Filtering prioritizes shorter command names over recently used ones | Expected per the 1.8.3 note; pin the command instead |
| Hotkey collision between two commands | A combination assigned twice triggers ambiguously (practical convention, not documented in the Obsidian Hotkeys guide) | Use the filter icon in Settings -> Hotkeys to audit assigned combos and reassign |
| OS or window manager intercepts the shortcut | The system shortcut fires before Obsidian sees it (convention) | Pick a combination the OS leaves alone, or remap in Settings -> Hotkeys |
| Bookmarking a heading, then renaming it later | The bookmark may point at a stale heading (convention) | Re-create the bookmark after renaming, or use **Bookmark heading under cursor** fresh |
| Local graph cannot be bookmarked | Right-clicking a local graph tab offers no Bookmark option | Documented: "You can't bookmark local graphs"; bookmark the global graph instead |
| Mobile Quick switcher won't open while editing | The plus icon route is only available when you're not editing a note | Documented: tap the plus icon at bottom center when not editing |
| Hotkey shows the wrong keys on a non-US layout | Display assumes a US keyboard layout | Documented: it still works based on the actual keys you press |

## Sources

- Command palette: https://raw.githubusercontent.com/obsidianmd/obsidian-help/master/en/Plugins/Command%20palette.md (accessed 2026-12-17)
- Quick switcher: https://raw.githubusercontent.com/obsidianmd/obsidian-help/master/en/Plugins/Quick%20switcher.md (accessed 2026-12-17)
- Bookmarks: https://raw.githubusercontent.com/obsidianmd/obsidian-help/master/en/Plugins/Bookmarks.md (accessed 2026-12-17)
- Hotkeys: https://raw.githubusercontent.com/obsidianmd/obsidian-help/master/en/User%20interface/Hotkeys.md (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
