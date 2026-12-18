---
title: "Obsidian Bases Syntax and Obsidian Web Clipper Vault Workflows Guide: .base Files, Filters, Formulas, Summaries and Local Clipping"
date: "2026-12-18"
lane: "11"
slug: "obsidian-bases-syntax-web-clipper-core-workflows-guide"
author: "AllieCat Productions"
description: "Obsidian Bases guide: .base files, and/or/not filters, formulas, summaries, table and card views, plus Web Clipper templates for local vault capture."
tags: ["obsidian", "bases", "web-clipper", "properties", "markdown"]
draft: false
categories: ["Digital Templates"]
review_passes: 3
---

# Obsidian Bases Syntax and Obsidian Web Clipper Vault Workflows Guide: .base Files, Filters, Formulas, Summaries and Local Clipping

Obsidian Bases turns your notes into database-like views, and the Web Clipper feeds those notes from the web. This guide is grounded in official Obsidian documentation as of 2026-12-18; doc-grounded, not runtime-tested.

## Quick Copy-Paste Summary

A complete starter .base file combining filters, formulas, property display names, custom summaries, and two views:

```yaml
filters:
  and:
    - file.hasTag("book")
formulas:
  rating_label: 'if(rating, rating.toFixed(1) + " / 5")'
properties:
  formula.rating_label:
    displayName: Rating
summaries:
  roundedAverage: 'values.mean().round(1)'
views:
  - type: table
    name: "Library"
    groupBy:
      property: note.status
      direction: ASC
    order:
      - file.name
      - note.rating
      - formula.rating_label
    summaries:
      note.rating: roundedAverage
  - type: cards
    name: "Gallery"
    limit: 24
```

The Library view groups by status and averages the numeric rating property; the rating_label formula renders the same rating as a display string like '4.5 / 5', so it appears as a column but is not aggregated.

## What Bases Is

Bases is a core plugin that lets you create database-like views of your notes. Using a base you can view, edit, sort, and filter files and their properties. Each base can have several views with different layouts such as tables and cards.

All the data in Obsidian Bases is stored in your local Markdown files and their properties. The views are described by the Bases syntax, which can be saved as a .base file or embedded in code blocks within your Markdown files.

Built-in view types:

- Table: files as rows with columns that show properties of those files.
- List: files as a list with bulleted or numbered markers.
- Cards: files as a grid, for gallery-like views with images.
- Kanban: cards organized into columns based on a grouped property.
- Map: files as pins on an interactive map.

Additional layouts can be added by community plugins.

## Filters: and / or / not

By default a base includes every file in the vault. There is no from or source like in SQL or Dataview. The filters section lets you define conditions to narrow down the dataset, and filters combine with and, or, and not:

```yaml
filters:
  or:
    - file.hasTag("tag")
    - and:
        - file.hasTag("book")
        - file.hasLink("Textbook")
    - not:
        - file.hasTag("book")
        - file.inFolder("Required Reading")
```

There are two opportunities to apply filters: at the global filters level, where they apply to all views in the base, and at the view level, where they apply only to a specific view. When evaluating for a view, the two sections are concatenated.

## Formulas and Property Prefixes

The formulas section defines formula properties that can be displayed across all views in the base file:

```yaml
formulas:
  formatted_price: 'if(price, price.toFixed(2) + " dollars")'
  ppu: "(price / age).toFixed(2)"
```

You reference properties with type-specific prefixes:

- Note properties are defined in the note frontmatter, for example note.price or note["price"]. If no prefix is specified, the property is assumed to be a note property.
- File properties describe the file itself, for example file.size or file.ext. You can also reference the file object directly, e.g. file.hasLink().
- Formula properties are other formulas in the base, for example formula.formatted_price.

A formula can use values from other formula properties, as long as there is no circular reference. Formula properties are always stored as strings in YAML, but their actual output data type is determined by the type of the underlying data and the return value of any functions used. Note the use of nested quotes is necessary to include text literals in the YAML field; text literals must be enclosed in single or double quotes.

## Properties Configuration

The properties section stores configuration information about each property. In tables the display name is used for the column headers. Display names are not used in filters or formulas.

```yaml
properties:
  status:
    displayName: Status
  formula.formatted_price:
    displayName: "Price"
  file.ext:
    displayName: Extension
```

## Summaries

The summaries section defines custom summary formulas. In summary formulas, the values keyword is a list of the input values. Example: customAverage: 'values.mean().round(3)' is the default Average formula with the value rounded to a different number of places.

The default summary formulas are: Average (the mathematical mean of all numbers), Min, Max, Sum, Range (the difference between Max and Min), Median, and Stddev for number inputs; Earliest, Latest, and Range (the difference between Latest and Earliest) for date inputs; Checked and Unchecked for boolean inputs, counting the true and false values; and Empty, Filled, and Unique for any input type, counting the empty values, the non-empty values, and the unique values. At the view level, summaries maps property names to a named summary, and summaries perform an aggregation on the property across all rows.

## Views: type, order, groupBy, groupOrder

Each entry in the views list defines a separate view of the same data, and there can be as many different views as needed. Core view keys (combining the syntax doc's view reference with the example YAML, where `limit` and `order` appear):

- type selects from the built-in and plugin-added view types (for example table or kanban).
- name is the display name, and can be used to define the default view.
- limit caps how many rows are shown.
- groupBy specifies a property and sort direction; the value of the specified property for each row is used to place the row into groups.
- groupOrder specifies the order and visibility of groups. If present, only groups whose values are listed are shown, in that order. An empty list hides all groups. Remove groupOrder to show all groups in the order defined by groupBy.
- order lists the properties in column order, for example file.name, file.ext, note.age, formula.ppu.
- summaries maps property names to a named summary.

There is no standalone `sort:` view key in the core Bases schema; ordering is expressed through `groupBy` (property plus direction) and the `order:` column list (plugin-defined views may store their own view-specific sort state).

Example kanban view: type: kanban with groupBy property note.status, direction: ASC, and groupOrder listing Planned, In progress, and Done in that order.

## Embedding a Base

You can embed base files in any other file using the ![[File.base]] syntax. To specify the default view use ![[File.base#View]].

Bases can also be embedded directly into a note using a base code block and the bases syntax:

```base
filters:
  and:
    - file.hasTag("example")
views:
  - type: table
    name: Table
```

Use the this object to access file properties. What this refers to depends on where the base is displayed: when the base is opened in the main content area, this points to properties of the base file itself (for example this.file.folder returns the folder path where the base is located). When the base is embedded in another file, this points to properties of the embedding file.

## Operators and Functions

Boolean operators combine or invert logical values: ! (logical not), && (logical and), and || (logical or). Bases also support arithmetic operators and date arithmetic. A type system is used by formulas and filters to apply functions to properties, covering strings, numbers, booleans, dates, durations, objects, lists, files, links, and URLs. See the Functions list for functions usable in formulas and filters.

## Obsidian Web Clipper

Obsidian Web Clipper is a free browser extension that lets you highlight pages and save web content to your vault. Install it from the official directory for your browser: Chrome Web Store (for Chrome, Brave, Arc, Orion, and other Chromium-based browsers), Firefox Add-Ons (for Firefox and Firefox Mobile), Safari Extensions (for macOS, iOS, and iPadOS), or Edge Add-Ons.

You access the clipper via the browser toolbar icon, hotkeys, or the context menu, and you save a page with the Add to Obsidian button. When you open the extension, Web Clipper extracts data from the current web page following the settings in your template. By default it attempts to intelligently extract only the main article content, excluding other elements on the page. You can override this: a custom template takes precedence, a selection is used if present (Ctrl/Cmd+A selects the entire page), and highlights are used if any are present.

Images are not automatically downloaded; images link to their web-based URL, which saves space but means they are not accessible offline if the URL stops working. Use the Download attachments for current file command to download images for any file.

Hotkeys (Windows/Linux): Ctrl+Shift+O opens the clipper, Alt+Shift+O quick clip, Alt+Shift+H toggles the highlighter, Alt+Shift+R toggles reader. Safari does not support editing hotkeys.

The interface has four sections: a header (template switcher, highlighter, reader, settings), properties (metadata extracted from the page that will be saved as properties in Obsidian), note content, and a footer (vault dropdown, folder field, Add to Obsidian).

Templates let you create templates that automatically capture and organize metadata from web pages; example templates are available in the clipper-templates repo. Variables pre-populate page data in your template, filters modify the output of template variables, and logic lets you use conditionals, loops, and set variables in templates. The Interpreter runs natural language prompts on the page to capture and modify data.

Everything you save is stored as durable Markdown files that you can read offline and preserve for the long term (per the obsidian-clipper GitHub README).

Privacy: Web Clipper saves content locally to your Obsidian vault and follows the Obsidian privacy policy. Your data is not collected, and no usage metrics are gathered. The code is open source and auditable at the [obsidian-clipper GitHub repository](https://github.com/obsidianmd/obsidian-clipper).

## Combined Workflow: Clip, Then Query

A practical pairing: clip book or recipe pages with a template that fills properties (status, rating, tags), then point a Bases table at the same folder so rows group by status, a formula renders the rating label, and a summary averages the numbers. The clipper owns capture, the base owns the view, and both read the same Markdown and properties.

## Troubleshooting

| Symptom | Fix | Source |
| --- | --- | --- |
| Base shows every file in the vault | add a global filters section; there is no from or source clause like SQL or Dataview | Bases syntax doc |
| Formula prints raw quotes | wrap text literals in single or double quotes inside the YAML string | Bases syntax doc |
| Grouped view shows no groups | groupOrder is present but empty; remove it to show all groups | Bases syntax doc |
| Embedded base shows unexpected this values | this points to the embedding file when embedded, not the base file | Bases syntax doc |
| Clipped images break offline | images link to their web URL; run Download attachments for current file | Clip web pages doc |
| Clipper skips part of the page | default extraction takes only the main article; select all with Ctrl/Cmd+A or use highlights | Clip web pages doc |

## Practical Vault Conventions

These are practical vault conventions, not Obsidian requirements: one tags list per note so file.hasTag filters stay simple, a status property for workflow state so kanban views group cleanly, and numeric rating properties so summaries like Average and Median have something to aggregate.

## Sources

- [Introduction to Bases](https://help.obsidian.md/bases) (accessed 2026-12-18)
- [Bases syntax](https://help.obsidian.md/bases/syntax) (accessed 2026-12-18)
- [Introduction to Obsidian Web Clipper](https://help.obsidian.md/web-clipper) (accessed 2026-12-18)
- [obsidian-clipper GitHub repository](https://github.com/obsidianmd/obsidian-clipper) (accessed 2026-12-18)

*Published by AllieCat Productions (online digital publishing & tools).*
