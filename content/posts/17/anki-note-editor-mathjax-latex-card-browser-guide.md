---
title: "Anki Note Editor, MathJax Equations and Card Browser Bulk Actions"
date: "2026-12-17"
lane: "17"
slug: "anki-note-editor-mathjax-latex-card-browser-guide"
author: "AllieCat Productions"
description: "A practical Anki guide to the note editor, sticky fields, MathJax and LaTeX equations, and Card Browser bulk actions including Find and Replace."
tags: ["anki", "spaced-repetition", "note-editor", "mathjax", "latex", "card-browser"]
draft: false
categories: ["Study Systems"]
review_passes: 3
---

# Anki Note Editor, MathJax Equations and Card Browser Bulk Actions

Anki's editing screen and browser are where most of your daily collection work actually happens. This guide walks through the Add and Edit workflow, the MathJax and LaTeX equation systems, and the Card Browser's bulk operations, using the official Anki manual as the source for every claim.

## The Note-First Workflow in Adding and Editing

In Anki you add notes rather than cards, and Anki creates cards for you. Click **Add** in the main window and the Add Notes window appears. The top left of the window shows the current note type, and the top right shows the current deck.

From the manual:

> While adding, you can click on the top left button to change note type, and the top right button to change deck. The window that opens up will not only allow you to select a deck or note type, but also to add new decks or manage your note types.

That means deck and note-type switching is not a separate admin step -- it is built into the add flow itself.

## The Editor Toolbar, Field by Field

The editor appears when you add notes, edit a note during reviews, or browse. The top left carries two buttons that open the fields window and the cards window. On the right sit the formatting controls:

- Bold, italic and underline work like they do in a word processing program.
- Two buttons set subscript or superscript text, which the manual notes is useful for chemical compounds like H2O or simple mathematical equations like x squared.
- Two buttons change text colour.
- The rubber eraser button clears any formatting in the currently selected text, including the colour of the text, whether the selected text is bold, and so on.
- Three further buttons create lists, set text alignment, and adjust text indent.

For media, the paper-clip button lets you select audio, images, and videos from your computer's hard drive and attach them to your notes. Alternatively, you can copy the media onto your computer's clipboard -- for instance, by right-clicking an image on the web and choosing "Copy Image" -- and paste it into the field you want. The microphone icon records from your computer's microphone and attaches the recording to the note. The Fx button shows shortcuts to add MathJax or LaTeX to your notes.

Two smaller controls matter more than they look:

- The `</>` button allows editing the underlying HTML of a field.
- The cloze bracket buttons are visible when a cloze note type is selected.

## Sticky Fields and Duplicate Checks

Anki 2.1.45+ supports adjusting sticky fields directly from the editing screen. If you click on the pin icon on the right of a field, Anki will not clear out the field's content after a note is added. That is the fix for anyone who types the same source, author, or tag into many notes.

Duplicate handling has one sharp edge worth knowing. Anki checks the first field for uniqueness, so it will warn you if you enter two cards with the same Front text. The uniqueness check is limited to the current note type, so if you study multiple languages with a different note type per language, identical Front fields will not be flagged as duplicates.

On what the check does not cover, the manual says:

> Anki does not check for duplicates in other fields automatically for efficiency reasons, but the browser has a "Find Duplicates" function, which you can run periodically.

Treat that periodic browser scan as part of your routine, not an emergency tool.

## MathJax: Inline and Display Equations

MathJax is a modern, browser-based typesetting system, useful for mathematical and chemical equations. From the manual:

> It does not require the installation of any extra software, so it is easy to use, and it is recommended for most users.

Support is broad: MathJax is supported out of the box on Anki 2.1+, AnkiMobile, and AnkiDroid 2.9+.

To use it: type an expression such as `\sqrt{x}` in a field, select the text you just typed, click the rightmost button in the editor, and choose "MathJax inline" from the menu. Anki rewrites the field so it reads `\(\sqrt{x}\)`.

The delimiter convention, stated explicitly in the manual:

> Anki uses `\(` and `\)` for inline equations, and `\[` and `\]` for display equations.

Chemical equations get the same treatment -- the manual documents mhchem support right here:

> Anki includes built in support for mhchem for rendering chemical equations.

mhchem is the MathJax extension for chemical formulas, and the manual points to its documentation at https://mhchem.github.io/MathJax-mhchem/.

If you want custom macros, Anki's bundled MathJax support is loaded before card content, so customization has to be done through a script tag in the field. The manual provides this example:

```html
<script>
MathJax.config.tex['macros'] = {
    R: '{\\mathbb {R}}',
};
if (typeof is_already_run == 'undefined') {
  is_already_run = true
  MathJax.startup.getComponents();
}
</script>
```

## LaTeX: Images, Packages, and Mobile Behavior

LaTeX works differently from MathJax: Anki generates an image for each LaTeX expression. Recent Anki versions refuse to generate LaTeX images by default, because of a real security consideration. The manual warns:

> LaTeX code can contain malicious commands that can read or write non-Anki data on your computer. For this reason, recent Anki versions will refuse to generate LaTeX images by default.

The manual strongly recommends against enabling LaTeX image generation if you use or plan to import shared decks. After that warning, it explains how to turn it on for your own cards:

> If you wish to use LaTeX on your own cards, you will need to enable the **Generate LaTeX images** option in the preferences screen.

You do not need to enable this option for shared decks: if a shared deck author has correctly generated all the images prior to sharing the deck, the images should already be available.

The cross-device behavior is the part that trips people up. When you review a card with LaTeX on it, Anki generates an image and places it in your collection's media folder for future use. From the manual:

> The web & mobile clients will display these images if they already exist, but can not generate the images on their own.

So the practical workflow is: generate on desktop first. To avoid reviewing every card once before you can study elsewhere, Anki can generate the images in bulk via Tools > Check Media.

For chemistry, music, and similar fields, Anki allows you to customize the LaTeX preamble so you can import custom packages. The manual's own example starts from a standard document class line such as `\documentclass[a4paper,12pt]{report}` and adds package imports on top of it.

The trade-off summary, drawn straight from the documented behavior: MathJax needs no installation and renders everywhere out of the box; LaTeX gives you full package-level typesetting but depends on desktop-generated images existing before mobile or web clients can show them.

## Card Browser: Table Modes and the Sidebar

Anki 2.1.45+ offers two modes: either cards or notes are shown in the data table. You change the current mode by clicking the switch at the top, to the left of the search area, or by keyboard shortcut:

```text
Ctrl+Alt+T      toggle Cards/Notes mode (Cmd+Opt+T on Mac)
Alt+1 / Alt+2   switch between the sidebar's Search and Selection tools
```

The switch also indicates whether Cards or Notes are currently shown, so you always know which mode you are in.

The sidebar on the left allows quick access to common search terms. On Anki 2.1.45+ it also provides a searchbar, facilities to edit tags and decks, and a choice of two different tools:

- The Search tool behaves as in previous versions: clicking an item searches for it, and holding Ctrl (Command on Mac) while clicking appends the clicked item to the search.
- The Selection tool allows selecting multiple items at the same time by holding Ctrl or Shift while clicking. It also enables drag-and-drop to reorder decks and tags.

Saved searches are a small quality-of-life feature: you can save the current search by right-clicking the topmost item in the sidebar, choosing **Save Current Search**, and typing in a name. You can also drag and drop any sidebar item onto that area to add an equivalent saved search.

## Find and Replace

The Find and Replace dialog replaces text on notes, and is available from the toolbar and the table's context menu. The first input field is for the text that is going to be replaced, the second one for the replacement. A dropdown lets you specify where Anki should look: in a note's tags (requires Anki 2.1.45+), in all fields, or just in a specific field.

By default, only selected notes will be affected. If you want to lift that restriction, untick the "selected notes only" checkbox (requires Anki 2.1.45+). The regular expression option allows you to perform complex replacements.

## Bulk Actions in Cards Mode

Seven card-level actions operate on the currently selected cards. They are also available through the context menu when a selected row is right-clicked in Cards mode:

| Action | What it does |
| --- | --- |
| Change Deck | Move currently selected cards to a different deck. |
| Set Due Date | Turns cards into review cards if they are new, and makes them due on a certain date. |
| Reset | Move currently selected cards to the end of the new queue; existing review history is preserved. In 2.1.50+, there are options to restore the original card position, and to reset the card's lapse and repetition counters. |
| Reposition | Change the order new cards will appear in. |
| Toggle Suspend | Suspend or unsuspend all selected cards, depending on the current card's state. |
| Flag | Toggle the flags of all selected cards. |
| Info | Show various information about the current card, including its review history. |

Table entries are condensed from the manual's action tables; wording is near-verbatim.

## Bulk Actions in Notes Mode

Twelve note-level actions are available in Notes mode, reachable from the toolbar or the context menu (in Notes mode the card actions live in a submenu):

| Action | What it does |
| --- | --- |
| Add Notes | Open the Add dialog. |
| Create Copy | Open a duplicate of the current note in the editor. |
| Export Notes | Open the Export dialog. |
| Add Tags | Add provided tags to all selected notes. |
| Remove Tags | Enter tags and remove them from all selected notes. |
| Clear Unused Tags | Remove all tags from the sidebar that are not used by any notes. |
| Toggle Mark | Mark or unmark all selected notes based on the current note's Marked state. |
| Change Note Type | Convert the selected notes from one type to another. |
| Find Duplicates | Open the Duplicates dialog. |
| Find and Replace | Open the Find and Replace dialog. |
| Manage Note Types | Open the Note Types dialog. |
| Delete | Delete all selected notes and their cards. |

Table entries are condensed from the manual's action tables; wording is near-verbatim.

One limit is worth stating plainly: deleting works on notes, because individual cards cannot be removed on their own -- delete the note and its cards go with it.

The browser also carries a Go menu, which exists to provide keyboard shortcuts to jump to various parts of the browser and to go up and down the card list.

## Sources

- Anki manual, Adding/Editing: https://raw.githubusercontent.com/ankitects/anki-manual/main/src/editing.md (accessed 2026-12-17)
- Anki manual, Math and Symbols: https://raw.githubusercontent.com/ankitects/anki-manual/main/src/math.md (accessed 2026-12-17)
- Anki manual, Browsing: https://raw.githubusercontent.com/ankitects/anki-manual/main/src/browsing.md (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
