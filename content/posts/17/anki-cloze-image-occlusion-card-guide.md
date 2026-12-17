---
title: "Anki Cloze Deletion & Built-In Image Occlusion Guide: Exact Syntax, Hints & Sibling Burying"
date: "2026-12-17"
lane: "17"
slug: "anki-cloze-image-occlusion-card-guide"
author: "AllieCat Productions"
description: "Anki cloze deletion syntax cheat sheet, built-in image occlusion modes, sibling burying settings, and one failure-modes table from the official manual."
tags: ["anki", "cloze-deletion", "image-occlusion", "spaced-repetition", "study-tools"]
draft: false
categories: ["Study Systems"]
review_passes: 3
---

# Anki Cloze Deletion & Built-In Image Occlusion Guide: Exact Syntax, Hints & Sibling Burying

Cloze deletion is the process of hiding one or more words in a sentence, and Anki's built-in Image Occlusion notes apply the same idea to images. This guide gives you the exact syntax cheat sheet, the two image occlusion modes, the sibling burying settings, and one failure-modes table -- all anchored to the official Anki Manual (docs.ankiweb.net), accessed 2026-12-17. Where a number or workflow is a practical study convention rather than a documented Anki rule, it is labeled as such.

## Quick Copy-Paste Summary / Deliverable

### Cloze Syntax Cheat Sheet

| Syntax | What it does | Cards created | Manual anchor |
|---|---|---|---|
| `{{c1::text}}` | Hides `text`; the `c1` part means one cloze deletion has been created | One card per cloze number in the note | editing#cloze-deletion |
| `{{c1::text::hint}}` | Shows `hint` in brackets while the real text stays hidden | One card | editing#cloze-deletion |
| `{{c1::a}} ... {{c1::b}}` | Same number groups both deletions onto one card; both hidden at once | One card | editing#cloze-deletion |
| `{{c1::a}} ... {{c2::b}}` | Different numbers create separate cards, each hiding one part | One card per number | editing#cloze-deletion |
| `{{c1::outer {{c2::inner}}}}` | Nested cloze deletions, supported since version 2.1.56 | One card per distinct cloze number | editing#cloze-deletion |
| `{{c1,2,3,4::word}}` | One deletion appears on multiple cards, each hiding the word in a different context | One card per listed number | editing#cloze-deletion |

Worked example, straight from the manual's own geography example: the sentence `Canberra was founded in 1913.` becomes `Canberra was founded in {{c1::1913}}.` when you select `1913` and click the [...] button. Selecting `Canberra` and clicking [...] again gives `{{c2::Canberra}} was founded in {{c1::1913}}.` -- adding that note creates two cards: one shows `Canberra was founded in [...].` with the full sentence on the answer, the other shows `[...] was founded in 1913.`

### Built-In Image Occlusion: Two Modes

Anki 23.10+ supports Image Occlusion cards natively. An Image Occlusion (IO) note is a special case of cloze deletion based on images instead of text. Each IO note uses one of two modes:

| Mode | Behavior | Best for (practical study convention) |
|---|---|---|
| Hide All, Guess One | All areas are hidden and only one area at a time is revealed while learning | Testing recall of every region from memory before any reveal |
| Hide One, Guess One | Only one area at a time is hidden and revealed during learning; the other areas stay visible | Learning regions one at a time while keeping the rest as context |

### Sibling Burying Settings

| Deck option | What the manual documents |
|---|---|
| Bury new siblings | Whether other new cards of the same note (e.g. reverse cards, adjacent cloze deletions) will be delayed until the next day |
| Bury review siblings | Whether other review cards of the same note will be delayed until the next day |
| Bury interday learning siblings | Whether other learning cards of the same note that crossed a day boundary will be delayed until the next day |

## Exact Configuration / Step-by-Step Walkthrough

### 1. Create a cloze note

1. On the Add screen, select the Cloze note type. Anki provides a special cloze deletion type of note to make creating clozes easy.
2. Type your text into the "Text" field, drag the mouse over the text you want to hide, and click the [...] button. Anki replaces the selection with `{{c1::...}}`.
3. The default cloze note type has a second field called Extra, shown on the answer side of each card. Use it for usage notes or extra information.
4. The cloze note type is treated specially by Anki and cannot be created based on a regular note type. To customize it, clone the existing Cloze type. Formatting can be customized, but it is not possible to add extra card templates to the cloze note type.

### 2. Use hints and partial-word deletions

Cloze deletions don't need to fall on word boundaries. If you select `anberra` rather than `Canberra`, the question appears as `C[...] was founded in 1913`, which itself acts as a hint. You can also give yourself hints that don't match the text: write `Canberra::city was founded in 1913`, select `Canberra::city`, and press [...] -- Anki treats the text after the two colons as a hint, producing `{{c1::Canberra::city}}`, which appears at review as `[city] was founded in 1913.`

### 3. Group or split deletions with cloze numbers

Different cloze numbers (`c1`, `c2`, ...) create separate cards. If you change `c2` to `c1`, only one card is created, with both deletions hidden on it. If you hold down Alt (Option on a Mac) while creating a cloze, Anki automatically uses the same number instead of incrementing it -- the quick way to build grouped cards.

### 4. Nest clozes when you need overlapping deletions

From version 2.1.56, nested cloze deletions are supported: `{{c1::Canberra was {{c2::founded}}}} in 1913` is valid. The inner cloze is entirely nested within the outer. There is no support for partial overlaps, such as two deletions sharing the word "was". The current implementation can only handle a limited amount of nesting: in Anki 24.11 it is 3 levels; in other versions the limit is around 8, but Anki may become slow as you approach the limit, and it is not possible to extend the limit. Practical study convention, not an Anki Manual rule: keep yourself to a few levels of nesting.

### 5. Put one deletion on multiple cards

Anki supports a syntax that allows a single cloze deletion to appear on multiple cards: `{{c1::-te}}, {{c2::-sion}}, or {{c3::-tion}} are {{c1,2,3,4::feminine}}.` (In the manual's French example the first suffix carries an acute accent on its e; it is normalized to plain ASCII `-te` here.) This creates 4 cards, each hiding "feminine" in a different context. The same result can be achieved with the older nested syntax (`{{c4::{{c3::{{c2::{{c1::feminine}}}}}}}}`), but the new syntax is easier to read and write while the old syntax is more verbose.

### 6. Build Image Occlusion cards

1. Open the Add screen, click on "Type" and choose "Image Occlusion" from the list of built-in note types.
2. Click Select Image to load an image file from your computer, or Paste image from clipboard if you have an image copied.
3. In the IO editor, click the icons on the left to add areas. There are three basic shapes: Rectangle, Ellipse, and Polygon.
4. Choose the mode for the note: Hide All, Guess One (all areas hidden, one revealed at a time) or Hide One, Guess One (one area hidden at a time, the others visible).
5. The default IO note type has standard fields: Header (displayed above the image on the front and back of each card), Back Extra (displayed below the image on the back), and Comments (not displayed on the cards). Click the Toggle Mask Editor button to access them and edit the note's tags.
6. Click Add. Anki adds a card for each shape or group of shapes you added.

While reviewing IO cards, a "Toggle Masks" button appears just below the image. In Hide All, Guess One mode it temporarily clears all shapes of the note. When editing, the Group selection tool clusters shapes so two or more single shapes create only one card once grouped; deleting a shape does not delete its associated card automatically -- use Tools > Empty Cards afterwards, the same as with regular cloze deletions.

### 7. Type-in answers for clozes

To test your ability to type a cloze answer correctly, edit the card template and add `type:` in front of the field you want to compare. For cloze note types, the manual documents `{{type:cloze:Text}}`: add `{{type:cloze:Text}}` to both the front and back template, so the back looks something like this: `{{cloze:Text}} {{type:cloze:Text}} {{Extra}}`. When reviewing, Anki displays a text box; upon hitting Enter or showing the answer, Anki shows which parts you got right and which parts you got wrong. Notes from the manual: only one typing comparison can be used on a card; it only supports a single line; the type answer boxes don't appear in the preview dialog or in AnkiWeb; Anki uses a monospaced font for the comparison so the provided and correct sections line up.

### 8. Configure sibling burying

When you answer a card that has siblings, Anki can prevent the card's siblings from being shown in the same session by automatically burying them. Buried cards are hidden from review until the clock rolls over to a new day or you manually unbury them using the "Unbury" button at the bottom of the deck overview screen. Anki will bury siblings even if the siblings are not in the same deck (for instance, if you use the deck override feature). Enable burying from the deck options screen -- there are separate settings for new cards and reviews:

- **Bury new siblings:** whether other new cards of the same note (e.g. reverse cards, adjacent cloze deletions) will be delayed until the next day.
- **Bury review siblings:** whether other review cards of the same note will be delayed until the next day.
- **Bury interday learning siblings:** whether other learning cards of the same note that crossed a day boundary will be delayed until the next day.

Two documented behaviors worth knowing:

1. When Anki gathers cards, it first gathers intraday learning cards, then interday learning cards, then review cards, and finally new cards. If you have all burying options enabled, the sibling that comes earliest in that list will be shown -- for example, a review card will be shown in preference to a new card.
2. Siblings later in the list can not bury earlier card types. For example, if you disable burying of new cards and study a new card, it will not bury any interday learning or review cards, and you may see both a review sibling and a new sibling in the same session.

Anki will only bury siblings that are new or review cards; it will not hide cards in learning, as time is of the essence for those cards. Editorial note reconciling the studying and deck-options manual pages: that sentence applies to intraday learning cards studied on the same day, whereas learning cards that crossed a day boundary are handled separately via 'Bury interday learning siblings' in Deck Options. On the other hand, when you study a learning card, any new/review siblings will be buried. Also note that a card cannot be buried and suspended at the same time: suspending a buried card will unbury it, and suspended cards can't be buried.

## Common Failure Modes & Practical Fixes

| Failure mode | Practical fix | Source |
|---|---|---|
| Two clozes overlap only partially and Anki will not nest them | Partial overlaps are unsupported; restructure so the inner cloze is entirely nested within the outer one, or use the two-field workaround (paste the text into two separate Text fields, e.g. `{{c1::Canberra was founded}} in 1913` in Text1 and `{{c2::Canberra}} was founded in 1913` in Text2) | This guide |
| Nesting goes too deep and Anki becomes slow | The limit is 3 levels in Anki 24.11 and around 8 in other versions, and it is not possible to extend the limit; practical study convention: keep to a few levels | This guide |
| Siblings appear in the same session and clutter review | Enable the burying options in deck options; note that siblings later in the gather order (intraday learning, interday learning, review, new) can not bury earlier card types | This guide |
| A suspended card will not stay buried | A card cannot be buried and suspended at the same time; suspending a buried card unburies it, and suspended cards can't be buried | This guide |
| Deleting IO shapes leaves orphan cards behind | Deleting a shape does not delete its associated card automatically; run Tools > Empty Cards afterwards, the same as with regular cloze deletions | This guide |
| Type-in answer box does not appear where expected | Only one typing comparison can be used per card, it supports a single line only, and the type answer boxes do not appear in the preview dialog or in AnkiWeb | This guide |
| Cloze note customization hits a wall | The cloze note type cannot be created based on a regular note type; clone the existing Cloze type, and remember extra card templates cannot be added to it | This guide |

## Sources (official Anki Manual, accessed 2026-12-17)

- Cloze Deletion and Image Occlusion: https://docs.ankiweb.net/manual/editing (sections `#cloze-deletion` and `#image-occlusion`)
- Siblings and Burying: https://docs.ankiweb.net/manual/studying (section `#siblings-and-burying`)
- Burying deck options: https://docs.ankiweb.net/manual/deck-options (section `#burying`)
- Checking Your Answer (type-in answers): https://docs.ankiweb.net/manual/templates/fields (section `#checking-your-answer`)

*Published by AllieCat Productions (online digital publishing & tools).*
