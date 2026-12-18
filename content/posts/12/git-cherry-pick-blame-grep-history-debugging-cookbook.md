---
title: "Git Cherry-Pick, Blame & Grep: A History Debugging Cookbook"
date: "2026-12-17"
lane: "12"
slug: "git-cherry-pick-blame-grep-history-debugging-cookbook"
author: "AllieCat Productions"
description: "Cherry-pick fixes, blame attribution, and grep-driven history triage: exact documented flags, failure modes, and copy-paste recipes, quoted from upstream."
tags: ["git", "cherry-pick", "blame", "grep", "debugging", "cli"]
draft: false
categories: ["CLI & Git Recipes"]
review_passes: 3
---

# Git Cherry-Pick, Blame & Grep: A History Debugging Cookbook

Three commands cover most "who broke this and can I pull the fix forward"
sessions: `git blame` tells you who last touched a line, `git grep` finds
where a pattern lives in any tree, and `git cherry-pick` moves a commit
where it needs to be. Everything below is quoted from the upstream Git
documentation (master branch, accessed 2026-12-17).

## Quick Copy-Paste History Triage Cookbook

```bash
# 1. ATTRIBUTION - who last touched these lines, and when did this string appear?
git blame -w -L 40,80 src/parser.py        # lines 40-80, whitespace churn ignored
git blame --ignore-revs-file .git-blame-ignore-revs src/parser.py
git log --oneline -S'blame_usage'          # git log pickaxe pairing: commits where the string changed (NOT git blame -S <revs-file>)

# 2. SEARCH - find the pattern in the current tree, or any old tag/tree
git grep -n 'MAX_RETRIES' -- src/          # line numbers, restricted to src/
git grep -n 'MAX_RETRIES' v2.3.1 -- src/   # same search at an old tag
git grep -l -E 'TODO|FIXME'                # file names only, extended regex
git grep -n -C 3 'panic!'                  # 3 lines of context around each hit

# 3. TRANSPLANT - bring a fix forward, or rework a messy cherry-pick
git cherry-pick -x a1b2c3d                 # apply it, record where it came from
git cherry-pick -m 1 e5f6a7b               # merge commit: side 1 is the mainline
git cherry-pick -n deadbeef                # stage the changes, commit later yourself
git cherry-pick --continue                 # after fixing conflicts
git cherry-pick --abort                    # bail out, back to where you started
```

## Walkthrough: a real history-debugging session

**Step 1 -- take bearings.** A regression appeared somewhere between two
releases. Do not start by reading commits top-to-bottom. Start with blame on
the suspect range and the pickaxe on the string involved:

```bash
git blame -w -L 120,160 src/cache.py       # -w matters: a mass reformat
                                           # otherwise eats your attribution
git log --oneline -S'evict_all' -- src/cache.py
```

`git log --oneline -S 'evict_all'` here is the practical `git log` pickaxe pairing -- it diffs commits for string changes -- distinct from `git blame -S <revs-file>`, which takes a revisions FILE (see the blame table below).

`git blame -w` ignores whitespace when comparing the parent's version and
the child's to find where the lines came from -- without it, a formatting
commit gets blamed for logic that predates it.

**Step 2 -- search across history.** The fix might already exist in another
branch or an older tree. `git grep` accepts revision and tree arguments, so
the same pattern search works at any point in history:

```bash
git grep -n 'evict_all' v2.3.1            # what did the old tree look like?
git grep -l -F 'evict_all(' -- '*.c'      # fixed-string form, C files only
```

**Step 3 -- transplant.** You found the fix in commit `9f34c2a` on a side
branch. Cherry-pick it with `-x` so the new commit records its origin:

```bash
git cherry-pick -x 9f34c2a
```

If `9f34c2a` is itself a merge commit, you must say which side is the
mainline (`-m <parent-number>`, starting from 1), or Git will not know
which side of the merge to keep. Resolve conflicts, then `--continue`;
`--skip` drops the offending commit and `--quit` ends the whole sequencer
session without committing anything further.

## Flags Reference Table

### git cherry-pick

| Flag | Documented behavior (upstream) |
|---|---|
| `-x` | Appends a line saying "(cherry picked from commit ...)" to the original commit message "in order to indicate which commit this change was cherry-picked from." Done only for cherry picks without conflicts. |
| `-n` / `--no-commit` | "This flag applies the changes necessary to cherry-pick each named commit to your working tree and the index, without making any commit." Your index does not have to match HEAD. |
| `-m <parent-number>` (`--mainline`) | Selects the mainline parent (numbering starts from 1). Needed because "usually you cannot cherry-pick a merge because you do not know which side of the merge should be considered the mainline." |
| `--continue` / `--skip` / `--abort` / `--quit` | Sequencer control set, listed in the synopsis: `git cherry-pick (--continue \| --skip \| --abort \| --quit)`. Example in the docs: `git cherry-pick --abort` after a conflict. |
| `<commit>...` | "Commits to cherry-pick." Ranges work: the docs use `maint master..next` as their example. Full range semantics (`A..B` = reachable from B but not from A) are documented in gitrevisions(7). |

### git blame

| Flag | Documented behavior (upstream) |
|---|---|
| `-L <start>,<end>` | "Annotate only the line range given by `<start>,<end>`" (or `-L :<funcname>` by function regex). May be specified multiple times; overlapping ranges allowed; `<start>`/`<end>` individually optional. |
| `-w` | "Ignore whitespace when comparing the parent's version and the child's to find where the lines came from." |
| `-M[<num>]` | "Detect moved or copied lines within a file." |
| `-C[<num>]` | "In addition to `-M`, detect lines moved or copied from other files that were modified in the same commit." Given twice, also looks for copies from other commits. |
| `--ignore-rev <rev>` | "Ignore changes made by the revision when assigning blame, as if the change never happened." Lines from ignored commits get blamed on the previous commit that changed that line or nearby lines. May be repeated. |
| `--ignore-revs-file <file>` | Ignores revisions listed in a file (same format as an `fsck.skipList`); processed after the default `.git-blame-ignore-revs` at the repo root. |
| `-S <revs-file>` | "Use revisions from `<revs-file>` instead of calling git-rev-list" -- it takes a revisions FILE, not a search string. |
| `--score-debug` | Prints the movement score for `-M`/`-C` detection: number of alphanumeric characters detected as moved. |

Version caveat (practical inference, not a documented minimum version): `-M[<num>]`/`-C[<num>]` carry a numeric argument in the current master docs, with no minimum-version note in the quoted files; on an older client the bare `-M`/`-C` forms are the safe default -- verify locally before depending on `-M <num>`.

### git grep

| Flag | Documented behavior (upstream) |
|---|---|
| `-n` / `--line-number` | "Prefix the line number to matching lines." |
| `-i` / `--ignore-case` | "Ignore case differences between the patterns and the files." |
| `-F` / `--fixed-strings` | "Use fixed strings for patterns (don't interpret pattern as a regex)." |
| `-E` / `--extended-regexp` | "Use POSIX extended/basic regexp for patterns. Default is to use basic regexp." |
| `-P` / `--perl-regexp` | "Use Perl-compatible regular expressions for patterns." |
| `-l` / `--files-with-matches` | "Instead of showing every matched line, show only the names of files that contain (or do not contain) matches." |
| `-C <num>` / `-A <num>` / `-B <num>` | Show `<num>` leading+trailing / trailing / leading context lines, with `--` separators between contiguous match groups. |
| `<tree>...` arguments | The synopsis accepts tree objects before `--`, so you can search any revision or tree, not just the working tree. |
| `-- <pathspec>...` | Restrict the search to pathspecs (the `--` separates pattern arguments from paths). |
| `--untracked` | "In addition to searching in the tracked files in the working tree, search also in untracked files." |
| `--no-index` | "Search files in the current directory that is not managed by Git, or by ignoring that the current directory is managed by Git." Similar to `grep -r`, but with pathspec patterns. |

## Common Failure Modes

| Symptom | Cause | Fix (documented) |
|---|---|---|
| Cherry-pick of a merge fails or picks the wrong side | No mainline specified | `-m <parent-number>` (from 1); docs: "usually you cannot cherry-pick a merge" without it |
| Cherry-pick refuses to start | Dirty working tree | Docs: cherry-pick "requires your working tree to be clean (no modifications from the HEAD commit)" |
| `-x` line missing from the new commit | Conflict during the pick | "-x ... is done only for cherry picks without conflicts" |
| Blame blames a reformat commit for old logic | Whitespace-only churn | `-w`, or `--ignore-revs-file` for known mass-reformat commits |
| Blame loses track after a file reorganization | Lines moved between files | `-C` (and `-M` for moves within one file) |
| Grep misses your new files | Untracked files skipped by default | `--untracked` |
| Grep fails in a non-Git directory | Directory not managed by Git | `--no-index` |
| Blame shows nothing about deleted/replaced lines | Blame only reports surviving lines | Docs: use `git diff` or the pickaxe (`git log -S`) instead |

## Verbatim Quotes (load-bearing)

> "When recording the commit, append a line that says "(cherry picked from commit ...)" to the original commit message in order to indicate which commit this change was cherry-picked from. This is done only for cherry picks without conflicts." -- git-cherry-pick.adoc, `-x`

> "This flag applies the changes necessary to cherry-pick each named commit to your working tree and the index, without making any commit. In addition, when this option is used, your index does not have to match the HEAD commit." -- git-cherry-pick.adoc, `--no-commit`

> "Usually you cannot cherry-pick a merge because you do not know which side of the merge should be considered the mainline. This option specifies the parent number (starting from 1) of the mainline and allows cherry-pick to replay the change relative to the specified parent." -- git-cherry-pick.adoc, `--mainline`

> "When specified one or more times, `-L` restricts annotation to the requested lines." -- git-blame.adoc

> "Ignore whitespace when comparing the parent's version and the child's to find where the lines came from." -- git-blame.adoc, `-w`

> "Detect moved or copied lines within a file." -- blame-options.adoc, `-M`

> "In addition to `-M`, detect lines moved or copied from other files that were modified in the same commit." -- blame-options.adoc, `-C`

> "Ignore changes made by the revision when assigning blame, as if the change never happened." -- blame-options.adoc, `--ignore-rev`

> "Instead of showing every matched line, show only the names of files that contain (or do not contain) matches." -- git-grep.adoc, `-l`

> "In addition to searching in the tracked files in the working tree, search also in untracked files." -- git-grep.adoc, `--untracked`

## Sources

1. https://raw.githubusercontent.com/git/git/master/Documentation/git-cherry-pick.adoc (accessed 2026-12-17)
2. https://raw.githubusercontent.com/git/git/master/Documentation/git-blame.adoc (accessed 2026-12-17)
3. https://raw.githubusercontent.com/git/git/master/Documentation/blame-options.adoc (accessed 2026-12-17 -- the options file included by git-blame.adoc)
4. https://raw.githubusercontent.com/git/git/master/Documentation/git-grep.adoc (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
