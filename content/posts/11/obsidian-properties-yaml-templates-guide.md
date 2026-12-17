---
title: "Obsidian Properties (YAML Frontmatter) & Templates Guide: Exact Property Types, Default Keys & Reusable Note Kits"
date: "2026-12-16"
lane: "11"
slug: "obsidian-properties-yaml-templates-guide"
author: "AllieCat Productions"
description: "Obsidian Properties guide: the exact documented property types, default keys, Templates placeholders, and three copy-paste YAML note templates."
tags: ["obsidian", "yaml", "frontmatter", "templates", "properties"]
draft: false
categories: ["Digital Templates"]
review_passes: 3
---

# Obsidian Properties (YAML Frontmatter) & Templates Guide: Exact Property Types, Default Keys & Reusable Note Kits

Properties are how Obsidian stores structured data in the YAML block at the top of a note. This guide uses the official Obsidian Help docs only, accessed 2026-12-16 via live HTTP 200 checks (raw files pinned to commit `50c20c5bae8441eb229711dd85c52f9c15f4e4b1`):

- Properties: `https://raw.githubusercontent.com/obsidianmd/obsidian-help/50c20c5bae8441eb229711dd85c52f9c15f4e4b1/en/Editing%20and%20formatting/Properties.md` (equivalent: `https://obsidian.md/help/Editing+and+formatting/Properties`)
- Templates: `https://raw.githubusercontent.com/obsidianmd/obsidian-help/50c20c5bae8441eb229711dd85c52f9c15f4e4b1/en/Plugins/Templates.md` (equivalent: `https://obsidian.md/help/Plugins/Templates`)
- Daily notes: `https://raw.githubusercontent.com/obsidianmd/obsidian-help/50c20c5bae8441eb229711dd85c52f9c15f4e4b1/en/Plugins/Daily%20notes.md` (equivalent: `https://obsidian.md/help/Plugins/Daily+notes`)

## Quick Copy-Paste Summary / Deliverable

Three copy-paste starter templates. Each is strictly valid YAML using the documented property types.

### 1. Project Note (`project-alpha.md`)

```yaml
---
title: Project Alpha
status: active
priority: 1
tags:
  - project
  - active
created: 2026-12-16
due: 2026-12-31
done: false
---
```

`status` and `title` are Text properties, `priority` is Number, `tags` is the reserved Tags type (stored as a YAML list), `created`/`due` are Date (`YYYY-MM-DD`), `done` is Checkbox (`true`/`false`). Swap the literal dates for `{{date}}` if you insert the template through the Templates plugin.

Template-file caveat: before insert, an unquoted `{{date}}` will not parse as a Date in raw YAML -- bare `date: {{date}}` is syntactically valid YAML that parses as a nested map (wrong type), and `date: {{date:YYYY-MM-DD}}` fails to parse outright on the colon -- until the Templates plugin substitutes a real date on insert (expected Obsidian template behavior; the docs' own example quotes it as `date: "{{date}}"`).

### 2. Meeting Note (`meeting-notes.md`)

```yaml
---
meeting-type: standup
attendees:
  - Alex
  - Sam
start: 2026-12-16T09:30:00
action-items-open: false
tags:
  - meeting
---
```

`meeting-type` is Text, `attendees` is List, `start` is Date & time (stored as `YYYY-MM-DDTHH:mm:ss`), `action-items-open` is Checkbox.

### 3. Reading / Source Note

```yaml
---
source-type: article
title: How Boolean Solvers Work
author: Jane Doe
rating: 4
finished: true
read-on: 2026-12-16
tags:
  - reading
---
```

`source-type`, `title`, `author` are Text, `rating` is Number, `finished` is Checkbox, `read-on` is Date. Internal links in Text or List properties must be quoted: `link: "[[Episode IV]]"`.

## Property Types & Default Keys Reference

Properties are stored in YAML at the top of the file, separated by `colon + space`. Each name must be unique within a note -- you cannot have two `tags` properties. Once a type is assigned to a property name, every property with that name across the vault uses the same type.

| Property type | Stored as | Documented example |
| --- | --- | --- |
| Text | single line of text; Markdown not rendered | `title: A New Hope` |
| List | multiple values, each on its own `- ` line | `- Harrison Ford` |
| Number | numbers | `rating: 4` |
| Checkbox | `true` or `false`; displays as a checkbox in Live Preview | `favorite: true` |
| Date | `YYYY-MM-DD` | `date: 2020-08-21` |
| Date & time | `YYYY-MM-DDTHH:mm:ss` | `time: 2020-08-21T10:30:00` |
| Tags | tag values in a property; the docs' seventh type, used exclusively by the `tags` property and not assignable to other properties | `tags:` then `- project` |

The Date picker follows your operating system's regional format.

Default properties Obsidian recognizes automatically (all stored as List-shaped YAML):

| Property | Type | Purpose |
| --- | --- | --- |
| `tags` | List | standard tags |
| `aliases` | List | alternative names for the note |
| `cssclasses` | List | style individual notes via CSS snippets |

The docs carry one visible tension here, stated once: the Default properties table above lists `tags` as a List-shaped key (each tag on its own `- ` line, like `- project`), while the Property types table defines Tags as a special seventh type used exclusively by the `tags` property and not assignable to any other property. Both describe the same property from two angles: List is how `tags` is stored in YAML, Tags is the reserved type Obsidian gives it -- no eighth type, no behavioral conflict.

Obsidian Publish adds `publish`, `permalink`, `description`, `image`, and `cover` as default properties.

## Core Templates Placeholders

The core Templates plugin substitutes these variables (default formats shown; both accept a Moment.js format string after a colon, e.g. `{{date:YYYY-MM-DD}}`):

| Placeholder | Meaning | Default format |
| --- | --- | --- |
| `{{title}}` | title of the active note | -- |
| `{{date}}` | today's date | `YYYY-MM-DD` |
| `{{time}}` | current time | `HH:mm` |

Templates can carry properties: inserting a template adds all of the template's properties to the note and merges any properties the note already has. The Daily notes plugin also supports `{{date}}` and `{{time}}`, which is why a daily-note template can carry a `date` property out of the box.

## Common Failure Modes & Practical Fixes

| Failure mode | Practical fix | Source |
| --- | --- | --- |
| `[[Internal link]]` breaks YAML parsing in a property | wrap the link in double quotes: `link: "[[Episode IV]]"` | This guide (Properties doc) |
| Two properties with the same name in one note | rename one; each name must be unique within a note | This guide (Properties doc) |
| Checkbox property shows as text, not a checkbox | use exactly `true` or `false`, not `yes`/`no`/`1`/`0` | This guide (Properties doc) |
| Date property not recognized by date tooling | write it as `YYYY-MM-DD`; the picker follows OS regional format | This guide (Properties doc) |
| Properties do not appear when a template is inserted | insert through the Templates plugin (or Daily notes); template properties are merged into the note on insert | This guide (Templates doc) |
| Properties hidden at the top of the note | Settings -> Editor -> Properties in document: set Visible (default), Hidden, or Source | This guide (Properties doc) |
| Placeholders print literally instead of a date/time | use `{{date}}` / `{{time}}` exactly; optional format string goes after a colon, e.g. `{{date:YYYY-MM-DD}}` | This guide (Templates doc) |

## Practical Vault Conventions

These are practical vault conventions, not Obsidian requirements: one `tags` list per note, a `status` property for workflow state, and Date properties (`created`, `due`) so search can sort by them. Property search syntax works alongside normal search terms, and the Properties view core plugin manages types across the vault.

*Published by AllieCat Productions (online digital publishing & tools).*
