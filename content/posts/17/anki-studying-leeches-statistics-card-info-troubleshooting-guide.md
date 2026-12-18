---
title: "Anki Studying, Leeches, Card Info & Statistics Troubleshooting Guide"
date: "2026-12-17"
lane: "17"
slug: "anki-studying-leeches-statistics-card-info-troubleshooting-guide"
author: "AllieCat Productions"
description: "Master Anki studying mechanics, leech handling, card info, and statistics graphs with documented shortcuts, thresholds, and retention tables."
tags: ["anki", "spaced-repetition", "studying", "leeches", "statistics", "card-info"]
draft: false
categories: ["Study Systems"]
review_passes: 3
---

# Anki Studying, Leeches, Card Info & Statistics Troubleshooting Guide

Anki's daily loop is small and fully documented: cards move between states as you answer them, leeches are the failure-tracking layer that catches cards you keep forgetting, and the statistics window plus Card Info give you the diagnostics to tell whether your scheduling actually works. This guide walks all three official manual pages -- Studying, Leeches, and Card Info/Graphs/Statistics -- with the documented behaviors, shortcuts, and thresholds quoted directly.

## Quick Copy-Paste Daily Study & Weekly Leech-Audit Checklist

Daily study:

1. Select a deck and press **S** to study it (or press **/** to open the Study Deck switcher and type to filter).
2. Show the answer with **Space** or **Enter**; then press **Space** or **Enter** again to select **Good**. Keep one finger on **1** for when you forget.
3. Rate honestly: **Again** for incorrect or unretrieved answers (used "about 5-20% of the time"), **Good** when it took some mental effort ("about 80-95% of the time" -- the most common button when Anki is used properly), **Hard** when correct but doubtful or slow, **Easy** when recall took no mental effort.
4. If you cannot answer within about 10 seconds, show the answer and move on -- that is the manual's general rule.
5. Press **I** on the study screen for Card Info; press **T** for the Statistics window.

Weekly leech audit:

6. Watch the lapse counter: "Each time a review card 'lapses' (is failed while it is in review mode), a counter increases. When this counter reaches 8, Anki tags the note as a leech and suspends the card." The threshold is adjustable in deck options, including whether to suspend at all.
7. Expect repeat warnings: they "occur at half the initial leech threshold. For example, if you set the warning at 8 lapses, future warnings will happen every 4 lapses (at 12, 16, and so on)."
8. For each leech pick one documented fix: **edit** (change how the information is presented -- the "most efficient method"), **delete** (or leave suspended if it might be useful for future reference), or **wait** (suspend one of two interfering items until the other is firmly ingrained).

```text
S            study the selected deck; return to overview from study
/            Study Deck switcher (type to filter deck names)
Space/Enter  show answer, then select Good
1 / 2 / 3 / 4   Again / Hard / Good / Easy
I            Card Info (study screen)
T            Statistics window
```

## Exact Configuration / Step-by-Step Walkthrough

### 1. Studying screen mechanics

Study sessions are scoped: "Study in Anki is limited to the currently selected deck as well as any subdecks it contains." The deck overview splits work into three types: "The cards are split into three types: New, Learning, and To Review." (Relearning cards show up in the Today statistics and in the review log with type 2 -- see section 3.) Buried cards appear in grey on the overview if sibling burying is enabled. "While studying, you can return to the overview by pressing the S key on your keyboard."

When a card is shown, "only the question is shown at first." Show the answer with the Show Answer button or Space. The recall rule of thumb: "if you can't answer within about 10 seconds, it's probably better to move on and show the answer than keep struggling to remember."

The four answer buttons, with their documented roles and typical usage:

- **Again** (keyboard shortcut 1): "Select this when your answer is incorrect or when you couldn't recall the answer. If your answer is partially correct, you should be strict with yourself: if it counts as a fail in a real-life context outside of Anki, then it counts as a fail in Anki as well. You'll typically use this button about 5-20% of the time."
- **Hard** (shortcut 2): "Select this button when your answer is correct, but you had doubts about it or it took a long time to recall."
- **Good** (shortcuts 3, Space, Enter): "Select this when your answer is correct, but it took some mental effort to recall it. When Anki is used properly, this should be the most commonly used button. You'll typically use this button about 80-95% of the time."
- **Easy** (shortcut 4): "Select this if your answer is correct and it took no mental effort to recall it."

If four buttons are too many, the manual sanctions a two-button mode: "you can also use only Again and Good buttons." Each button "shows the next time a card will be reviewed again if you select that button."

Scheduling behavior you can rely on: review answers get "a small amount of random 'fuzz' to prevent cards that were introduced at the same time and given the same ratings from sticking together," learning cards get "up to 5 minutes of extra delay," and "It is not possible to turn this feature off."

The More menu exposes the card/note actions. The four that matter for study hygiene:

- **Flag Card**: "Adds a colored marker to the card, or toggles it off. Flags will appear during study, and you can search for flagged cards in the Browse screen." Flags can be renamed from the browser in Anki 2.1.45+.
- **Bury Card / Note**: "Hides a card or all of the note's cards from review until the next day." Unbury via the button on the deck overview.
- **Suspend Card / Note**: "Hides a card or all of the note's cards from review until they are manually unsuspended (by clicking the suspend button in the browser)."
- **Mark Note**: "Adds a 'marked' tag to the current note, so it can be easily found in the browser... if the note has multiple cards, all cards will appear in a search for the marked tag. Most users will want to use flags instead."

Two more from the same menu: **Reset card** "Moves the current card to the end of the new queue," with options to restore the original position and to reset the review and lapse counters to zero; and **Set Due Date**, which "Puts cards in the review queue, and makes them due on a certain date."

Sibling burying rules: "When you answer a card that has siblings, Anki can prevent the card's siblings from being shown in the same session by automatically 'burying' them." Buried cards stay hidden "until the clock rolls over to a new day or you manually unbury them." "Anki will only bury siblings that are new or review cards. It will not hide cards in learning, as time is of the essence for those cards. On the other hand, when you study a learning card, any new/review siblings will be buried." Burying has separate deck-option settings for new cards and reviews. And the interaction rule: "a card cannot be buried and suspended at the same time. Suspending a buried card will unbury it. Suspended cards can't be buried."

Display order across subdecks: "By default, for new cards, Anki gathers cards from the decks in alphabetical order." You can force ordering with deck names because "the '-' character comes before alphabetical characters, and '~' comes after them" -- so "-Vocab" sorts first and "~My Textbook" sorts last. Learning cards "are fetched from all decks at once and shown in the order they are due."

Falling behind: "When you fall behind in your reviews, Anki by default prioritizes cards that have been waiting the longest," and Anki "factors in that delay when determining the next time a card should be shown," so a long break does not force a restart.

### 2. Leeches: what triggers one and how to fix it

"Leeches are cards that you keep forgetting. Because they require so many reviews, they take up a lot more of your time, compared to other cards."

The trigger and the default threshold: "Each time a review card 'lapses' (is failed while it is in review mode), a counter increases. When this counter reaches 8, Anki tags the note as a leech and suspends the card. The threshold, and whether to suspend or not, can be adjusted in the deck options."

Repeat warnings: "If you keep failing that card, Anki will continue to alert you about the leech periodically. These warnings occur at half the initial leech threshold. For example, if you set the warning at 8 lapses, future warnings will happen every 4 lapses (at 12, 16, and so on)."

The three documented fix paths:

- **Editing** -- "The most efficient method to deal with leeches is to change how the information is presented. Maybe your cards have too much information, or you're trying to memorize something without fully understanding it." The manual points to the 20 rules of formulating knowledge by Dr Piotr Wozniak, notes that "Some cards can benefit from a mnemonic," and warns that "it takes a lot of experience to know how to formulate the material properly."
- **Deleting** -- "If the material you're struggling with isn't important enough to justify the time spent, you can simply delete the card." If it might matter later, "you can leave it suspended."
- **Waiting** -- for interference cases (the manual's example: an English learner confusing "disappoint" with "disappear"), "you might want to leave one of the words suspended until you have learned the other one well, and then unsuspend it."

### 3. Card Info and Statistics: the diagnostics layer

Card Info opens three ways: "by using the Cards>Info menu item, by right-clicking on the card and then selecting Info, or by pressing I on the study screen." The documented fields:

- **Position**: "It shows the order the card will appear in relative to other new cards. The position can be changed in the browser. Once a card has been studied, the position is not used, unless the card is manually reset to new again."
- **Interval**: "The delay from one review to the next. Times are abbreviated; '0s, 1m, 3h, 4d, 5mo, 6y' refers to seconds, minutes, hours, days, months and years respectively."
- **Ease**: "The approximate amount the interval will grow when you answer a review card with the 'Good' button."
- **Review history** (bottom section): "Rating denotes the button (1 = Again, 4 = Easy). When cards are manually rescheduled using the 'reset' or 'set due date' actions, the type will be listed as Manual and the rating as 0."

The statistics window opens "by clicking on Stats button at the top of the main window, or by pressing T." Scope controls:

- **Deck**: "By default, the statistics window will show statistics from the currently selected deck and any subdecks it may contain," and from Anki 2.1.61 there is a deck selector at the bottom.
- **Collection**: "If you select this checkbox, statistics will be shown for your entire collection. You can also display graphs for arbitrary searches by adding filters in the search box at the top (2.1.28+)."
- **History**: "By default, Anki shows you statistics for the last 12 months. You can change this to all history scope or deck life scope at the top."
- **Save PDF** saves a PDF document of the statistics to a file on your desktop. On deleted notes: "When you delete notes, their review history is maintained in Anki. It will not be included when looking at statistics for a specific deck... but will be included when you look at statistics for the whole collection." The old graph style remains "accessible with a Shift-click on the Stats button."

Today section: a "review" is "one answering of a card," so learning cards count. **Again Count** "is the number of reviews that you have failed (i.e., pressed Again on)," and the correct percentage "is the number of cards you did 'not' fail divided by the total number of cards you studied." **Learn, Review, Relearn, Filtered** counts reviews by card type, including "studied in a filtered deck when not due." Calming note: "The stats for the current day are not a good overall indicator of your learning progress; everyone has bad days and good days."

The graphs, in documented order:

- **Future Due**: "an estimated number of reviews that will be due on a given day in the future if you learn no new cards and fail no cards." Daily load "is calculated as follows: 1/I1 + 1/I2 + ... + 1/In" where In is the n-th card's interval (intervals under one day count as 1). Example from the manual: "you have a card with an interval of 10 days and a card with an interval of 50 days. Daily load = 1/10 + 1/50 = 0.12." Overdue cards are excluded from the forecast.
- **Calendar**: past review activity; hovering shows revisions per day; clicking a day makes it the starting day.
- **Reviews**: counts of reviews per day/week/month, colored by mature, young, relearning, or learning cards, plus a group for filtered/cram cards studied while not due.
- **Card Counts**: pie chart "of mature, unseen, young/learn, and suspended cards," with exact numbers in the key.
- **Review Time**: same shape as the review-count graph but measuring time spent per card.
- **Review Intervals**: number of cards at each interval; the time scope "limits how far out the intervals are displayed."
- **Card Ease**: distribution of ease factors plus the average for the selected deck/collection.
- **Card Stability** (FSRS only): "Stability is defined as the amount of time required for the probability of recall to decrease from 100% to 90%."
- **Card Difficulty** (FSRS only): "Difficulty determines how quickly a card's interval grows after each review."
- **Card Retrievability** (FSRS only): "'Retrievability' is synonymous with 'probability of recall'." Estimated total knowledge "is the total number of cards you are likely to currently remember, calculated by multiplying average retrievability by the number of cards that have been reviewed at least once."
- **Hourly Breakdown**: percentage of total reviews passed during given hours, with review volume as blue bars.
- **Answer Buttons**: counts of Again/Hard/Good/Easy across learning/new, young, and mature cards, plus correct percentages per card type.
- **True Retention Table**: "This table shows your retention across different cards and different time frames. A card is defined as 'mature' if its interval is >=21 days. Only one review per day - the first one - counts. Again counts as 'Fail'; Hard, Good, and Easy count as 'Pass'." If you use FSRS, "your true retention is expected to be close to your desired retention," and "data for a single day is noisy, so it's better to look at monthly data." The manual's recommendations when true retention misses desired retention: optimize FSRS parameters, use different presets per material type, "Suspend/reformulate leeches," and "Make sure you are using the answer buttons as intended." (The `>=21 days` quoted above is an ASCII rendering of the manual's `>=` maturity rule; the live page prints the threshold with the greater-than-or-equal sign.)

For deeper analysis, the manual points to the SQLite review log: "The most important table for statistics is the 'revlog' table, which stores an entry for each review that you conduct," with columns including id (Unix millisecond timestamp), cid, ease (1 for Again, 4 for Easy), ivl (positive in days, negative in seconds for learning cards), lastIvl, factor (permille -- "If the ease factor is 2500, the card's interval will be multiplied by 2.5 the next time you press Good"), time (milliseconds on question and answer), and type (0 learning, 1 review, 2 relearning, 3 early cram cards).

## Actions/Shortcuts & Diagnostics Reference Table

| Item | Where | Documented behavior |
|---|---|---|
| S | Decks screen / study screen | Studies the selected deck; returns to the deck overview while studying |
| / | Main window | Opens the Study Deck switcher; typed characters filter deck names |
| Space or Enter | Study screen | Shows the answer; with the answer shown, selects Good |
| 1 | Study screen | Again -- incorrect or unretrieved answer |
| 2 | Study screen | Hard -- correct but doubtful or slow |
| 3 | Study screen | Good -- correct with some mental effort |
| 4 | Study screen | Easy -- correct with no mental effort |
| I | Study screen | Opens Card Info for the current card |
| T | Main window | Opens the Statistics window |
| Flag Card | More menu | Colored marker on the card; searchable in Browse; renamable in 2.1.45+ |
| Bury Card / Note | More menu | Hides from review until the next day (or manual unbury) |
| Suspend Card / Note | More menu | Hides from review until manually unsuspended |
| Mark Note | More menu | Adds a marked tag covering all cards of the note |
| Reset card | More menu | Moves card to the end of the new queue; optional position/count restore |
| Set Due Date | More menu | Puts cards in the review queue due on a certain date |
| Card Info fields | Card Info panel | Position (order among new cards), Interval (delay between reviews), Ease (interval growth on Good), review history with rating 1=Again, 4=Easy |
| Deck vs Collection scope | Statistics window | Deck = selected deck + subdecks; Collection = entire collection; search filters in 2.1.28+; deck selector in 2.1.61+ |
| History scope | Statistics window | Default last 12 months; switchable to all history or deck life |
| Save PDF | Statistics window | Saves a PDF document of the statistics to a file on your desktop |
| Shift-click Stats | Main window | Opens the old (pre-2.1.28) graph style |
| Leech threshold | Deck options | Default counter of 8 lapses tags the note and suspends the card; threshold and suspend behavior adjustable |
| Leech warnings | Automatic | Repeat at half the initial threshold (e.g. every 4 lapses after 8) |
| True Retention maturity rule | Statistics | Mature = interval >=21 days; only the first review per day counts; Again=Fail, Hard/Good/Easy=Pass |
| revlog type codes | SQLite | 0 learning, 1 review, 2 relearning, 3 early cram cards |

## Common Failure Modes & Practical Fixes

| Failure | Symptom | Fix (with documented basis) |
|---|---|---|
| Pressed Hard when you actually forgot | Card lingers in a half-remembered state; lapse counts under-record | Again is "Select this when your answer is incorrect or when you couldn't recall the answer"; be strict: "if it counts as a fail in a real-life context outside of Anki, then it counts as a fail in Anki as well" |
| Ignored suspended leeches until exam week | Leeches pile up silently -- suspended cards are hidden from review | Run the weekly audit: edit (the "most efficient method"), delete, or wait; "If you think the card might be useful for future reference, you can leave it suspended" instead of deleting |
| Misread Bury vs Suspend | Expected a card back tomorrow but it never returns, or vice versa | Bury hides "until the next day" (unbury button on the overview); Suspend hides "until they are manually unsuspended"; "a card cannot be buried and suspended at the same time" |
| Checked retention on single-deck vs whole-collection scope | Numbers disagree after deletions | Deleted notes' history "will not be included when looking at statistics for a specific deck... but will be included when you look at statistics for the whole collection"; prefer monthly True Retention data over single-day numbers |
| Studied a parent deck and mixed queues | New cards from one subdeck interleaved with reviews from another | "New cards and reviews are gathered separately... click directly on the deck you want to study instead of one of the parent decks" |
| Judged progress by one bad day | Panic after a low-correctness session | "The stats for the current day are not a good overall indicator of your learning progress; everyone has bad days and good days" |
| Struggled on a card for ages | Session stalls; recall chains break | General rule: "if you can't answer within about 10 seconds, it's probably better to move on and show the answer" |

## Sources

- [Studying (Anki Manual)](https://docs.ankiweb.net/manual/studying) -- accessed 2026-12-17
- [Leeches (Anki Manual)](https://docs.ankiweb.net/manual/leeches) -- accessed 2026-12-17
- [Card Info, Graphs and Statistics (Anki Manual)](https://docs.ankiweb.net/manual/stats) -- accessed 2026-12-17

*Published by AllieCat Productions (online digital publishing & tools).*
