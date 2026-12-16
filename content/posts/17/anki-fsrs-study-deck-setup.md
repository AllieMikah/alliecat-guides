---
title: "The Anki FSRS Deck Design That Survives a 12-Week Exam Cram: Retention, Deck Options & Review Caps"
date: "2026-12-16"
lane: "17"
slug: "anki-fsrs-study-deck-setup"
author: "AllieCat Productions"
description: "Anki FSRS deck design for a 12-week exam cram: copy-paste Deck Options, desired retention, review caps, cloze patterns, and a failure-modes table."
tags: ["anki", "fsrs", "spaced-repetition", "study-tools", "exam-prep"]
draft: false
categories: ["Study Systems"]
review_passes: 3
---

# The Anki FSRS Deck Design That Survives a 12-Week Exam Cram: Retention, Deck Options & Review Caps

A 12-week exam cram is a scheduling problem, not a motivation problem. Anki's documented machinery gives you four levers that do the heavy lifting: FSRS (the scheduler that computes review intervals from your actual recall history), Desired Retention (how often you want cards to feel recallable when they come up), the two daily limits (New cards/day and Maximum reviews/day), and filtered decks (for the endgame when you stop learning and start hammering weak cards). This guide walks through an exact deck configuration, a card-design checklist, and the review-cap arithmetic for a generic 300-card biology unit. One honesty note up front: every setting name and default below comes from the official Anki Manual, but the specific numbers in the walkthrough (like "15 new cards a day") are practical study conventions computed from your card count -- they are not Anki built-in rules.

## Quick Copy-Paste Summary / Deliverable

Open your deck's options, apply this table, then follow the walkthrough below.

| Deck option | Value to paste | What the manual documents |
|---|---|---|
| FSRS | Enabled (toggle in the "FSRS" section at the bottom of the deck options page) | The toggle is shared by all presets; Anki 23.10, AnkiMobile 23.10 and AnkiWeb support it, AnkiDroid in 2.17+ |
| FSRS parameters | Click the "Optimize" button | Sits under the "FSRS parameters" field; recomputes the parameters from your review history |
| Desired retention | 90% (the documented default) | Controls how likely you are to remember cards when they are scheduled for review; the default value of 90% schedules cards so you have a 90% chance of remembering them when they come up for review again |
| New cards/day | Your plan (e.g. 15) | Controls how many new cards can be introduced each day you open the program; if you study fewer than the limit, or miss a day, the next day the counts go back to their original setting -- no catch-up |
| Maximum reviews/day | Your cap (e.g. 120) | Allows you to set an upper limit on the number of review cards to show each day; when the limit is reached, Anki shows no more review cards for that day |
| Bury new siblings | On (recommended — not quoted as factory default) | Delays other new cards of the same note (e.g. reverse cards, adjacent cloze deletions) until the next day |
| Bury review siblings | On (recommended — not quoted as factory default) | Delays other review cards of the same note until the next day |
| Bury interday learning siblings | On (recommended — not quoted as factory default) | Delays other learning cards of the same note that crossed a day boundary |
| Reschedule Cards on Change | Off (the documented default) | With the default, enabling FSRS or changing desired retention or parameters does not move existing due dates; future reviews simply use the new scheduling |

The numbers 15 and 120 are placeholders computed from your own card count in the walkthrough below -- practical study convention, not an Anki built-in rule.

## Exact Configuration / Step-by-Step Walkthrough

1. **Enable FSRS first, before touching anything else.** It lives in the "FSRS" section at the bottom of the deck options page. When you turn it on, SM-2-specific options like Graduating interval and Easy bonus are hidden, and the option is shared by all presets. Make sure every client you study on supports FSRS (Anki 23.10+, AnkiDroid 2.17+), or scheduling will behave inconsistently across devices.
2. **Keep your learning steps short.** The manual's short guide says to ensure all learning and re-learning steps are shorter than 1d so they can be completed on the same day FSRS takes over.
3. **Click Optimize once you have real history.** The "Optimize" button under the "FSRS parameters" field recomputes parameters from your reviews. Run it after a meaningful review history has accumulated rather than on day one (convention: a few hundred reviews in).
4. **Set Desired Retention.** The default of 90% means cards are scheduled so you have a 90% chance of remembering them when they come up for review. Parameters and desired retention are preset-specific, so you can keep separate presets for different decks.
5. **Set the two daily limits from your plan.** New cards/day controls how many new cards are introduced each day; unused quota does not carry over, so a steady number beats a heroic burst. Maximum reviews/day puts a hard ceiling on daily review load.
6. **Turn on all three burying options.** Anki gathers intraday learning cards first, then interday learning cards, then review cards; with burying enabled, siblings of the same note spread across days instead of clumping back-to-back.
7. **Design cards as you go.** Cloze deletions for isolated facts, Basic notes for paired concepts -- see the checklist below.
8. **Build the endgame filtered deck.** In the final stretch, create a filtered deck with order "most lapses" and a limit (e.g. 50): Anki then shows you only the 50 most-lapsed cards. Filtered decks can step outside the normal new-card limits, which is exactly what a pre-exam crunch needs.

## Cloze & Basic Card-Design Checklist

**Cloze notes (the Anki Manual's recommended fast path for isolated facts):**

- [ ] Select the Cloze note type, type your sentence into the "Text" field, select the text you want to hide, and click the [...] button. Anki replaces the selection with `{{c1::1913}}`-style markup.
- [ ] Remember: `{{c1::text}}` hides one deletion. Select another span and click [...] again to get `{{c2::Canberra}} was founded in {{c1::1913}}.` (the Anki Manual's example) -- adding that note creates two cards, one per deletion.
- [ ] Use hints when a blank is ambiguous: `{{c1::Canberra::city}}` shows "city" as the hint.
- [ ] One fact per deletion. If a sentence needs three separate blanks to be learnable, split it into three notes.
- [ ] Keep deletions inside a single sentence so context survives on both sides of the card.

**Basic notes (for paired concepts and definitions):**

- [ ] Front = prompt, back = the paired answer; keep each card to one association.
- [ ] Use the `</>` button to edit a field's underlying HTML when plain text is not enough (tables, lists, formatting).
- [ ] Pin sticky fields (Anki 2.1.45+) so shared header content is not cleared out between cards.

**Answer-button habit (from the studying page):** each answer button shows the next time the card will be reviewed if you select it. Use Again when your answer is incorrect or you could not recall it, and Good when your answer is correct but took some mental effort. Pressing Hard instead of Again is the one habit FSRS explicitly cannot adapt to -- so answer honestly with Again.

## 12-Week Review-Cap Math Walkthrough

Scenario: a 300-card biology unit, exam 12 weeks out. Everything below is built on the documented settings above; the specific numbers are practical study convention, not Anki built-in rules.

**Weeks 1-3: learn everything.** 300 cards over 21 days is 14.3 cards/day, so set New cards/day = 15 and you finish the learning phase with a small buffer. Because unused quota does not carry over, missing a day costs you exactly that day's cards and nothing more -- the next day resets to 15.

**Weeks 4-10: reviews ramp.** Every learned card starts generating reviews. Rough arithmetic (convention, not a documented figure): assume each card collects somewhere between 6 and 8 reviews across the whole run, so near the end you are looking at roughly 15 x 6-8 = 90-120 reviews per day. Set Maximum reviews/day = 120 as your ceiling. If the daily load feels heavy, lower Desired Retention (say to 80%): FSRS schedules cards so recall probability at review time matches that target, so a lower target spaces cards further apart and trims the daily count.

**Weeks 11-12: endgame.** No new cards. Build a filtered deck with order "most lapses" and a limit of 50 -- Anki shows only the 50 most-lapsed cards. The search area accepts everything the browser search accepts, such as limiting to tags or finding cards forgotten a certain number of times. One documented gotcha: filtered decks cannot pull cards that are suspended, buried, or already in a different filtered deck, so unsuspend, unbury, or remove cards from other filtered decks first if a card refuses to show up.

**The whole plan in one line:** 15 new/day for three weeks, a 120-review ceiling for seven weeks, then a 50-card most-lapsed filtered deck for the last two.

## Common Failure Modes & Practical Fixes

| Failure mode | Practical fix | Source |
|---|---|---|
| Missed day seems to create an impossible backlog | Nothing carries over: the next day returns to your New cards/day setting. Keep the setting conservative so one missed day never stacks | This guide |
| Review avalanche mid-cram | Lower Desired Retention to space cards further apart, or lower New cards/day; Maximum reviews/day enforces a hard daily ceiling | This guide |
| FSRS misreads your answering style | Pressing Hard instead of Again is the one habit FSRS cannot adapt to; answer Again whenever recall failed | This guide |
| Sibling cards clump back-to-back | Enable all three burying options so same-note cards spread across days | This guide |
| A card refuses to appear in a filtered deck | Filtered decks skip suspended, buried, and cards already sitting in another filtered deck | This guide |
| Optimize run on day one with thin history | Click Optimize after a meaningful review history has accumulated (convention: a few hundred reviews) | This guide |

## Sources

All settings and defaults above were checked against the official Anki Manual on 2026-12-16:

- https://docs.ankiweb.net/deck-options.html (New cards/day, Maximum reviews/day, Burying, FSRS toggle, Optimize button, Desired Retention default of 90%, Reschedule Cards on Change)
- https://docs.ankiweb.net/studying.html (answer buttons, Again vs Good, next-review-time preview)
- https://docs.ankiweb.net/editing.html (Cloze note type, `{{c1::...}}` and `{{c2::...}}` syntax, hints, `</>` HTML button, sticky fields)
- https://docs.ankiweb.net/filtered-decks.html (filtered deck purposes, search area, limit and order options, "most lapses" example, suspended/buried exclusion)
