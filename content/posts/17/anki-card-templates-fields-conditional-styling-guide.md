---
title: "Anki Card Templates, Conditional Fields & CSS Styling Guide: Clean Front/Back Cards Without Blank Clutter"
date: "2026-12-17"
lane: "17"
slug: "anki-card-templates-fields-conditional-styling-guide"
author: "AllieCat Productions"
description: "Copy-paste Anki card templates: FrontSide back templates, conditional {{#Field}} blocks, hint/type filters, special fields, and night-mode CSS styling."
tags: ["anki", "card-templates", "flashcards", "spaced-repetition", "css-styling"]
draft: false
categories: ["Study Systems"]
review_passes: 3
---

# Anki Card Templates, Conditional Fields & CSS Styling Guide: Clean Front/Back Cards Without Blank Clutter

Anki renders every card from three small pieces: a Front Template, a Back Template, and one Styling block. Get those three right and your cards stay clean, load fast, and survive dark mode. This guide is built strictly from the official Anki Manual (docs.ankiweb.net, accessed 2026-12-17) and uses plain study-card fields: `Term`, `Definition`, `Example`, `Hint`.

## Quick Copy-Paste Summary

**Front Template** (copy this into Ctrl + 1; the hint link sits on the front so learners can reveal it before flipping):

```html
<div class="term">{{Term}}</div>
<div class="deckline">{{Deck}} / {{Type}}</div>
{{#Hint}}<div class="hint"><strong>Hint:</strong> {{hint:Hint}}</div>{{/Hint}}
```

**Back Template** (copy this into Ctrl + 2; it re-shows the front via `{{FrontSide}}` and hides the optional blocks when the field is empty):

```html
{{FrontSide}}
<hr id=answer>
<div class="definition">{{Definition}}</div>
{{#Example}}<div class="example"><strong>Example:</strong> {{Example}}</div>{{/Example}}
```

**Styling** (copy this into Ctrl + 3; `.card.nightMode` keeps the deck readable on dark mode):

```css
.card {
  font-family: arial, sans-serif;
  font-size: 20px;
  text-align: center;
  color: black;
  background-color: white;
}
.card.nightMode {
  color: #dddddd;
  background-color: #222222;
}
.term { font-weight: bold; font-size: 1.4em; }
.deckline { font-size: 0.7em; color: #777777; }
.definition { margin-top: 12px; }
.example { margin-top: 8px; font-style: italic; }
.hint { margin-top: 8px; }
```

## Exact Configuration / Step-by-Step Walkthrough

1. Open any note and click the `Cards...` button inside the editing screen to open the Card Types window. The `Ctrl + 1` / `Ctrl + 2` / `Ctrl + 3` shortcuts apply inside that window -- they switch between the Front template, Back template and Styling panes, not directly in the note editor. The Anki Manual states: "You can switch between Front template, Back template and Styling with Ctrl + 1, Ctrl + 2, and Ctrl + 3. In Anki, templates are written in HTML" (Card Templates, docs.ankiweb.net/manual/templates/intro).
2. Replace `{{Term}}`, `{{Definition}}` and the rest with your own field names. Any field name wrapped in double braces is replaced with that field's content at review time.
3. Keep `{{FrontSide}}` on the Back template so the front is shown above the answer. The Field Replacements page shows the default back template as `{{FrontSide}} <hr id=answer> {{Back}}`, meaning "show me the text that's on the front side, then a divider line" (docs.ankiweb.net/manual/templates/fields).
4. Wrap optional content in conditional blocks. The Card Generation page's "Conditional Replacement" section documents both forms: `{{#FieldName}} This text is only shown if FieldName has text in it {{/FieldName}}` and the inverted `{{^FieldName}} This text is only shown if FieldName is empty {{/FieldName}}` (Card Generation, docs.ankiweb.net/manual/templates/generation). The same page shows a real-life label example: `{{#Tags}} Tags: {{Tags}} {{/Tags}}`, which prints the label only when the note actually has tags. The Field Replacements page pairs an opening tag with a closing one for a custom hint link: `{{#Back}} <a class=hint ...> Show Back</a><div ...>{{/Back}}`.
5. Use special fields anywhere: `{{Tags}}` (the note's tags), `{{Type}}` (the note type), `{{Deck}}` (the card's deck) and `{{Subdeck}}` (the card's subdeck) all work inside templates (Field Replacements page).
6. Add filters where they earn their keep: `{{hint:MyField}}` shows a link labeled "show hint" that reveals the field when clicked; `{{type:Foreign Word}}` turns the field into a type-in-the-answer box -- "When reviewing, Anki will display a text box where you can type in the answer, and upon hitting Enter or showing the answer, Anki will show you which parts you got right and which parts you got wrong" (Field Replacements page, "Checking Your Answer"). Note that the type answer boxes do not appear in the preview dialog or in AnkiWeb.
7. Remember the generation rule: Anki "will not create cards with empty front sides. Thus if 'My Field' was empty, and one card's front template included only that field, the card would not be created" (Card Generation, docs.ankiweb.net/manual/templates/generation). A front template that is only an empty field produces no card at all.
8. Practical Anki convention, not an Anki requirement: put static text labels (like "Example:") inside the same `{{#Field}}` block as the content, so an empty field removes the whole block instead of leaving an orphaned label.

## Template Syntax Reference Table

| Syntax | What it does | Source |
|---|---|---|
| `{{Field}}` | Replaces with the field's content at review time | Anki Manual |
| `{{FrontSide}}` | On the back template, re-shows everything rendered on the front | Anki Manual |
| `{{#Field}}...{{/Field}}` | Renders contents only when Field is not empty | Anki Manual |
| `{{^Field}}...{{/Field}}` | Renders contents only when Field is empty | Anki Manual (Card Generation) |
| `{{Tags}}` | The note's tags | Anki Manual |
| `{{Type}}` | The note's type | Anki Manual |
| `{{Deck}}` / `{{Subdeck}}` | The card's deck / subdeck | Anki Manual |
| `{{hint:Field}}` | Renders a "show hint" link revealing the field | Anki Manual |
| `{{type:Field}}` | Renders a type-in-the-answer text box; Anki shows which parts you got right and wrong | Anki Manual |
| `.card` | CSS applied to every card | Anki Manual |
| `.card.nightMode` | CSS applied when Anki is in night mode | Anki Manual |
| Static labels inside `{{#Field}}` blocks | Keeps empty fields from leaving orphaned labels | This guide |

## Common Failure Modes & Practical Fixes

| Failure | Practical fix | Source |
|---|---|---|
| Empty optional field leaves an orphaned label like "Example:" | Wrap the label and the content together in `{{#Example}}...{{/Example}}` so both vanish when the field is empty | This guide |
| Card is not generated at all | The front template evaluated blank; Anki skips cards with empty front sides, so populate a front-template field (or include a field that actually has content on the front). If edits left previously generated cards empty, clear them via Tools -> Empty Cards in the main window | This guide |
| Styling breaks in dark mode | Colors were hardcoded on `.card` only; define `.card.nightMode` with your dark palette so night mode gets its own colors | This guide |
| Template syntax errors from nesting | Every `{{#Field}}` needs a matching `{{/Field}}` and every `{{^Field}}` a matching `{{/Field}}`; mismatched pairs are the usual cause | This guide |

## Sources (accessed 2026-12-17)

- Card Templates: https://docs.ankiweb.net/manual/templates/intro -- the `Cards...` button, `Ctrl + 1` / `Ctrl + 2` / `Ctrl + 3` template switching, and HTML/CSS template basics.
- Field Replacements: https://docs.ankiweb.net/manual/templates/fields -- default back template `{{FrontSide}} <hr id=answer> {{Back}}`; `{{hint:MyField}}` "show hint" link; special fields `{{Tags}}`, `{{Type}}`, `{{Deck}}`, `{{Subdeck}}`; type-in-the-answer boxes under "Checking Your Answer".
- Card Generation: https://docs.ankiweb.net/manual/templates/generation -- empty-front-side rule, "Conditional Replacement" (`{{#FieldName}}` / `{{^FieldName}}`), the `{{#Tags}}` label example, and Tools -> Empty Cards.
- Styling & HTML: https://docs.ankiweb.net/manual/templates/styling -- `.card` styling, card-specific `.card1` overrides, and `.card.nightMode { background-color: #555; }`.

*Published by AllieCat Productions (online digital publishing & tools).*
