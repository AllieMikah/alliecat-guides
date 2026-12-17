---
title: "Obsidian Internal Links, Block Embeds & Callouts Cookbook: Exact Syntax for Clean Vaults"
date: "2026-12-17"
lane: "11"
slug: "obsidian-internal-links-embeds-callouts-markdown-guide"
author: "AllieCat Productions"
description: "Obsidian syntax cookbook: wikilinks with aliases, heading and block links, sized image embeds, and foldable callouts - documented rules and fixes."
tags: ["obsidian", "wikilinks", "embeds", "callouts", "markdown"]
draft: false
categories: ["Digital Templates"]
review_passes: 3
---

# Obsidian Internal Links, Block Embeds & Callouts Cookbook: Exact Syntax for Clean Vaults

Source note: everything in this guide comes from the official `obsidianmd/obsidian-help` repository, pinned to commit `50c20c5bae8441eb229711dd85c52f9c15f4e4b1` and accessed 2026-12-17: `Internal links.md`, `Embed files.md`, and `Callouts.md`. Quotes below are taken verbatim from those files.

## Quick Copy-Paste Summary / Deliverable

The whole syntax surface in one block. Copy any line straight into a note:

```md
[[Project Brief]]
[[Project Brief|the brief]]
[[Project Brief#Weekly plan]]
[[Weekly Review#^37066d]]
^my-id
[Project Brief](Project%20Brief.md)
[Project Brief](Projects/Project%20Brief.md)
![[Project Brief]]
![[Project Brief#Weekly plan]]
![[Weekly Review#^b15695]]
![[diagram.png]]
![[diagram.png|300]]
![[diagram.png|300x200]]
![[Document.pdf]]
![[Document.pdf#page=3]]
> [!note] Here's a callout title
> The body supports Markdown, wikilinks, and embeds.
> [!tip]- Collapsed by default
> [!question]+ Expanded by default
> [!note] Parent callout
> > [!todo] Nested child callout
```

### Syntax Reference Table

| Syntax | What it does | Documented in (obsidian-help) |
|---|---|---|
| `[[Note]]` | Link to a note | Internal links.md |
| `[[Note\|Alias]]` | Link with custom display text | Internal links.md |
| `[Note](Note.md)` | Markdown-style link; equivalent to a wikilink | Internal links.md |
| `[[#Heading]]` | Link to a heading in the same note | Internal links.md |
| `[[Note#Heading]]` | Link to a heading in another note | Internal links.md |
| `[[Note#^block-id]]` | Link to a specific block | Internal links.md |
| `^my-id` | Custom block identifier at end of a line | Internal links.md |
| `![[Note]]` | Embed a whole note | Embed files.md |
| `![[Note#^block-id]]` | Embed a single block | Embed files.md |
| `![[image.png]]` | Embed an image | Embed files.md |
| `![[image.png\|300]]` | Image at width 300, scaled proportionally | Embed files.md |
| `![[image.png\|300x200]]` | Image at width 300, height 200 | Embed files.md |
| `![[Document.pdf]]` | Embed a PDF | Embed files.md |
| `![[Document.pdf#page=3]]` | Embed a PDF opened at page 3 | Embed files.md |
| `> [!note]` | Callout with a type identifier | Callouts.md |
| `> [!tip]-` / `> [!question]+` | Foldable callout (collapsed / expanded) | Callouts.md |
| `> > [!todo]` | Nested callout | Callouts.md |

## Exact Configuration / Step-by-Step Walkthrough

### 1. Wikilinks and display aliases (Internal links.md)

The base link is `[[Project Brief]]`. To change how a link is displayed, the docs say: "Use a vertical bar (`|`) to change the display text." A real example from the file: `[[Settings#Files and links|Files and links]]`. The same file notes that if you regularly refer to a note by a shorter name, you can add that name as an alias instead of retyping the link.

Markdown links are first-class and equivalent. The docs show `[Three laws of motion](Three%20laws%20of%20motion.md)` and state "The examples above are equivalent" to the wikilink form. Paths work too: `[Three laws of motion](Projects/Three%20laws%20of%20motion.md)`. The docs add: "When using the Markdown format, make sure to URL encode the link destination. For example, blank spaces become `%20`." So for generic use: `[Project Brief](Project%20Brief.md)` or `[Project Brief](Projects/Project%20Brief.md)`.

### 2. Heading links (Internal links.md)

Within the same note: "type `[[#` to get a list of headings within the note to link to." The docs' example is `[[#Preview a linked file]]`; generically, `[[#Weekly plan]]`. Across notes: "Linking to a heading in another note" uses the note name plus the heading. The docs' example is `[[About Obsidian#Links are first-class citizens]]`; generically, `[[Project Brief#Weekly plan]]`.

### 3. Block links and custom block IDs (Internal links.md)

"A block is a unit of text in your note, such as a paragraph, block quote, or list item." To link to one: "You can link to a block by adding `#^` at the end of your link destination, followed by a unique block identifier. For example: `[[2023-01-01#^37066d]]`." The docs add that "when you type the caret (`^`), a list of suggestions will appear, allowing you to select the correct block."

To create your own identifier: "For *simple paragraphs*, place a blank space followed by a caret `^` and the block identifier at the end of the line." The docs' own examples place identifiers like `^b15695` at the end of a paragraph. So the pattern is: write your paragraph, add a space, then `^my-id`, and link to it later with `[[Project Brief#^my-id]]`.

### 4. Embeds (Embed files.md)

Embed a whole note with `![[Internal links]]` (docs example) - generically `![[Project Brief]]`. Embed a single block with `![[Internal links#^b15695]]` (docs example) - generically `![[Weekly Review#^b15695]]`.

Images: `![[Engelbart.jpg]]` is the docs example; generically `![[diagram.png]]`. Sizing: the docs explain "where 640 is the width and 480 is the height", show `![[Engelbart.jpg|100x145]]`, and state "If you only specify the width, the image scales proportionally." So `![[diagram.png|300x200]]` sets width and height, and `![[diagram.png|300]]` sets width only. The docs also show an anchor-plus-size form, `![[Engelbart.jpg#outline|100]]`.

The embed docs state directly: "You can also embed specific headings and blocks." Their printed example shows the block form - `![[Internal links#^b15695]]` - and image anchors appear as `![[Engelbart.jpg#outline|100]]`. The heading-embed form `![[Project Brief#Weekly plan]]` is a composition from those documented link destinations: heading links use `#Heading` per Internal links.md, while the embed doc prints the block form rather than the heading form verbatim.

PDFs: "To embed a PDF:" the docs show `![[Document.pdf]]`, and "You can also open a specific page in the PDF by adding `#page=N` to the link destination, where `N` is the number of the page:" with `![[Document.pdf#page=3]]`.

### 5. Callouts (Callouts.md)

The base form is `> [!info] Here's a callout title` followed by `>` lines. The docs state the block "supports **Markdown**, [[Internal link|Wikilinks]], and [[Embed files|embeds]]", including an image embed inside the callout (`> ![[Engelbart.jpg]]`).

The word after `[!` is the type identifier: "The type identifier determines how the callout looks and feels." Two documented rules: "any unsupported type defaults to the `note` type" and "The type identifier is case-insensitive."

The Supported types section shows 13 types: `note`, `abstract`, `info`, `todo`, `tip`, `success`, `question`, `warning`, `failure`, `danger`, `bug`, `example`, `quote` - that is the set printed in that section, not a claim about every identifier Obsidian accepts. Aliases are documented for several types: `summary` and `tldr` (abstract), `hint` and `important` (tip), `check` and `done` (success), `help` and `faq` (question), `caution` and `attention` (warning), `fail` and `missing` (failure), `error` (danger), and `cite` (quote).

Foldable callouts: the docs' FAQ asks "Are callouts foldable?" and answers "Yes!", showing `> [!faq]- Are callouts foldable?`. The sign goes directly after the type: `-` renders it collapsed, `+` renders it expanded. So `> [!tip]-` starts collapsed and `> [!question]+` starts expanded.

Nested callouts: "You can nest callouts in multiple levels." The docs example nests with extra `>` levels:

```md
> [!question] Can callouts be nested?
> > [!todo] Yes!, they can.
> > > [!example]  You can even use multiple layers of nesting.
```

### 6. Practical vault conventions (practical Obsidian convention, not an Obsidian requirement)

- Give each project one note (`Project Brief`) and link recurring blocks by custom ID instead of retyping them.
- Use aliases when a note title is long or changes often; the link target stays stable.
- Keep images in one folder so embed lines stay short and portable.
- Fold long reference material into `-` callouts so the note stays scannable.

## Common Failure Modes & Practical Fixes

| Failure mode | Practical fix | Source |
|---|---|---|
| Heading link breaks after renaming a heading outside Obsidian | Rename the heading inside Obsidian so its internal-link auto-update applies, or edit the `#Heading` part of the link manually | This guide |
| `^my-id` does not resolve | Put a blank space before the caret at the end of the block's line (`...text ^my-id`); the identifier belongs at the end of the line, not inside the sentence | This guide |
| Image or note shows as a link instead of embedding | Add the leading `!`: `[[diagram.png]]` links, `![[diagram.png]]` embeds | This guide |
| Foldable callout stays static | The `-` or `+` sign must come directly after the type inside the brackets: `> [!tip]-` or `> [!tip]+` | This guide |
| Callout renders as a plain note | The type identifier is misspelled; unsupported types default to `note`, and identifiers are case-insensitive | This guide |

## Sources

All quotes in this guide are taken verbatim from the `obsidianmd/obsidian-help` repository, pinned to commit `50c20c5bae8441eb229711dd85c52f9c15f4e4b1` and accessed 2026-12-17:

- [Internal links.md](https://raw.githubusercontent.com/obsidianmd/obsidian-help/50c20c5bae8441eb229711dd85c52f9c15f4e4b1/en/Linking%20notes%20and%20files/Internal%20links.md)
- [Embed files.md](https://raw.githubusercontent.com/obsidianmd/obsidian-help/50c20c5bae8441eb229711dd85c52f9c15f4e4b1/en/Linking%20notes%20and%20files/Embed%20files.md)
- [Callouts.md](https://raw.githubusercontent.com/obsidianmd/obsidian-help/50c20c5bae8441eb229711dd85c52f9c15f4e4b1/en/Editing%20and%20formatting/Callouts.md)

*Published by AllieCat Productions (online digital publishing & tools).*
