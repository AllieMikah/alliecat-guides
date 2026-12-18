---
title: "Obsidian Backlinks, Outgoing Links, Tags & Outline: A Vault Discovery Guide"
date: "2026-12-17"
lane: "11"
slug: "obsidian-backlinks-outgoing-links-tags-outline-vault-discovery-guide"
author: "AllieCat Productions"
description: "Discover hidden links in your Obsidian vault with Backlinks, Outgoing Links, tags, and Outline, plus checklists, syntax tables, and common fixes."
tags: ["obsidian-vault", "backlinks-plugin", "outgoing-links", "tag-hygiene", "vault-discovery", "outline-plugin"]
draft: false
categories: ["Digital Templates"]
review_passes: 3
---

# Obsidian Backlinks, Outgoing Links, Tags & Outline: A Vault Discovery Guide

Obsidian ships four core discovery tools that quietly do most of the navigation work for you: Backlinks shows what points at the note you are writing, Outgoing links shows what the active note points at, tags give you keyword retrieval, and Outline turns the heading structure of a note into a clickable map. This guide covers exactly what the official Obsidian Help documentation documents for each of them, with copy-paste checklists, syntax tables, and the failure modes that trip people up most.

## Quick Copy-Paste Summary

- Backlinks: two collapsible sections, Linked mentions and Unlinked mentions, with four display options.
- Outgoing links: Links and Unlinked mentions for the active note, plus one-click linking from an unlinked mention.
- Tags: inline `#tag` or the YAML `tags` property, nested with `/`, case-insensitive, no blank spaces.
- Outline: a heading list for the active note; click a heading to jump, drag to rearrange.
- Weekly hygiene: review Unlinked mentions in both panels, then run the tag checks below.

## Step-by-Step Walkthrough

### Step 1: Open the Backlinks panel

The Backlinks plugin is documented as: "With the Backlinks plugin, you can see all the backlinks for the active note." A backlink is defined as: "A backlink for a note is a link from another note to that note."

To view it: "To view the backlinks for the active note, click the Backlinks tab in the right sidebar." If the tab is hidden, the documentation says: "If you can't see the Backlinks tab, you can make it visible by opening the Command palette and running the Backlinks: Show backlinks command."

### Step 2: Understand the two sections

> There are two collapsible sections: **Linked mentions** and **Unlinked mentions**.
>
> **Linked mentions** are backlinks to the notes that contain an internal link to the active note.
>
> **Unlinked mentions** are backlinks to any unlinked occurrence of the name of the active note.

One caveat from the docs: "Files matching your Excluded files patterns will not appear in Unlinked mentions."

### Step 3: Use the four display options

The Backlinks panel "provides the following options":

- **Collapse results** - "toggles whether to expand each note to display the mentions in it."
- **Show more context** - "toggles whether to truncate or display the full paragraph that contains the mention."
- **Change sort order** - "determines how to sort the mentions."
- **Show search filter** - "toggles a text field that lets you filter the mentions."

### Step 4: Move backlinks into the document (optional)

> To show backlinks in a note:
>
> 1. Open the Command palette.
> 2. Select Backlinks: Toggle backlinks in document.
>
> Or, enable **Backlink in document** under the Backlinks plugin options to automatically toggle backlinks when you open a new note.

You can also pin backlinks for a specific note regardless of which note is active: open the Command palette and select "Backlinks: Open backlinks for the current note". "A separate tab opens next to your active note. The tab shows a link icon to let you know it's linked to a note."

### Step 5: Review the Outgoing links panel

> Outgoing links is a core plugin that shows links from the active note at a glance, as well as potential links to be made. It's similar to the Backlinks plugin, which instead shows you incoming links to the active note.

The Outgoing links tab is in the right sidebar and contains two sections:

> **Links** lists all links in the active note. Click a link to open the linked note.
>
> **Unlinked mentions** lists any text in the active note that matches the name or alias of another note in your vault. Unlinked mentions helps you discover links you aren't aware of yet.

To act on an unlinked mention: "To create a link from an unlinked mention, click the button with the note's name." If several notes share a name: "Unlinked mentions can refer to different notes with the same name. To show the full path of the note, hover over the button with the note's name."

One documented edge case: "While you can create a link from an unlinked mention inside a code block, due to the nature of code blocks, links don't show up under the Links section."

### Step 6: Add tags inline or in YAML

> To create a tag, enter a hash symbol (`#`) in the editor, followed by a keyword. For example, `#meeting`.

> You can also add tags using the `tags` property. Tags in YAML should always be formatted as a list:

```yaml
---
tags:
  - recipe
  - cooking
---
```

### Step 7: Use nested tags

> Nested tags define tag hierarchies that make it easier to find and filter related tags.
>
> Create nested tags by using forward slashes (`/`) in the tag name, for example `#inbox/to-read` and `#inbox/processing`.

Nested tags behave consistently across the vault:

- In Search, `tag:inbox` will match `#inbox` as well as all nested tags such as `#inbox/to-read`.
- In the Tags view, nested tags are shown as belonging to their parent tag.
- In Bases, nested tags are recognized by the `hasTag` function, so `file.hasTag("a")` will match both `#a` and `#a/b`.

### Step 8: Use the Outline plugin

> Outline is a core plugin that lists the headings in the active note.
>
> To navigate to that section in the note, click on the heading in the outline.
>
> To rearrange sections in the note, click and drag the heading within the outline.

## Quick Copy-Paste Weekly Vault-Linking & Tag Hygiene Checklist

```text
Weekly Vault-Linking & Tag Hygiene Checklist
[ ] Open Backlinks for your most-active notes and read the Unlinked mentions section
[ ] Scan the Outgoing links tab for links you were not aware of yet
[ ] Click the note-name button to link unlinked mentions that deserve a real link
[ ] Hover duplicate-name buttons to confirm the full note path before linking
[ ] Convert loose tags into nested form, for example #project/status
[ ] Check that every tag contains at least one non-numerical character
[ ] Confirm no tag contains blank spaces; use camelCase or snake_case instead
[ ] Run tag searches (for example tag:#meeting) to confirm tags return what you expect
[ ] Collapse Backlinks results after a review to keep the sidebar readable
```

## Core Discovery Tools Reference Table

| Tool | Where it lives | What it does |
| --- | --- | --- |
| Backlinks panel | Backlinks tab in the right sidebar | Shows Linked mentions and Unlinked mentions for the active note |
| Backlinks in document | Command palette: Backlinks: Toggle backlinks in document | Shows backlinks at the bottom of the note instead of a separate tab |
| Linked backlinks tab | Command palette: Backlinks: Open backlinks for the current note | Shows backlinks for a specific note regardless of whether it is active |
| Backlinks options | Inside the Backlinks panel | Collapse results, Show more context, Change sort order, Show search filter |
| Outgoing links panel | Outgoing links tab in the right sidebar | Lists Links and Unlinked mentions for the active note |
| Unlinked mention button | Next to each unlinked mention | Click it to create a link; hover to see the full note path when names collide |
| Outline plugin | Outline in the sidebar | Lists the headings in the active note; click to navigate, drag to rearrange |

## Tag-Syntax Reference Table

| Syntax | Example | Notes |
| --- | --- | --- |
| Inline tag | #meeting | Enter a hash symbol in the editor, followed by a keyword |
| YAML tags property | tags list in frontmatter | Tags in YAML should always be formatted as a list |
| Nested tag | #inbox/to-read | Forward slashes create tag hierarchies |
| Tag search | tag:#meeting | The tag search operator; tag:inbox also matches nested tags |
| Allowed characters | letters, numbers, underscore, hyphen, forward slash | Plus commonly accepted Unicode characters, including emojis and other symbols |
| Numerical rule | #y1984 is valid, #1984 is not | Tags must contain at least one non-numerical character |
| Case-insensitivity | #tag and #TAG are identical | Tags display with the casing they were first created with in the Tags view |
| Multi-word tags | #camelCase, #PascalCase, #snake_case, #kebab-case | Tags can't contain blank spaces |

## Common Failure Modes Table

| Failure mode | Cause | Fix |
| --- | --- | --- |
| #1984 is not recognized as a tag | Tags must contain at least one non-numerical character | Rename it, for example #y1984 or #book1984 |
| A tag breaks at a space | Tags can't contain blank spaces | Use #camelCase, #snake_case, or #kebab-case |
| A connection is missed | Unlinked mentions appear in both the Backlinks and Outgoing links panels | Check both panels during the weekly hygiene pass |
| YAML tags behave differently from inline tags | The tags property uses a YAML list format; inline tags use # in the editor | Use the YAML list format for frontmatter tags |
| Backlinks tab is missing | The tab can be hidden | Run Backlinks: Show backlinks from the Command palette |
| An expected file never shows in Unlinked mentions | Excluded files patterns hide matching files | Adjust the Excluded files setting |
| A link from a code block is missing under Links | Links created inside code blocks don't show up under the Links section | Documented caveat: while you can create a link from an unlinked mention inside a code block, due to the nature of code blocks, links don't show up under the Links section |
| Two notes share the same name | Unlinked mentions can refer to different notes with the same name | Hover over the note-name button to see the full path |

## Sources

1. [Backlinks - Obsidian Help](https://raw.githubusercontent.com/obsidianmd/obsidian-help/master/en/Plugins/Backlinks.md) - accessed 2026-12-17.
2. [Outgoing links - Obsidian Help](https://raw.githubusercontent.com/obsidianmd/obsidian-help/master/en/Plugins/Outgoing%20links.md) - accessed 2026-12-17.
3. [Tags - Obsidian Help](https://raw.githubusercontent.com/obsidianmd/obsidian-help/master/en/Editing%20and%20formatting/Tags.md) - accessed 2026-12-17.
4. [Outline - Obsidian Help](https://raw.githubusercontent.com/obsidianmd/obsidian-help/master/en/Plugins/Outline.md) - accessed 2026-12-17.

*Published by AllieCat Productions (online digital publishing & tools).*
