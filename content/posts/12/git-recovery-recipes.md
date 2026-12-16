---
title: "Git Undo & Recovery Playbook: Exact reflog, revert, reset, and restore Commands"
date: "2026-12-16"
lane: "12"
slug: "git-recovery-recipes"
author: "AllieCat Productions"
description: "Recover lost Git work using exact reflog, revert, reset, and restore commands, with scenario tables for uncommitted, staged, and pushed changes."
tags: ["git", "reflog", "recovery", "version-control"]
draft: false
categories: ["CLI & Git Recipes"]
review_passes: 3
---

# Git Undo & Recovery Playbook: Exact reflog, revert, reset, and restore Commands

Git keeps a private ledger of almost every movement your branch tip makes, and
that ledger is the difference between "that commit is gone" and "that commit is
right here." This playbook maps each recovery scenario to the exact command,
with the defaults straight from the official Git documentation.

*Defaults and flags documented against current git-scm.com docs accessed 2026-12-16; `git restore` requires Git 2.23+.*

## Quick Copy-Paste Recovery Decision Table

| Scenario | Command | What it does |
|---|---|---|
| Discard uncommitted changes to a tracked file | `git restore <file>` | Restores the working tree file from the index (default restore location) |
| Unstage a staged change, keep the edits | `git restore --staged <file>` | Restores the index entry from HEAD; same effect as `git reset <pathspec>` |
| Throw away staged AND working-tree edits | `git restore --staged --worktree <file>` | Both locations restored; with `--staged`, content comes from HEAD by default |
| Undo the last commit, keep edits staged | `git reset --soft HEAD^` | Moves the branch tip back; working tree and index untouched |
| Undo the last commit, keep edits unstaged | `git reset --mixed HEAD^` | Default mode: working directory unchanged, index reset to the new HEAD |
| Undo the last commit and discard its edits | `git reset --hard HEAD^` | Overwrites index and working tree to match the new HEAD |
| Undo a commit that is already pushed | `git revert <sha>` | Records a NEW commit that reverses the earlier patch; safe for shared history |
| Recover from a bad hard reset | `git reflog`, then `git reset --hard <sha>` | Reflog shows where the tip was before the reset |
| Recover a deleted branch | `git reflog`, then `git branch <name> <sha>` | Find the branch tip in the reflog, recreate the branch at that sha |
| Undo a merge commit | `git revert -m <parent-number> <merge-sha>` | Tells revert which side of the merge was the mainline |

## How the reflog actually expires (the numbers that matter)

- Reachable reflog entries are kept for **90 days** by default (`gc.reflogExpire`).
- Unreachable entries (not reachable from the current tip) are kept for **30 days** by default (`gc.reflogExpireUnreachable`).
- Both settings accept `now` (expire everything immediately) or `never` (suppress expiration altogether).
- Per-reference overrides work with `gc.<pattern>.reflogExpire` -- for example `gc.refs/stash.reflogExpire` applies only to matching refs.
- `git reflog expire --expire=<time> --expire-unreachable=<time>` prunes older entries on demand; `git reflog drop` removes the reflog itself entirely.
- `git gc` runs the same expiration as part of normal housekeeping.

## Step-by-step: the four recovery moves

### 1. git restore -- undo edits before they are committed

`git restore` arrived in Git 2.23.0 (released 2019-08-16). It separates the two
jobs the old `git checkout` mashed together:

- No flag: restores the working tree -- the default when neither `--staged` nor `--worktree` is given.
- `--staged`: restores the index only. With `--staged`, content comes from HEAD by default; use `--source=<commit>` to restore from somewhere else.
- Both: `git restore --staged --worktree <file>` resets both locations.

```bash
# Throw away local edits to app.py and start from the committed version
git restore app.py

# Unstage config.yaml but keep your edits in the working tree
git restore --staged config.yaml
```

### 2. git reset -- move the branch tip, three flavors

Before any reset, Git sets `ORIG_HEAD` to the tip of the current branch -- a
free safety net. Modes (the default is `--mixed`):

- `--soft`: working tree and index unchanged; only the tip moves. `git reset --soft HEAD~5` followed by `git commit` collapses the last 5 commits into one.
- `--mixed` (default): the index is updated to match the new HEAD, so nothing stays staged; the working directory is untouched.
- `--hard`: index and working tree are overwritten to match the new HEAD.
- `--merge` / `--keep`: meant for resetting out of a conflicted merge.

`git reset <pathspec>` is the exact opposite of `git add <pathspec>`: it
unstages the named files -- equivalent to `git restore --staged <file>`.

### 3. git revert -- undo a pushed commit without rewriting history

Revert records a new commit that reverses the changes introduced by an earlier
commit. It requires a clean working tree (no modifications relative to HEAD).

```bash
git revert HEAD~3            # reverse the changes of the fourth-last commit
git revert -m 1 <merge-sha>  # revert a merge, side 1 is the mainline
git revert -n master~5..master~2  # revert a range without committing yet
```

- `-e` opens the commit message for editing (the default when run from a terminal).
- Reverting a merge without `-m` fails because Git cannot know which side is the mainline.

### 4. git reflog -- find the sha of anything you think is gone

```bash
git reflog --date=iso           # full movement history of HEAD
git reflog show feature-branch  # movement history of a specific ref
git branch recovered-tip HEAD@{3}   # recreate a branch at an old reflog entry
git reset --hard HEAD@{3}       # put the branch tip back where it was
```

## Common Failure Modes & Practical Fixes

| Problem | Fix | Source |
|---|---|---|
| `git restore` says unknown command | Git is older than 2.23.0; upgrade, or use `git checkout -- <file>` / `git reset <file>` instead | git-restore version table |
| Hard reset wiped work you needed | `git reflog`, find the pre-reset sha, `git reset --hard <sha>`; ORIG_HEAD also marks the pre-reset tip | git-reset / git-reflog docs |
| Deleted a branch by accident | `git reflog` (HEAD's reflog -- the deleted branch's own reflog is gone with the ref), find the branch tip sha there, then `git branch <name> <sha>` (if the branch was never checked out, scan dangling commits with `git fsck --lost-found`) | git-reflog / git-fsck docs |
| Reverting a merge errors out | Pass `-m <parent-number>` to say which side is the mainline | git-revert docs |
| Reflog entries disappeared | Defaults: 90 days reachable, 30 days unreachable; `git gc` prunes on its schedule; check `gc.reflogExpire*` settings | git-gc docs |
| Staged the wrong files | `git reset <pathspec>` is the inverse of `git add <pathspec>`; same as `git restore --staged` | git-reset docs |
| Want to squash the last N commits | `git reset --soft HEAD~N` then `git commit` | git-reset docs example |

## Sources (all accessed 2026-12-16)

- https://git-scm.com/docs/git-reflog -- reflog show/drop/expire subcommands and pruning rules
- https://git-scm.com/docs/git-gc -- `gc.reflogExpire` defaults to 90 days, `gc.reflogExpireUnreachable` defaults to 30 days
- https://git-scm.com/docs/git-restore -- introduced in Git 2.23.0; default restore location is the working tree
- https://git-scm.com/docs/git-reset -- mode table (`--soft`, `--mixed` default, `--hard`), ORIG_HEAD behavior
- https://git-scm.com/docs/git-revert -- new-commit reversal, clean-tree requirement, `-m` for merges

*Published by AllieCat Productions (online digital publishing & tools).*
