---
title: "Obsidian Workspaces, Tabs, Pop-Out Windows & Sidebar Layout Guide"
date: "2026-12-17"
lane: "11"
slug: "obsidian-workspaces-tabs-popout-windows-sidebar-layout-guide"
author: "AllieCat Productions"
description: "Organize Obsidian with sidebars, tab groups, pop-out windows, linked views, reading and editing modes, and named Workspaces layouts you can save."
tags: ["obsidian", "workspace", "tabs", "sidebar", "layout", "pkm"]
draft: false
categories: ["Digital Templates"]
review_passes: 3
---

# Obsidian Workspaces, Tabs, Pop-Out Windows & Sidebar Layout Guide

Obsidian's workspace is the main container for everything you see on screen. Get it organized once and every note-taking session starts clean. This guide covers the six moving parts: workspace anatomy, sidebars, tabs and tab groups, pop-out windows, reading/editing views, and the core Workspaces plugin for saving named layouts.

## Workspace anatomy

The documented desktop layout breaks down like this:

- **Ribbon**: runs vertically on the left side of the app, when turned on.
- **Sidebars**: on the left and right side, and they can be collapsed. Sidebars hold their own tab groups (which can be split vertically) and sidebar tabs.
- **Tab groups**: in the central content area, and they can be split vertically or horizontally. Each note also has a More options menu in the upper-right corner.
- **Status bar**: in the bottom right corner.

On mobile, tabs are managed from the tab counter in the Navigation bar, sidebars open with left and right swipe gestures, the Navigation bar sits at the bottom of the screen, the Ribbon menu lives inside the Navigation bar, and an Editor toolbar appears above the keyboard when editing.

## Sidebars: tabs, pinning, and tab groups

Obsidian has two sidebars: a left sidebar and a right sidebar. Sidebars hold tabs created by plugins, such as Backlinks, Outgoing links, and the File explorer. On desktop, you can also drag notes into the sidebar to keep them visible alongside your main editor.

On desktop and larger tablets, the left sidebar can also show the Ribbon. On mobile and smaller tablets, the sidebars are collapsed by default. You can open a collapsed sidebar by selecting the left or right expand icon; on mobile you can also swipe, or use the *Toggle left* / *Toggle right* command palette options.

How tabs get into a sidebar:

- **Enable a plugin**: many plugins automatically create sidebar tabs when enabled. Go to **Settings -> Community plugins** (or **Core plugins**) and enable the plugin for the tab you want.
- **Run a command**: use the command palette to search for commands that open specific tabs, such as "Backlinks" or "Outgoing links".
- **Drag a note** (desktop only): drag a note from the File explorer or from an editor tab into the sidebar.

By default, plugins create new tabs instead of new tab groups. If you closed a tab and want it back, these same methods reopen it.

Pinning a sidebar tab changes how it updates. Drag a tab over to the sidebar to pin it:

- **Notes and Bases**: a pinned note or base tab stays in place. New notes open as separate tabs in the main editor instead of replacing the pinned tab.
- **Panes** (like Backlinks or Outgoing links): a pinned pane stays focused on the last selected note. Selecting a different note does not update the pinned pane.

Sidebar tab groups work the same way as the main area: drag a tab icon above or below a current tab group to create a new one (the highlighted area shows where it will land), and close a group by closing all its tabs or dragging them into existing groups.

## Tabs and tab groups

Tabs in Obsidian work much like tabs in other apps, such as web browsers. You can open as many tabs as you want, and you can arrange tabs to create custom layouts that persist until the next time you open the app.

**Open a new tab:** select **New tab** at the top of the window, next to the last tab on the right, or use the shortcut:

```text
Windows/Linux: Ctrl+t
macOS:         Cmd+t
```

**Open a link:** selecting a link opens it in the active tab; hold `Ctrl` (`Cmd` on macOS) and select it to open in a new tab. The modifier keys for opening links:

| Action | macOS | Windows/Linux |
|---|---|---|
| Navigate | none | none |
| New Tab | Cmd (plus Shift in Source Mode) | Ctrl (plus Shift in Source Mode) |
| New Tab Group | Cmd + Option | Ctrl + Alt |
| New Window | Cmd + Option + Shift | Ctrl + Alt + Shift |

**Organize:** every tab belongs to a tab group. Drag and drop tabs to rearrange them within a group, move them to a different group, or create a new one. While dragging, drop zones highlight to show where the tab will land. Some tabs can only live in one of the sidebars. Tabs in sidebars only show the icon; hover over the icon to see the tab title in a tooltip.

**Split a tab group:** right-click a tab and select **Split right** or **Split down** to create a new tab group with that tab, or drag a tab to the bottom of another tab.

**Resize:** hover over an edge of a tab group until it highlights, then drag. Sidebars resize the same way, which makes more space for the tab groups in the middle.

**Move a tab to a new window:** drag the tab outside the application window, or use the command palette option **Move current tab to new window**. To move it to another existing window, drag it to that window.

**Pin a tab:** right-click the tab in the main editor and select **Pin**. Links in a pinned tab always open in a separate tab. Select **Unpin** to reverse it.

**Switch between tabs** with these shortcuts:

| Switch to | macOS | Windows/Linux |
|---|---|---|
| Next tab | Ctrl+Tab | Ctrl+Tab |
| Previous tab | Ctrl+Shift+Tab | Ctrl+Shift+Tab |
| First tab on the left | Cmd+1 | Ctrl+1 |
| 2nd to 8th tab | Cmd+2..8 | Ctrl+2..8 |
| Last tab on the right | Cmd+9 | Ctrl+9 |
| Recently closed tab | Cmd+Shift+T | Ctrl+Shift+T |

**Stack tab groups:** select the down arrow at the upper right corner of the tab group, then select **Stack notes** to slide tabs over other tabs in the same group. Tab stacks are inspired by Andy Matuschak's sliding notes.

**Linked views:** linked views are tabs that reference a different tab. When the content of the referenced tab changes, the linked view changes as well. For note tabs you can open Graph view (local), Backlinks, or Outline as a linked view: select **More options** in the upper right corner of the note, then under **Open linked view** pick the one you want.

**Save layouts:** window layouts can be saved and restored with the Workspaces plugin, covered below.

## Pop-out windows

Pop-out windows are only available on Desktop. You can open separate pop-out windows in Obsidian. Each pop-out window is associated with its respective vault window. If you close a vault window, all of its pop-out windows will close as well. Files can only be moved between windows associated with the same vault.

**Open a file in a new window:**

- **File explorer:** right-click a note and select **Open in new window**.
- **Command palette:** select **Open current tab in new window**.
- **Tab:** right-click a tab and select **Open in new window**, or select **More options** in the upper-right corner of the editor and choose **Open in new window**.
- Tip: you can also right-click a link in the editor and select **Open in new window**.

**Move a file to a different window:**

- **File explorer:** drag the file to a tab group in the destination window.
- **Command palette:** select **Move current tab in new window**.
- **Tab:** drag the tab to a tab group in the destination window, or right-click it and select **Move to new window**.

## Views and editing modes

Obsidian lets you control how you read and edit notes written in Markdown using views and modes. Views toggle between reading and editing your notes. Modes control how Markdown appears while you're editing.

By default, Obsidian opens new tabs in editing mode. You can change this under **Settings -> Editor -> Default view for new tabs**.

**Reading view** shows your note without Markdown syntax, offering a clean, readable format for focused review. Switch to it with the view switcher in the upper-right corner of the editor, via the interactive status icon, or with `Ctrl+E` (`Cmd+E` on macOS), which toggles between Reading view and Editing view. To see the view switcher icon, enable **Settings -> Interface -> Show tab title bar**; if that is disabled, turn on **Settings -> Editor -> Show editing mode in status bar** to toggle views from the status bar.

To open a note in both Editing and Reading view at the same time, hold `Ctrl` (or `Cmd` on macOS) and click the view switcher.

**Editing view** lets you make changes to your note, and the editing mode defines how Markdown is displayed. You can choose one of two editing modes:

- **Live Preview** shows formatted text inline while hiding most Markdown syntax. When your cursor enters formatted content, the underlying syntax becomes visible for editing. By default, editing view is set to Live Preview.
- **Source mode** displays all Markdown syntax exactly as written. Use it if you prefer plain text or need precise formatting control. Change the default under **Settings -> Editor -> Default editing mode**.

To toggle quickly between Live Preview and Source mode, set a hotkey for the command **Toggle Live Preview/Source mode**. In many cases, Live Preview can eliminate the need to switch to Reading view.

## Workspaces: save and switch named layouts

Workspaces is a core plugin that lets you manage and switch between different application layouts depending on your task, for example journaling, reading, or writing. A workspace contains information about open files and tabs, and the width and visibility of each sidebar. If Workspaces is not yet enabled, turn it on under **Settings -> Core plugins**.

The save/load/delete flow runs through the command palette:

```text
Ctrl+P (Cmd+P on macOS) -> Manage workspace layouts -> Enter
Save:   type a name, then select Save
Load:   select the workspace you want to load
Delete: next to the workspace, select Delete layout
```

To update an existing workspace, save the workspace with the same name as the workspace you want to update.

## Common failure modes and practical fixes

These are practical conventions from everyday use, not documented rules:

- A sidebar tab you closed refuses to come back: re-open it by enabling its plugin, running its command from the command palette, or dragging the note into the sidebar again.
- A pinned pane keeps showing an old note: that is the documented behavior -- a pinned pane stays focused on the last selected note. Unpin it if you want it to follow your selection.
- Pop-outs vanish unexpectedly: closing the vault window closes all of its pop-out windows, so reopen them from the File explorer or the command palette.
- New tabs always open in editing mode and you want Reading view: change **Settings -> Editor -> Default view for new tabs**.

## Sources

- [Workspaces](https://raw.githubusercontent.com/obsidianmd/obsidian-help/master/en/Plugins/Workspaces.md) (accessed 2026-12-17)
- [Tabs](https://raw.githubusercontent.com/obsidianmd/obsidian-help/master/en/User%20interface/Tabs.md) (accessed 2026-12-17)
- [Pop-out windows](https://raw.githubusercontent.com/obsidianmd/obsidian-help/master/en/User%20interface/Pop-out%20windows.md) (accessed 2026-12-17)
- [Sidebar](https://raw.githubusercontent.com/obsidianmd/obsidian-help/master/en/User%20interface/Sidebar.md) (accessed 2026-12-17)
- [Workspace](https://raw.githubusercontent.com/obsidianmd/obsidian-help/master/en/User%20interface/Workspace.md) (accessed 2026-12-17)
- [Views and editing mode](https://raw.githubusercontent.com/obsidianmd/obsidian-help/master/en/Editing%20and%20formatting/Views%20and%20editing%20mode.md) (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
