---
title: "Obsidian Core Plugins Workflow: Note Composer, Unique Note Creator, File Recovery & Slides"
date: "2026-12-18"
lane: "11"
slug: "obsidian-note-composer-unique-note-creator-file-recovery-core-plugins-guide"
author: "AllieCat Productions"
description: "Obsidian core plugins up close: Note composer merge keys, Unique note timestamp naming, File recovery snapshot retention, and Slides separators."
tags: ["obsidian", "note-composer", "unique-note-creator", "file-recovery", "slides", "zettelkasten"]
draft: false
categories: ["Digital Templates"]
review_passes: 3
---

# Obsidian Core Plugins Workflow: Note Composer, Unique Note Creator, File Recovery & Slides

Four built-in Obsidian core plugins cover the quiet half of note work:
composing and restructuring notes, creating timestamped Zettelkasten notes,
recovering from accidental losses, and turning a Markdown file into a
presentation. Everything below is quoted from the official Obsidian help
documentation (master branch, accessed 2026-12-18), so the defaults, keys,
and limits are the documented ones -- your vault settings may differ, the
documented behavior does not.

## Quick Copy-Paste Summary

Note composer merge and extract keys (documented for both operations):

```text
Enter        -> add at the END of the destination note
Shift+Enter  -> add at the START of the destination note
Ctrl+Enter   -> create a NEW note with the content (Cmd+Enter on macOS)
```

Unique note creator naming example, straight from the docs: a note created
at 09:45 on Jan 1st, 2024 gets the name `202401010945`. If a note with the
same name exists, the new note uses the next available timestamp.

Note composer template variables:

| Variable          | Description |
|-------------------|-------------|
| `{{content}}`     | The content to merge, or the extracted text selection. If you don't include this variable, Note composer adds the content at the bottom of the template. |
| `{{fromTitle}}`   | Name of the source note. |
| `{{newTitle}}`    | Name of the destination note. For example, to add the file name as a heading at the top of the file. |
| `{{date:FORMAT}}` | Creation date of the new note. For example, `{{date:YYYY-MM-DD}}`. |

Slides separator: any valid Markdown file becomes a presentation when you
put `---` at the start of a line surrounded by newlines.

## Step-by-Step Walkthrough

### 1. Note composer: merge notes and extract selections

Note composer is a core plugin that lets you merge two notes or extract
part of a note into a new note.

**Merging.** Merging notes adds a note to another and removes the first
one. Note composer updates all links to reference the merged note. When you
select the note to merge into: `Enter` adds the source note at the end of
the destination note, `Shift+Enter` adds it at the start, and `Ctrl+Enter`
(or `Cmd+Enter` on macOS) creates a new note with the content of the source
note.

From the File explorer: right-click the note you want to merge, click
**Merge entire file with...**, select the note you want to merge into, and
click **Merge** to confirm. From the Command palette: select **Note composer:
Merge current file with another file...**, choose the destination note, and
click **Merge**.

Practical convention: pick your merge workflow -- right-click in the File
explorer for point-and-shoot merges, or the Command palette for keyboard-first
ones -- and both routes land on the same three merge keys.

> Tip from the docs: by default, Note composer asks you to confirm when
> merging notes. If you disable the confirmation, and you merge a note by
> mistake, you can still recover it with the File recovery plugin.

**Extracting.** The same three keys apply to the selected text: `Enter` adds
the selected text at the end of the destination note, `Shift+Enter` at the
start, `Ctrl+Enter`/`Cmd+Enter` creates a new note with the selected text. In
the Editing view, select the text, right-click it, and click **Extract
current selection...**, then select the note to extract into -- or use the
Command palette command **Note composer: Extract current selection...**.

> Tip from the docs: by default, Note composer replaces the extracted text
> with a link to the destination note. Under settings, you can also change
> to instead embed the destination note, or to leave nothing behind.

**Template file.** By configuring a template, you can customize the content
before you add it to the new note. To use a template, enter a **Template
file location** in the plugin settings. The template can contain the four
variables in the table above (`{{content}}`, `{{fromTitle}}`,
`{{newTitle}}`, `{{date:FORMAT}}`).

### 2. Unique note creator: time-based Zettelkasten names

Unique note creator is a core plugin that lets you create notes with
time-based names, also known as Zettelkasten notes. The documented example:
creating a new note at 09:45 on Jan 1st, 2024 produces a note named
`202401010945`; if a note with the same name exists, the new note uses the
next available timestamp.

To create one: press `Ctrl+P` (or `Cmd+P` on macOS) to open the Command
palette, search for the **Create new unique note** command, and press `Enter`
with the command selected.

To use another file as a template (by default, new unique notes are empty):
open **Settings**, click **Core plugins -> Unique note creator** in the
sidebar, and in **Template file location**, enter the file you want to use
as template. The docs point to the Templates plugin for how to write
templates.

Scope note: this page carries the timestamp naming example and the template
file location setting; it does not carry a separate folder setting line, so
the section above scopes to exactly what upstream documents.

### 3. File recovery: snapshots, retention, and limits

File recovery protects your work from accidental deletions, file corruption,
or unwanted changes by automatically saving complete snapshots of your notes
at regular intervals. It is not a complete backup solution, and the docs
recommend also backing up your Obsidian files separately.

**Defaults.** By default, snapshots are saved a minimum of 5 minutes from
each other, and kept for 7 days. Both intervals are configurable under
**Settings -> Core plugins -> File recovery**. Snapshots capture the full
content of your files, not just changes, allowing you to restore any
previous version.

**Where snapshots live.** Snapshots are kept in the Global settings, outside
of the vault, to account for vault-related data loss. They are stored with
the absolute path to the note -- if you've moved your vault recently, you may
need to move it back to the location where it was when the snapshot was
taken.

**Device-specific.** If you are using Obsidian Sync or other syncing
services, File recovery snapshots will not sync between devices. Snapshots
are device-specific and remain local to each device.

**Recover a snapshot.** Open **Settings**, select **File recovery** under
**Core plugins**, and under **Snapshots**, select **View**. Type the file
name to get a suggestion list, select the file and press Enter to see the
available snapshots, then select the snapshot you want. Use **Copy** to copy
and paste into a new note, or **Restore** to restore the file completely.
Toggling **Show changes** displays what content was added, removed, or
modified between snapshot versions.

**Clear snapshot history.** Under **Clear history**, select **Clear** and
confirm. Warning straight from the docs: clearing the snapshot history
irreversibly deletes all snapshots in your vault.

**Storage and performance.** File recovery snapshots typically use minimal
disk space, as they only store changed files. In vaults with many large
files or frequent edits, snapshots can accumulate over time -- monitor your
storage usage and adjust the retention period if needed.

**Limitations (documented).** Apple Lockdown mode: the feature is
unavailable on Apple devices with Lockdown mode enabled unless Obsidian is
exempted. File types: only `.md` and `.canvas` files can be restored. Vault
location: if you move your vault to a different location without using the
vault switcher, existing snapshots may not be accessible.

### 4. Slides: presentations from any Markdown note

Slides is a core plugin that lets you create presentations from your notes.
To start one, right-click the tab of a note and click **Start presentation**,
or press `Ctrl+P` (or `Cmd+P` on macOS), search for **Start presentation**,
and press `Enter` to start using the active note.

Navigation: click the left and right arrows in the bottom-right corner, or
press the left and right arrow keys; Spacebar also advances to the next
slide. Press `Escape` or click the cross in the upper-right corner to stop.

You can use any valid Markdown file as a presentation. To separate slides,
enter `---` at the start of a line surrounded by newlines:

```md
# Presentations using Slides

A demo on how to build presentations using Slides.

---

## Formatting

You can use regular Markdown formatting, like *emphasised* and **bold** text.

---

## Slides

Use `---` to separate slides.
```

## Common Failure Modes & Practical Fixes

| Failure | Fix straight from the docs |
|---------|---------------------------|
| Merged a note by mistake with confirmation disabled | Recover it with the File recovery plugin (documented tip) |
| Unique note name collision | The new note automatically uses the next available timestamp |
| Snapshots gone after moving the vault | Move the vault back to the location it was at snapshot time; snapshots are stored with the absolute path |
| Snapshots missing on another device | Snapshots are device-specific and do not sync between devices |
| A file type cannot be restored | Only `.md` and `.canvas` files can be restored |
| File recovery unavailable on an Apple device | Lockdown mode blocks it unless Obsidian is exempted |

## Sources

- Note composer -- canonical page: [help.obsidian.md/plugins/note-composer](https://help.obsidian.md/plugins/note-composer); raw Markdown: [obsidian-help/plugins/note composer](https://raw.githubusercontent.com/obsidianmd/obsidian-help/master/en/Plugins/Note%20composer.md) (accessed 2026-12-18)
- Unique note creator -- canonical page: [help.obsidian.md/plugins/unique-note](https://help.obsidian.md/plugins/unique-note); raw Markdown: [obsidian-help/plugins/unique note creator](https://raw.githubusercontent.com/obsidianmd/obsidian-help/master/en/Plugins/Unique%20note%20creator.md) (accessed 2026-12-18)
- File recovery -- canonical page: [help.obsidian.md/plugins/file-recovery](https://help.obsidian.md/plugins/file-recovery); raw Markdown: [obsidian-help/plugins/file recovery](https://raw.githubusercontent.com/obsidianmd/obsidian-help/master/en/Plugins/File%20recovery.md) (accessed 2026-12-18)
- Slides -- canonical page: [help.obsidian.md/plugins/slides](https://help.obsidian.md/plugins/slides); raw Markdown: [obsidian-help/plugins/slides](https://raw.githubusercontent.com/obsidianmd/obsidian-help/master/en/Plugins/Slides.md) (accessed 2026-12-18)

*Published by AllieCat Productions (online digital publishing & tools).*
