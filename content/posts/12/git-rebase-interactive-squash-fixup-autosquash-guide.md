---
title: "Git Interactive Rebase, Squash, Fixup & Autosquash Cookbook: Clean History Without Losing Work"
date: "2026-12-17"
lane: "12"
slug: "git-rebase-interactive-squash-fixup-autosquash-guide"
author: "AllieCat Productions"
description: "Copy-paste Git commands for interactive rebase: squash, fixup, autosquash, autostash, and safe recovery when rewriting shared history goes wrong."
tags: ["git", "rebase", "command-line"]
draft: false
categories: ["CLI & Git Recipes"]
review_passes: 3
---

# Git Interactive Rebase, Squash, Fixup & Autosquash Cookbook: Clean History Without Losing Work

Interactive rebase is how you clean up a branch before anyone else sees it: fold messy commits together, reword messages, drop experiments, and slot follow-up fixes into the exact commit they belong to. The official git manual defines the whole workflow in one sentence: rebase will "Transplant a series of commits onto a different starting point," and interactive mode adds "a list of the commits which are about to be rebased" that "the user [can] edit ... before rebasing." Everything below was checked against the git-scm.com manual pages and re-tested locally against a live repository on `git 2.55.0.windows.3` with single-line commit subjects (multi-paragraph squash stacking was not tested).

## Quick Copy-Paste Summary / Deliverable

```bash
# 1. See exactly what you are about to rewrite
git log --oneline -10

# 2. Open the interactive todo list for the last 3 commits
git rebase -i HEAD~3

# 3. Record a follow-up fix that autosquash will place for you
# (stage your fix with git add first)
git commit --fixup=HEAD~1

# 4. Rebase again so fixup commits land next to their targets
git rebase -i --autosquash HEAD~3

# 5. Mid-rebase escape hatches
git rebase --abort
git rebase --continue
git rebase --skip
```

## Interactive Rebase Command Reference

The todo list that `git rebase -i` opens supports these commands. Per the manual, the oneline descriptions next to each hash are "purely for your pleasure" -- git works off the commit names, so do not edit or delete the hashes.

| Command | What it does | When to use it |
| --- | --- | --- |
| pick | Applies the commit unchanged | Default line for every commit in the todo |
| reword | Applies the commit, then opens an editor for its message | Fixing a typo or vague subject |
| edit | Stops after applying the commit so you can edit files or the message, amend, and continue | Reworking a commit in place |
| squash | Folds the commit into the previous one and combines both messages | Merging small follow-ups into one commit |
| fixup | Folds the commit into the previous one and discards its message | Quick fixes where only the target's message matters |
| drop | Removes the commit entirely | Throwing away an experiment you no longer want |
| break | Interrupts the rebase without applying any commit first | Pausing mid-series for manual setup |

## Squash vs Fixup: The Message Rule

The manual draws the distinction precisely: "If you want to fold two or more commits into one, replace the command 'pick' for the second and subsequent commits with 'squash' or 'fixup'." The difference is what happens to the messages:

- The suggested commit message for a folded commit is "the concatenation of the first commit's message with those identified by 'squash' commands, omitting the messages of commits identified by 'fixup' commands, unless 'fixup -c' is used."
- With `fixup -c`, "the suggested commit message is only the message of the 'fixup -c' commit, and an editor is opened allowing you to edit the message."
- `fixup -C` gives "the same behavior as 'fixup -c' except without opening an editor."

Local test result: squashing commit `c3` into `c2` produced a single commit whose message body contained both subjects stacked with a blank line between them -- exactly the documented concatenation.

If the folded commits had different authors, "the folded commit will be attributed to the author of the first commit."

## Fixup Commits and Autosquash

`git commit --fixup=<commit>` creates a commit pre-titled `fixup! <original subject>` so a later rebase knows where it belongs. The git-commit manual defines the three forms:

- Plain `--fixup=<commit>` "creates a 'fixup!' commit which changes the content of <commit> but leaves its log message untouched."
- `--fixup=amend:<commit>` "creates an 'amend!' commit which also replaces the log message of <commit> with the log message of the 'amend!' commit."
- `--fixup=reword:<commit>` "creates an 'amend!' commit which replaces the log message of <commit> with its own log message but makes no changes to the content of <commit>."

Then `git rebase -i --autosquash` does the placement for you. Per the manual, it will "Automatically squash commits with specially formatted messages into previous commits being rebased. If a commit message starts with 'squash! ', 'fixup! ' or 'amend! ', the remainder of the title is taken as a commit specifier, which matches a previous commit if it matches the title or the hash of that commit."

Local test result: after committing `ft1`, then `ft2`, then a `--fixup=ft1` commit, `git rebase -i --autosquash` produced a todo ordered `pick ft1`, `fixup <hash> # fixup! ft1`, `pick ft2` -- the fixup line moved directly beneath its target. Resolving a conflict and continuing folded the fixup's content into `ft1` while `ft1` kept its original subject.

Convention for readers: make the fixup commit right after the mistake you are correcting, and keep the range wide enough that the target commit is inside the rebase. If the target sits outside the range, the `fixup!` commit just stays where it is and nothing gets folded.

## Dirty Worktrees and Rebase Recovery

`--autostash` lets you rebase without committing first: it will "Automatically create a temporary stash entry before the operation begins, and apply it after the operation ends. This means that you can run rebase on a dirty worktree." The manual adds a warning: "the final stash application after a successful rebase might result in non-trivial conflicts."

Local test result: with a modified file left uncommitted, `git rebase -i --autostash` completed and the uncommitted change was back in the worktree afterward, still showing as modified.

The three recovery commands work like this, per the manual:

- After resolving conflicts, "you can continue the rebasing process with git rebase --continue."
- "Stop the git rebase and return your branch to its original state with git rebase --abort."
- "Skip the commit that caused the merge conflict with git rebase --skip."

Local test results: a conflict stopped the rebase with the file marked as both-modified; `git rebase --abort` returned the branch to the exact pre-rebase commit hash, and `git rebase --skip` dropped the conflicting commit and finished the rebase.

## Rewriting Shared History

Rebasing a branch others have built on is the classic trap. The manual is blunt about it: "Rebasing (or any other form of rewriting) a branch that others have based work on is a bad idea: anyone downstream of it is forced to manually fix their history." The recommended fix from the downstream side is described in the RECOVERING FROM UPSTREAM REBASE section of the git-rebase manual, but the real fix is to avoid rebasing the upstream in the first place.

Practical convention: rebase freely on private branches and local topics; once a branch is pushed and someone else has pulled it, either coordinate a force-push window with the team or leave the shared history alone and add new commits on top. When you do force-push a rebased branch, `git push --force-with-lease` is the safer option: it protects the remote refs that are going to be updated by requiring their current value to be the same as the remote-tracking branch you have for them, and the push fails otherwise.

## Step-by-Step Walkthrough

1. Run `git log --oneline` and pick an `<upstream>` -- the commit just below the range you want to rewrite. It can be any valid commit, not just a branch name.
2. Run `git rebase -i <upstream>`. The todo list opens with one `pick` line per commit, oldest first.
3. Edit the lines: reorder them, change `pick` to `reword`, `edit`, `squash`, `fixup`, or `drop`, or delete lines you do not want.
4. Save and close the editor. Git replays the commits; when a conflict stops the rebase, fix the files, `git add` them, and run `git rebase --continue` (or `git rebase --skip` to drop that commit).
5. For a follow-up fix to an earlier commit, run `git commit --fixup=<commit>`, then `git rebase -i --autosquash <upstream>` so the fix lands directly under its target.
6. If anything goes sideways mid-rebase, `git rebase --abort` restores your branch to its exact pre-rebase commit. If you ran with `--autostash`, remember the final stash application after a successful rebase might result in non-trivial conflicts -- check the worktree when the rebase finishes.

## Common Rebase Failure Modes

| Failure mode | Symptom | Recovery |
| --- | --- | --- |
| Conflict during a pick or fixup | Rebase stops with unmerged paths | Resolve the files, `git add`, then `git rebase --continue` |
| Wrong todo line edited | A different commit than intended gets rewritten | `git rebase --abort` restores the original branch state |
| Dirty worktree blocks the rebase | Rebase refuses to start | Commit first, or rerun with `--autostash` |
| fixup! commit never folds | The fixup stays at the tip of the branch | Widen the range so the target commit is inside the todo |
| Folded commit ends up empty | Rebase pauses on empty amend, or a redundant commit is dropped from the log | If rebase pauses, abort with `git rebase --abort` (or keep it with `git commit --allow-empty`); if already finished, recover the pre-rebase branch tip via `git reflog` |
| Shared branch rewritten without warning | Collaborators see divergent history | Coordinate a force-push window, or rebase only private branches |

The `fixup! commit never folds` and `Folded commit ends up empty` rows are practical convention from hands-on rebase use rather than verbatim manual claims; the manual documents the underlying mechanics: `--autosquash` placement and reflog-based recovery.

## Sources

- https://git-scm.com/docs/git-rebase (accessed 2026-12-17)
- https://git-scm.com/docs/git-commit (accessed 2026-12-17)
- https://git-scm.com/docs/git-push (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
