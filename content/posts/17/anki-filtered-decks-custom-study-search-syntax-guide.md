---
title: "Anki Filtered Decks, Custom Study & Search Syntax Cookbook: Exam Cramming Without Breaking FSRS Scheduling"
date: "2026-12-17"
lane: "17"
slug: "anki-filtered-decks-custom-study-search-syntax-guide"
author: "AllieCat Productions"
description: "Copy-paste Anki filtered-deck filters, Custom Study presets and search syntax for exam cramming: limit/order options, reschedule ON/OFF, rebuild vs empty."
tags: ["anki", "spaced-repetition", "filtered-decks", "search-syntax", "fsrs", "exam-prep"]
draft: false
categories: ["Study Systems"]
review_passes: 3
---

# Anki Filtered Decks, Custom Study & Search Syntax Cookbook: Exam Cramming Without Breaking FSRS Scheduling

A regular Anki deck shows you only what the scheduler thinks you need right now, inside your daily limits. When an exam is approaching, you usually need to step outside those limits: hammer one tag, drain a backlog, or drill the cards you keep failing. That is exactly what filtered decks are for, and the search syntax that feeds them is the same language you already use in the browser. This guide quotes the official Anki Manual for each piece, then assembles them into five copy-paste cram filters, an operator reference table, a six-step walkthrough, and a failure-modes table. One honesty note up front: every quoted behavior below comes from the official Anki Manual pages linked at the end, but the specific numbers in the walkthrough (like "limit 20") are drawn from the manual's own examples or are labeled as practical conventions.

Key documented facts up front:

- "When you study a regular deck in Anki, only a limited number of cards are shown: the cards Anki thinks you are about to forget, and a daily limit of new cards."
- "Cards automatically return to their home deck after they are studied in the filtered deck. This can be after a single review, or after multiple reviews, depending on your settings."
- "By default, Anki will return cards to their home decks with altered scheduling, based on your performance in the filtered deck."

## Quick Copy-Paste Summary / Deliverable

Five copy-paste filters for the search area of a filtered deck (or for the browser). Each one is backed by a documented manual behavior listed underneath:

```text
1. Exam-tag cram:      tag:exam
2. Backlog triage:     is:due prop:due<=-7      (overdue bucket)
   Just-due bucket:    is:due prop:due>-7
3. Leech drill:        prop:lapses>3            (order: most lapses, limit 20)
4. Recently missed:    rated:7:1                (answered Again in the last 7 days)
5. FSRS weak recall:   prop:r<0.9               (Anki 23.10+ with FSRS enabled)
```

Documented backing, filter by filter:

1. Tag-based cramming is a named use case: filtered decks are for "studying particular tags", and tag searches are documented as `tag:animal`, wildcarded as `tag:ani*`, and regex-matched with `tag:re:^parent$` (Anki 2.1.50+).
2. The manual's catching-up section ships these two filters verbatim as the recommended backlog split: "Just Due filter with: is:due prop:due>-7" and "Over Due filter with: is:due prop:due<=-7". `prop:due<=-1` means "all overdue cards", so the -7 boundary is the manual's own worked example.
3. `prop:lapses>3` means "cards that have lapsed more than 3 times." The manual's limit/order example is exactly this drill: "If you select 'most lapses' and a limit of 20 for example, then Anki will show you only the 20 most lapsed cards."
4. `rated:7:1` means "cards answered Again (1) in the last 7 days" -- your recently missed set, straight from the rating history.
5. `prop:r<0.9` means "cards with retrievability less than 0.9." The FSRS properties (`prop:s>21` stability, `prop:d>0.3` difficulty, `prop:r<0.9` retrievability) "require Anki 23.10+ and FSRS enabled" per the manual.

## Quick Exam-Cram Checklist

Practical convention, assembled from the documented options below:

- [ ] Create the cram with the Custom Study button when you want presets fast, or manually when you want an exact search. Documented: "The easiest way to create a filtered deck is with the Custom Study button, which appears at the bottom of the screen when you click on a deck."
- [ ] Pick an order that matches the drill: "most lapses" for leech work; for a forgotten-first backlog pick "Relative overdueness" -- when using FSRS, "overdueness is calculated based on each card's retrievability, and the desired retention in the deck preset". (Regular Deck Options uses "Ascending retrievability" when FSRS is enabled.)
- [ ] Set the limit so the session fits your exam window: "The limit option controls how many cards will be gathered into the deck."
- [ ] Decide rescheduling deliberately: ON folds cram answers back into your home-deck schedule; OFF gives a preview session where cards "are returned exactly as they started".
- [ ] Expect cards to leave the session as you answer them: "Cards automatically return to their home deck after they are studied in the filtered deck."
- [ ] Remember the exclusions: "Filtered decks cannot pull in cards that are suspended, buried, or already in a different filtered deck."
- [ ] Use Empty if you plan to reuse the deck later with Rebuild; use Delete when you are finished -- "No cards are deleted when you delete a filtered deck."
- [ ] Quote deck names that contain spaces, exactly as documented: `deck:"french words"`.

## Search Operator Reference Table

All entries verbatim or near-verbatim from the Anki Manual searching page; rows marked "(summary)" condense several documented rows into one.

| Search | Documented meaning |
| --- | --- |
| `deck:french` | Restricts to a deck; subdecks use `::`, e.g. `deck:french::words` |
| `deck:"french words"` | Quoted form for deck names containing spaces |
| `deck:filtered` | Matches cards sitting in filtered decks |
| `tag:animal` / `tag:ani*` | Tag search, with wildcard support |
| `tag:re:^parent$` | Regex tag search (Anki 2.1.50+), "disregarding any child tags" |
| `is:due` | "review cards and learning cards waiting to be studied." |
| `is:new` | "new cards." |
| `is:learn` | "cards in learning." |
| `is:review` | "reviews (both due and not due) and lapsed cards." |
| `is:suspended` | "cards that have been automatically or manually suspended." |
| `is:buried` | "cards that have been either automatically or manually buried." |
| `prop:ivl>=10` | "cards with interval of 10 days or more." (same family supports `<`) |
| `prop:due<=-1` | "all overdue cards." |
| `prop:lapses>3` | "cards that have lapsed more than 3 times." |
| `prop:reps<10` | "cards that have been answered less than 10 times." |
| `rated:1` / `rated:7:1` | "cards answered today." / "cards answered Again (1) in the last 7 days." |
| `added:7` / `edited:n` | Cards added in the last 7 days / note edited in the last n days (summary) |
| `flag:1` through `flag:7` | Cards carrying the corresponding flag color (summary) |
| `-term` | "You can prepend a minus sign ( - ) to a term to find notes that don't match the term." |
| `(a or b)` | "You can group search terms by placing them in parentheses" |
| space-separated terms | "an implicit and is inserted between each term"; "You can use or if you only need one of the terms to match." |
| `prop:s>21`, `prop:d>0.3`, `prop:r<0.9` | FSRS stability, difficulty, retrievability filters (Anki 23.10+, FSRS enabled) |

## Exact Configuration / Step-by-Step Walkthrough

### Step 1: Open Custom Study for the fast route

Click a deck and use the Custom Study button at the bottom of the screen. Per the manual, it "offers some convenient preset filters for common tasks like reviewing the cards that you have failed that day. It will create a filtered deck called 'Custom Study Session' and automatically open it for you." If a Custom Study Session deck already exists, "it will be emptied before a new one is created" -- rename it from the deck list first if you want to keep it.

### Step 2: Or build the filtered deck manually around an exact search

Create a filtered deck from the deck list and type your search into the search area. The manual is explicit about what that area does: "The search area controls what cards Anki will gather. All of the searches possible in the browser are also possible for filtered decks, such as limiting to tags, finding cards forgotten a certain number of times, and so on." Paste one of the five filters from above, or combine them: `tag:exam -is:learn` keeps the cram to material that has finished initial learning.

### Step 3: Set limit and order

"The limit option controls how many cards will be gathered into the deck. The order you select controls both the order cards are gathered in, and the order they will be reviewed in." The manual's worked example: order "most lapses" with a limit of 20 shows "only the 20 most lapsed cards". There is also an "enable second filter option" that "allows you to create a filtered deck comprised of two different searches" -- useful for pairing due cards with a smaller slice of ahead-of-schedule material.

### Step 4: Choose reschedule ON or OFF -- this is the FSRS decision

With rescheduling ON (the default), "Anki will return cards to their home decks with altered scheduling, based on your performance in the filtered deck." Your cram answers count: intervals and, with FSRS enabled, stability and difficulty move with them. Turn it off and "cards are shown in a simple 'preview mode', and when they are returned to their original deck, they are returned exactly as they started" -- use this for pure rehearsal before an exam when you do not want the cram to rewrite the schedule. With FSRS enabled, you can then target the session by model state: `prop:r<0.9` pulls everything whose retrievability has decayed below 90 percent.

### Step 5: Study -- cards leave the session as you answer them

"Cards automatically return to their home deck after they are studied in the filtered deck. This can be after a single review, or after multiple reviews, depending on your settings." The (re)learning steps apply inside the session: "Cards return to their home deck when (re)learning is complete. Thus if you have 3 learning steps, a new card will return to its home deck upon three presses of 'Good' or a single press of 'Easy'."

### Step 6: Rebuild, Empty, or Delete when the session changes

Re-run the search any time with the Rebuild button "at the bottom of the deck's overview screen". The Empty button "moves all cards in the filtered deck back to their home deck, but does not delete the empty filtered deck. This can be useful if you want to fill it again later (using the Rebuild button)." Deleting does the same thing as Empty "but also removes the emptied deck from the deck list", and "No cards are deleted when you delete a filtered deck."

## Common Failure Modes & Practical Fixes

| Failure mode | Why it happens | Practical fix |
| --- | --- | --- |
| Cram answers silently rewrite home-deck scheduling | Rescheduling is ON by default: cards return "with altered scheduling, based on your performance in the filtered deck" | Turn off "Reschedule cards based on my answers" for a pure preview cram; leave it ON when you want the cram to count toward the schedule |
| Cards disappear from the session mid-cram | "Cards return to their home deck when (re)learning is complete" -- with 3 learning steps, a card leaves after three Good presses or one Easy press | Accept the return as designed; Rebuild the deck afterwards to re-gather the same set |
| Rebuild pulls a different set than the first fill | Rebuild re-runs the search against the current card pool, which has changed since the last fill | Rebuild deliberately after the underlying state change, or Empty, adjust the search, then Rebuild |
| Suspended or buried cards never appear | "Filtered decks cannot pull in cards that are suspended, buried, or already in a different filtered deck" | Unsuspend or unbury first, or accept the exclusion; a browser search may show cards the deck will not take |
| Session shows fewer cards than the search matches | "The limit option controls how many cards will be gathered into the deck" | Raise the limit, or tighten the search so the top-N in your chosen order is what you actually want |
| Deck names with spaces break the search | The documented form quotes the name: `deck:"french words"` | Quote any deck name containing spaces |
| Custom Study Session deck gets replaced | "If an existing 'Custom Study Session' deck exists, it will be emptied before a new one is created" | Rename the session deck from the deck list if you want to keep it |
| Reviewing ahead of schedule achieves little | Documented: reviewing ahead again the next day means "going through those same new cards again, to little benefit" | Use targeted filtered decks for backlogs instead of blind review-ahead sessions |

## Sources

- Anki Manual, Filtered Decks: https://docs.ankiweb.net/manual/filtered-decks (accessed 2026-12-17)
- Anki Manual, Searching: https://docs.ankiweb.net/manual/searching (accessed 2026-12-17)
- Anki Manual, Deck Options: https://docs.ankiweb.net/manual/deck-options (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
