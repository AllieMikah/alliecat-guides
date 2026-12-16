---
title: "Obsidian Vault Template Kit for Students: Folder Structure, YAML Properties & Daily Note Templates"
date: "2026-12-16"
lane: "11"
slug: "obsidian-student-vault-template"
author: "AllieCat Productions"
description: "Copy-paste Obsidian vault kit for students: a folder tree, YAML properties, and Templates plus Daily notes setup with ready-made note templates."
tags: ["obsidian", "students", "templates", "study-notes", "daily-notes"]
draft: false
categories: ["Digital Templates"]
review_passes: 3
---

# Obsidian Vault Template Kit for Students: Folder Structure, YAML Properties & Daily Note Templates

Students running a notes vault usually hit the same three walls: everything lands in one messy pile, lecture notes look different every week, and review material is impossible to find. Obsidian solves all three with core plugins only -- Properties, Templates, Daily notes, Internal links, Tags, and Callouts. No community plugins required. This guide gives you a copy-paste folder tree, four ready-to-paste templates, and the settings that make them work, all sourced from the official Obsidian Help docs (access date 2026-12-16).

## Quick Copy-Paste Summary / Deliverable

What you get in this kit:

1. A folder structure for a student vault (copy-paste tree below).
2. Four note templates: a **Course Hub** per course, a **Lecture Note** with YAML properties, an **Exam Review Note** with callouts, and a **Daily Note** wired to the Daily notes plugin.
3. The exact core-plugin settings that connect them (Templates folder, Daily notes folder + template).

Everything below uses generic course codes (`BIO-101`, `HIST-201`) so you can paste it as-is and rename later.

## Exact Configuration / Step-by-Step Walkthrough

### 1. The folder tree (practical vault convention, not an Obsidian built-in requirement)

Obsidian does not ship with a fixed folder layout -- you create whatever folders you want. This tree is a practical convention that keeps courses, daily notes, and templates separated. It is not an Obsidian built-in requirement; nothing breaks if you rename or reorganize it.

```text
Vault/
├── 00-Inbox/
├── 01-Courses/
│   ├── BIO-101/
│   │   ├── BIO-101 Course Hub.md
│   │   ├── Lectures/
│   │   └── Exams/
│   └── HIST-201/
│       ├── HIST-201 Course Hub.md
│       ├── Lectures/
│       └── Exams/
├── 02-Daily/
├── 03-Templates/
│   ├── Course Hub.md
│   ├── Lecture Note.md
│   ├── Exam Review Note.md
│   └── Daily template.md
└── 99-Attachments/
```

### 2. Enable the core plugins

Settings → **Core plugins**: make sure **Templates** and **Daily notes** are enabled. Properties, Internal links, Tags, and Callouts are built into the editor itself.

### 3. Point Templates at your template folder

Per the official Templates docs: Settings → **Core plugins → Templates → Template folder location** → enter `03-Templates`.

Template variables get replaced when you insert a template:

| Variable | Description |
|-------------|-------------------------------------------------|
| `{{title}}` | Title of the active note. |
| `{{date}}`  | Today's date. Default format: `YYYY-MM-DD`. |
| `{{time}}`  | Current time. Default format: `HH:mm`. |

Both `{{date}}` and `{{time}}` accept a Moment.js format string with a colon, e.g. `{{date:YYYY-MM-DD}}`. You can also set plugin-wide defaults under Settings → Core plugins → Templates → Date format / Time format.

Insert a template with the command **Templates: Insert template** (command palette), and bind a hotkey to it if you insert templates constantly. Content lands at your cursor position.

### 4. Point Daily notes at a folder and a template

Per the official Daily notes docs:

- By default, a daily note is a new empty note named after today's date in `YYYY-MM-DD` format. Open it with **Open today's daily note** (command palette or hotkey).
- Set **New file location** under the plugin options so daily notes land in `02-Daily` instead of the vault root.
- You can auto-organize into subfolders with the **Date format** setting -- e.g. `YYYY/MMMM/YYYY-MMM-DD` creates notes like `2023/January/2023-Jan-01`.
- Set **Template file location** to `03-Templates/Daily template.md` so every new daily note starts from your template.

Bonus from the docs: when a note contains a date property (like `2023-01-01`), Obsidian turns it into a clickable link to that day's daily note in Live Preview.

### 5. Template 1 -- Course Hub (paste into `03-Templates/Course Hub.md`)

One hub note per course. Create `BIO-101 Course Hub.md` inside the course folder and insert this template once:

```markdown
---
course: 
term: 
tags:
  - course
---

# {{title}}

## Syllabus & Key Dates
- 

## Lectures
- [[]]

## Exams
- [[]]

## Resources
- 
```

Fill `course` and `term` as plain text values, e.g. `course: BIO-101` and `term: Fall`, then link every lecture and exam note from the hub with wikilinks: `[[BIO-101 Lecture 03]]`. Internal links auto-update when you rename a file (unless you disable it under Settings → Files and links → Automatically update internal links).

### 6. Template 2 -- Lecture Note with YAML properties (paste into `03-Templates/Lecture Note.md`)

This one mirrors the study-note example from the official Templates docs. Every lecture gets the same skeleton, so review is uniform:

```markdown
---
topic: 
date: "{{date}}"
course: 
tags:
  - lecture
---

# {{title}}

## Key Concepts

## Important Details

## Examples

## Questions
- 

## Summary

## Related Topics
- [[]]
```

Why YAML properties matter: properties are structured data stored in the note's front matter. Obsidian provides three default properties -- `tags`, `aliases`, and `cssclasses` -- and supports property types **Text**, **List**, **Number**, **Checkbox**, **Date**, and **Date & time**. You can add a property with the **Add file property** command, the `Cmd/Ctrl+;` hotkey, or by typing `---` at the very beginning of a file. The `date` property is what makes the daily-note date-linking work, and `tags` feeds the Tags view and `tag:` searches.

Tip from the docs: edit templates in **Source mode** (or set Settings → Editor → Properties in document to **Source**), because the Properties in document panel can overwrite unquoted template variables in Live Preview.

### 7. Template 3 -- Exam Review Note with callouts (paste into `03-Templates/Exam Review Note.md`)

Callouts are blockquotes with a type identifier: `> [!info]` and friends. Add `+` or `-` right after the type to make them foldable (plus expands by default, minus collapses). Custom titles go after the identifier; an omitted body gives a title-only callout.

```markdown
---
course: 
exam_date: 
tags:
  - exam
---

# {{title}}

> [!todo] Exam checklist
> - [ ] Read every lecture note once
> - [ ] Redo past problems without looking
> - [ ] Quiz myself with the questions below

## Weak Areas
- [[]]

> [!question]- Self-test: what must I memorize?
> Write answers from memory, then check them against the lecture notes.

> [!tip] The night before
> Skim the summaries below, not the whole vault.

## Exam Notes
- 
```

Documented callout types (aliases in backticks): `note`, `abstract` (`summary`, `tldr`), `info`, `todo`, `tip` (`hint`, `important`), `success` (`check`, `done`), `question` (`help`, `faq`), `warning` (`caution`, `attention`), `failure` (`fail`, `missing`), `danger` (`error`), `bug`, `example`, `quote` (`cite`). Type identifiers are case-insensitive, and any unsupported type falls back to the plain `note` style.

### 8. Template 4 -- Daily Note (paste into `03-Templates/Daily template.md`)

This is the template the Daily notes plugin inserts into every new daily note (see section 4 above). It uses only core syntax: the `{{date}}` and `{{title}}` variables from the Templates plugin, plus a `date` property and a `tags` list.

```markdown
---
date: "{{date}}"
tags: [daily]
---

# {{title}}

## Today's Focus
- 

## Lecture Links
- [[]]

## Quick Notes
- 
```

The `date` property is what makes the daily-note date-linking work (see the bonus in section 4). Keep the file named exactly `Daily template.md` inside `03-Templates/` so the Daily notes plugin setting matches.

### 9. Tags that actually organize

Tags are keywords for finding notes. Two documented ways to add them:

- Inline: type `#meeting` anywhere in a note.
- Front matter: list them under the `tags` property:

```yaml
---
tags:
  - recipe
  - cooking
---
```

Nested tags use forward slashes (`#inbox/to-read`). A `tag:` search matches the parent and all nested tags (e.g. `tag:inbox` matches `#inbox/to-read`), and the Tags view groups nested tags under their parent. Tags are case-insensitive (`#tag` equals `#TAG`), can contain letters, numbers, underscores, hyphens, slashes, and common Unicode, must contain at least one non-numerical character, and cannot contain spaces -- use `camelCase`, `snake_case`, or `kebab-case` for multi-word tags.

### 10. Sources (official Obsidian Help docs & source repository, accessed 2026-12-16)

- Official Obsidian Help source repository (`obsidianmd/obsidian-help`, `en/` markdown sources): https://github.com/obsidianmd/obsidian-help/tree/master/en
- Properties: https://help.obsidian.md/Properties
- Templates: https://help.obsidian.md/Plugins/Templates
- Daily notes: https://help.obsidian.md/Plugins/Daily+notes
- Internal links: https://help.obsidian.md/Linking+notes+and+files/Internal+links
- Tags: https://help.obsidian.md/Editing+and+formatting/Tags
- Callouts: https://help.obsidian.md/Editing+and+formatting/Callouts

## Common Failure Modes & Practical Fixes

| Failure mode | Practical fix | Source |
|---|---|---|
| `{{date}}` stays literal after inserting a template | The template was pasted manually instead of inserted: run **Templates: Insert template** (command palette), or let **Daily notes** auto-apply your configured **Template file location** when creating a new daily note so variables are substituted | Official Daily notes & Templates docs + This guide |
| Live Preview's Properties panel strips or overwrites unquoted `{{date}}` while you edit the template file itself | Edit templates in Source mode, or set Settings → Editor → Properties in document to Source | This guide |
| No property rows appear in a note | Type `---` at the very beginning of the file, or run Add file property | This guide |
| Daily notes land in the vault root | Set New file location under Settings → Daily notes plugin options | This guide |
| New daily notes start empty every time | Point Template file location at a template note | This guide |
| Nested tags don't group under the parent | Search with `tag:parent` -- it matches nested tags; Tags view groups them automatically | This guide |
| A callout renders as the plain note style | The type identifier is unsupported or misspelled; unsupported types fall back to `note`. Identifiers are case-insensitive | This guide |
| Renaming a note broke existing links | Enable Settings → Files and links → Automatically update internal links | This guide |
| Link display text looks wrong | Use the wikilink form `[[Note|Custom name]]` (also works with headings: `[[Note#Details|Section name]]`) | This guide |

*Published by AllieCat Productions (online digital publishing & tools).*
