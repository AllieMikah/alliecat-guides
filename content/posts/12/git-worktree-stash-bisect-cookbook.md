---
title: "Git Worktree, Stash & Bisect Cookbook: Parallel Branches, Safe WIP Switching & Fast Bug Hunting"
date: "2026-12-17"
lane: "12"
slug: "git-worktree-stash-bisect-cookbook"
author: "AllieCat Productions"
description: "Copy-paste Git cookbook for parallel worktrees, untracked-safe stash switching, automated bisect run, plus failure-mode fixes and a command reference."
tags: ["git", "worktree", "stash", "bisect", "cli", "version-control"]
draft: false
categories: ["CLI & Git Recipes"]
review_passes: 3
---

# Git Worktree, Stash & Bisect Cookbook: Parallel Branches, Safe WIP Switching & Fast Bug Hunting


Three tools, one workflow: keep several branches checked out at once with `git worktree`, park half-finished work with `git stash` without losing untracked files, and hunt bugs down a commit history with `git bisect run`. Everything below is drawn from the official Git manual pages at `https://git-scm.com/docs/git-worktree`, `https://git-scm.com/docs/git-stash`, and `https://git-scm.com/docs/git-bisect` (all accessed 2026-12-17). Documented Git behavior is labeled as such; anything else is called out as a practical convention, not a Git requirement.

## Quick Copy-Paste Summary / Deliverable

**1. Parallel branches (worktrees):**

```bash
# main stays checked out in the primary directory; the linked worktree takes its own branch
git worktree add -b hotfix/login ../app-hotfix main
# new branch for new work, created off main
git worktree add -b feature/dark-mode ../app-darkmode main
# review an old tag without touching your branches
git worktree add --detach ../app-review v2.3.1
# see everything at once
git worktree list
```

**2. Safe WIP switching (stash, untracked-safe, named):**

```bash
# stash tracked AND untracked files with a name
git stash push -u -m "wip: dark-mode before hotfix"
git checkout main
# ... do the hotfix ...
git checkout feature/dark-mode
git stash list                 # e.g. stash@{0}: On feature/dark-mode: wip: dark-mode before hotfix (observed on git 2.54.0; format can vary)
git stash pop                  # re-apply newest stash and drop it
```

**3. Automated bug hunt (bisect):**

```bash
git bisect start
git bisect bad                 # current HEAD is broken
git bisect good v2.3.1         # this tag worked
git bisect run ./test.sh       # script decides good/bad per commit
git bisect reset               # return to your original branch when done
```

## Exact Configuration / Step-by-Step Walkthrough

### 1. `git worktree` -- parallel branches from one repository

Documented behavior: `git worktree add <path> [<commit-ish>]` appends a worktree to the working tree, and all linked worktrees share the same underlying repository (same objects and refs), while each worktree carries its own HEAD and index.

- `git worktree add -b <new-branch> <path> [<commit-ish>]` creates a new branch at `<commit-ish>` and checks it out in the new worktree.
- `git worktree add --detach <path> [<commit-ish>]` checks out `<commit-ish>` without creating a branch -- ideal for reviewing tags or old releases.
- `git worktree list` shows all worktrees with their HEAD commits and branches; `git worktree list --porcelain` gives the same in a machine-readable form.
- `git worktree remove <worktree>` removes a worktree, refusing an unclean worktree unless `-f` is used; `git worktree move <worktree> <new-path>` relocates it; `git worktree prune` removes bookkeeping for worktree directories that no longer exist.
- `git worktree lock <worktree>` marks a worktree so it can be skipped by automatic operations like `prune`, and `git worktree unlock` releases it.

The same-branch rule, straight from the docs: by default, `add` refuses to create a new worktree when the `<commit-ish>` is a branch name already checked out by another worktree (or when `<path>` is assigned to a worktree whose directory was deleted manually). The documented override is `-f` / `--force`.

Practical convention (not a Git requirement): keep worktrees in sibling directories next to your main checkout -- `../app-hotfix`, `../app-darkmode`, `../app-review` -- so shell prompts and IDEs treat each one as its own project folder.

### 2. `git stash` -- safe WIP switching

Documented behavior: `git stash push` saves your local changes and reverts the working tree to match HEAD.

- `git stash push -m "message"` names the stash so `git stash list` stays readable.
- Legacy note: `git stash save` is deprecated in favour of `git stash push`; it differs only in that it cannot take a pathspec -- all non-option arguments are concatenated to form the stash message.
- `git stash push -u` (or `--include-untracked`) also stashes untracked files; `-a` (`--all`) stashes everything, including ignored files.
- `git stash push -- <pathspec>...` stashes only the given paths.
- `git stash apply [<stash>]` re-applies a stashed state but, per the docs, is "Like pop, but do not remove the state from the stash list."
- `git stash pop` applies and drops in one step. The docs are explicit about the conflict case: "Applying the state can fail with conflicts; in this case, it is not removed from the stash list. You need to resolve the conflicts by hand and call git stash drop manually afterwards."
- `git stash drop [<stash>]` removes one entry; `git stash clear` empties the whole list.

Practical convention (not a Git requirement): always name your stashes with `-m` once you keep more than one, because `stash@{0}`, `stash@{1}` numbering shifts every time you push or drop -- and always reach for `-u` first, since plain `git stash push` silently ignores untracked files.

### 3. `git bisect` -- fast bug hunting

Documented behavior: `git bisect start` begins a binary search; `git bisect bad` marks the current commit as broken and `git bisect good` marks a known-good commit. Git then checks out the midpoint, and you repeat `good`/`bad` until the first bad commit is found.

`git bisect run <cmd>` automates that loop. From the docs: the command should "exit with code 0 if the current source code is good/old, and exit with a code between 1 and 127 (inclusive), except 125, if the current source code is bad/new. Any other exit code will abort the bisect process." The special exit code 125 marks a version that should be skipped -- for example a merge commit that cannot be tested directly.

- `git bisect reset` ends the search and returns your working tree to the original branch/commit; without it you are left on the last bisected commit in a detached HEAD state.
- `git bisect log` prints the recorded good/bad decisions; `git bisect replay <logfile>` re-runs them; `git bisect visualize` shows the remaining search space.

Practical convention (not a Git requirement): write `test.sh` so it exits 0 when the bug is absent and non-zero when present, and make it fast -- bisect runs it on every midpoint commit:

```bash
#!/bin/sh
# exit 0 = good, 1 = bad; run with: git bisect run ./test.sh
./run-app-smoke-test.sh || exit 1
```

## Command Reference Table

| Command | Documented behavior (git-scm.com, accessed 2026-12-17) |
|---|---|
| `git worktree add <path> [<commit-ish>]` | Appends a worktree; `-b` creates a branch, `--detach` skips branch creation |
| `git worktree add -f ...` | Overrides the same-branch / stale-path refusal |
| `git worktree list [--porcelain]` | Lists all worktrees with HEAD commit and branch |
| `git worktree remove [-f] <worktree>` | Removes a worktree; refuses an unclean worktree unless `-f` is used |
| `git worktree move <worktree> <new-path>` | Relocates a worktree directory |
| `git worktree prune` | Cleans bookkeeping for worktree dirs that no longer exist |
| `git worktree lock/unlock <worktree>` | Mark/unmark a worktree against automatic operations |
| `git stash push [-m <msg>] [-u] [-a] [-- <pathspec>]` | Saves local changes; `-u` includes untracked files |
| `git stash list` | Shows the stash stack (`stash@{0}` is newest) |
| `git stash apply [<stash>]` | Re-applies without removing the stash entry |
| `git stash pop [<stash>]` | Applies then drops; on conflict the entry is kept |
| `git stash drop [<stash>]` / `git stash clear` | Remove one entry / empty the list |
| `git bisect start [<bad>] [<good>...]` | Begins the binary search |
| `git bisect bad` / `git bisect good` | Marks the current commit broken / working |
| `git bisect run <cmd>` | Automates good/bad marking via exit codes: 0 = good, 125 = skip, 1-127 except 125 = bad; any other exit code aborts the run |
| `git bisect reset [<commit>]` | Ends the search and restores the original state |
| `git bisect log` / `git bisect replay <logfile>` | Show / re-run recorded decisions |

## Common Failure Modes & Practical Fixes

| Failure mode | Practical fix | Source |
|---|---|---|
| `git worktree add` refuses: branch already checked out by another worktree, or `<path>` was deleted manually | Use a different branch for the new worktree, or pass `-f` / `--force` as documented; run `git worktree prune` first if the old path is stale | Git worktree manual; This guide |
| `git stash pop` hits a conflict and you are not sure what happened to the stash | The docs state the entry is NOT removed on conflict -- resolve the conflicts by hand, then call `git stash drop` manually; nothing is lost | Git stash manual; This guide |
| Untracked files stayed behind after `git stash push` and got left in the wrong branch | Use `git stash push -u` (or `--include-untracked`); plain push ignores untracked files by design | Git stash manual; This guide |
| Still on a detached HEAD after `git bisect` finished | Run `git bisect reset` to return to the original branch; the docs' own example ends the session this way | Git bisect manual; This guide |
| `git bisect run` aborts instantly with a cryptic error | Check your script's exit codes: 0 = good, 125 = skip, 1-127 except 125 = bad; any other exit code aborts the process | Git bisect manual; This guide |
| Stash numbering `stash@{N}` keeps shifting and you applied the wrong one | Name every stash with `-m` and re-check `git stash list` before applying; use `git stash apply` (keeps the entry) when unsure | This guide |

## Sources

- `https://git-scm.com/docs/git-worktree` -- accessed 2026-12-17
- `https://git-scm.com/docs/git-stash` -- accessed 2026-12-17
- `https://git-scm.com/docs/git-bisect` -- accessed 2026-12-17

*Published by AllieCat Productions (online digital publishing & tools).*
