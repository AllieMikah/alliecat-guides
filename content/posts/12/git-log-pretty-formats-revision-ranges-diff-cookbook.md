---
title: "Git Log Pretty Formats, Revision Ranges & Diff Options Cookbook"
date: "2026-12-17"
lane: "12"
slug: "git-log-pretty-formats-revision-ranges-diff-cookbook"
author: "AllieCat Productions"
description: "Master Git revision ranges, pretty formats, and diff inspection: two-dot vs three-dot syntax, parent selectors, reflog specifiers, and live recipes."
tags: ["git", "cli", "diff", "log", "revision-range", "cookbook"]
draft: false
categories: ["CLI & Git Recipes"]
review_passes: 3
---

# Git Log Pretty Formats, Revision Ranges & Diff Options Cookbook

Git gives you three levers over history: revision ranges decide which commits you see, pretty formats decide how each entry renders, and diff options decide what the changes look like. This cookbook covers all three, with every rule quoted from the official `git/git` master documentation and every example re-checked in a live scratch repo.

## Revision ranges: what the dots mean

History-traversing commands work on sets of commits. From the official revisions documentation:

> History traversing commands such as `git log` operate on a set of commits, not just a single commit.

The two-dot notation is an exclusion:

> When you have two commits 'r1' and 'r2' (named according to the syntax explained in SPECIFYING REVISIONS above), you can ask for commits that are reachable from r2 excluding those that are reachable from r1 by '^r1 r2' and it can be written as 'r1..r2'.

The three-dot notation is a symmetric difference:

> A similar notation 'r1...r2' is called symmetric difference of 'r1' and 'r2' and is defined as 'r1 r2 --not $(git merge-base --all r1 r2)'. It is the set of commits that are reachable from either one of 'r1' (left side) or 'r2' (right side) but not from both.

One escape hatch is documented for both:

> In these two shorthand notations, you can omit one end and let it default to HEAD.

### The dots flip jobs inside git diff

The diff man page opens with the full list of what it can compare:

> Show changes between the working tree and the index or a tree, changes between the index and a tree, changes between two trees, changes resulting from a merge, changes between two blob objects, or changes between two files on disk.

Its EXAMPLES section spells out the common spellings:

> Show changes on the `topic` branch since it branched off `main`: `git diff --merge-base main topic`
>
> Show changes between the `topic` branch and the `main` branch: `git diff main topic`

The two dot spellings, side by side:

| Syntax | git log | git diff |
|---|---|---|
| `A..B` | commits reachable from B, excluding those reachable from A | endpoint comparison between A and B (same as `git diff A B`) |
| `A...B` | symmetric difference: reachable from either side, but not both | merge base of A and B, compared against B |

Live check in a scratch repo with main at `A -> B -> D` and topic branched from `A` at `A -> C -> E`. The recipe at the end tags every commit, so `A` through `E` resolve as tags; short hashes vary per repo, and the `D...E` commit order reflects a same-second timestamp tie that can reorder across runs:

```text
$ git log --oneline D..E
b848796 E
867ced3 C
$ git log --oneline D...E
25310ae D
b848796 E
86b6e1e B
867ced3 C
$ git diff D E --name-only
b.txt
c.txt
d.txt
e.txt
$ git diff D...E --name-only
c.txt
e.txt
$ git merge-base D E
2810c6e52f0951d984e6e6780f6b673109b6cfa0
```

Note the flip: `D..E` and `D E` produce identical endpoint diffs (checked live: both list b.txt, c.txt, d.txt, e.txt), while `D...E` matches the merge-base form `git diff $(git merge-base D E) E` exactly (both list only c.txt and e.txt). Practical convention: reach for `A..B` in `git log` when you want "what landed on B but not on A", and `A...B` in `git diff` when you want "what this branch added since it forked".

## Parent selectors: ^n versus ~n

The caret selects parents, the tilde walks generations. From the revisions documentation:

> A suffix '^' to a revision parameter means the first parent of that commit object. '^<n>' means the <n>th parent (i.e. '<rev>^' is equivalent to '<rev>^1'). As a special rule, '<rev>^0' means the commit itself and is used when '<rev>' is the object name of a tag object that refers to a commit object.

> A suffix '~' to a revision parameter means the first parent of that commit object. A suffix '~<n>' to a revision parameter means the commit object that is the <n>th generation ancestor of the named commit object, following only the first parents. I.e. '<rev>~3' is equivalent to '<rev>^^^' which is equivalent to '<rev>^1^1^1'.

Live check on a merge commit `M1` whose parents are `D` (first) and `E` (second):

```text
$ git rev-parse --short HEAD^
25310ae          (tag D, the first parent)
$ git rev-parse --short HEAD^2
b848796          (tag E, the second parent)
$ git rev-parse --short HEAD~1
25310ae          (tag D)
$ git rev-parse --short HEAD~2
86b6e1e          (tag B)
$ git rev-parse --short HEAD~3
2810c6e          (tag A)
```

The caret branches on merges; the tilde keeps walking the first-parent chain straight back.

## Reflog specifiers: @{u} and @{n}

From the revisions documentation, the upstream specifier:

> A branch B may be set up to build on top of a branch X (configured with `branch.<name>.merge`) at a remote R (configured with `branch.<name>.remote`). B@{u} refers to the remote-tracking branch for the branch X taken from remote R, typically found at `refs/remotes/R/X`.

The reflog ordinal:

> You can use the '@' construct with an empty ref part to get at a reflog entry of the current branch. For example, if you are on branch 'blabla' then '@{1}' means the same as 'blabla@{1}'.

And the prior-checkout form:

> The construct '@{-<n>}' means the <n>th branch/commit checked out before the current one.

Live check: after two `git reset --hard` moves, the reflog reads (commit hashes vary per repo):

```text
$ git log -g --oneline
3197c15 HEAD@{0}: reset: moving to 3197c15
86b6e1e HEAD@{1}: reset: moving to HEAD~2
3197c15 HEAD@{2}: merge topic: Merge made by the 'ort' strategy.
```

Read the ordinals as a stack of that ref's own history: `@{0}` is the current value of the ref, `@{1}` is the value one step back, and `@{n}` is the n-th prior value. For `HEAD`, the entries are HEAD's own reflog records -- resets, checkouts, commits, and merges, newest first -- so `HEAD@{2}` above is the merge commit. Do not confuse `@{n}` with `@{-n}`: `@{-n}` walks the checkout history instead, so `@{-1}` names the branch or commit checked out immediately before the current one (checked live: from `main` it resolved to the tip of `topic`).

`@{0}`, `@{1}`, and `@{2}` all resolve (checked live), and after `git push -u origin main`, `@{u}` resolves to the remote-tracking branch `origin/main`. Practical convention: `git reset --hard @{u}` snaps your branch back to exactly what the remote tracks -- only do that when you actually want to discard local commits.

## Pretty formats: format: versus tformat:

The `--pretty` option, from the official options documentation:

> Pretty-print the contents of the commit logs in a given format, where `'<format>'` can be one of `oneline`, `short`, `medium`, `full`, `fuller`, `reference`, `email`, `raw`, `format:<string>` and `tformat:<string>`.

> When `=<format>` part is omitted, it defaults to `medium`.

The shorthand forms:

> `--oneline`: This is a shorthand for `--pretty=oneline --abbrev-commit` used together.

### Core placeholders

| Placeholder | Expands to |
|---|---|
| `%H` | commit hash |
| `%h` | abbreviated commit hash |
| `%an` | author name |
| `%ae` | author email |
| `%ad` | author date (format respects --date= option) |
| `%as` | author date, short format (`YYYY-MM-DD`) |
| `%s` | subject |
| `%d` | ref names, like the --decorate option of git-log(1) |
| `%P` | parent hashes |
| `%C(<spec>)` | color specification, as described under Values in the "CONFIGURATION FILE" section of git-config(1) |

Color handling is documented too: `%Cred` switches to red, `%Cgreen` to green, `%Cblue` to blue, `%Creset` resets, and:

> `auto` alone (i.e. `%C(auto)`) will turn on auto coloring on the next placeholders until the color is switched again.

### Built-in formats

Six commonly used built-in formats ship with Git (the full list also includes email and raw):

| Format | Layout |
|---|---|
| `oneline` | `<hash> <title-line>` -- "This is designed to be as compact as possible." |
| `short` | commit, Author, then the title line |
| `medium` | commit, Author, Date, title line, then the full commit message |
| `full` | medium plus the Commit line |
| `fuller` | commit, Author, AuthorDate, Commit, CommitDate, title line, full message |
| `reference` | `<abbrev-hash> (<title-line>, <short-author-date>)` |

The reference format is documented as:

> This format is used to refer to another commit in a commit message and is the same as `--pretty='format:%C(auto)%h (%s, %ad)'`. By default, the date is formatted with `--date=short` unless another `--date` option is explicitly specified.

### format: versus tformat:

The difference is terminator semantics versus separator semantics:

> The `tformat:` format works exactly like `format:`, except that it provides "terminator" semantics instead of "separator" semantics. In other words, each commit has the message terminator character (usually a newline) appended, rather than a separator placed between entries. This means that the final entry of a single-line format will be properly terminated with a new line, just as the "oneline" format does.

Live byte check over three commits: `format:%h` output ends with the last character of the final hash (no trailing newline), while `tformat:%h` output ends with a newline (byte 10). Practical convention: use `tformat:` whenever you pipe output into another program line by line, and `format:` when you control the trailing bytes yourself.

### Combining graph, decorate, and oneline

The graph option:

> `--graph`: Draw a text-based graphical representation of the commit history on the left hand side of the output.

The decorate option:

> `--decorate[=(short|full|auto|no)]`: Print out the ref names of any commits that are shown.

Live output of `git log --graph --decorate --oneline` over the same scratch history (commit hashes vary per repo):

```text
*   3197c15 (HEAD -> main, origin/main) M1
|\
| * b848796 (tag: E, topic) E
| * 867ced3 (tag: C) C
* | 25310ae (tag: D) D
* | 86b6e1e (tag: B) B
|/
* 2810c6e (tag: A) A
```

## Diff: working tree, index, and commit-to-commit

The default form compares the working tree against the index:

> This form is to view the changes you made relative to the index (staging area for the next commit).

The `--cached` form compares the index against a commit:

> This form is to view the changes you staged for the next commit relative to the named `'<commit>'`. Typically you would want comparison with the latest commit, so if you do not give `'<commit>'`, it defaults to `HEAD`.

> `--staged` is a synonym of `--cached`.

The EXAMPLES section maps the common cases:

> Show unstaged changes: `git diff`
>
> Show staged changes: `git diff --staged` or `git diff --cached`
>
> Show all changes since the latest commit: `git diff HEAD`

The summary forms, from the official diff-options documentation:

> `--name-only`: Show only the name of each changed file in the post-image tree.

> `--name-status`: Show only the name(s) and status of each changed file. See the description of the `--diff-filter` option on what the status letters mean.

> `--stat`: Generate a diffstat. By default, as much space as necessary will be used for the filename part, and the rest for the graph part.

> `--word-diff`: By default, words are delimited by whitespace.

Live check after editing a tracked file and staging it:

```text
$ git diff --name-only
a.txt
$ git diff --stat
 a.txt | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
$ git diff --word-diff=porcelain
diff --git a/a.txt b/a.txt
index da0f8ed..d616f73 100644
--- a/a.txt
+++ b/a.txt
@@ -1 +1 @@
-a1
+a2
~
$ git add a.txt
$ git diff --cached --name-only
a.txt
$ git diff --staged --name-status
M       a.txt
```

## A complete live recipe

Everything above, reproduced end to end in one bash block:

```bash
git init -b main demo && cd demo
git config user.name 'Scratch'
git config user.email 'scratch@example.com'
echo a1 > a.txt && git add a.txt && git commit -qm A && git tag A
git branch topic
echo b1 > b.txt && git add b.txt && git commit -qm B && git tag B
echo d1 > d.txt && git add d.txt && git commit -qm D && git tag D
git checkout topic
echo c1 > c.txt && git add c.txt && git commit -qm C && git tag C
echo e1 > e.txt && git add e.txt && git commit -qm E && git tag E
git checkout main
git merge --no-ff topic -m M1

# log ranges: exclusion vs symmetric difference
git log --oneline D..E
git log --oneline D...E

# diff: endpoints vs merge-base
git diff D E --name-only
git diff D...E --name-only
git merge-base D E

# parents and generations (one revision per --short call: --short implies
# --verify, which requires exactly one parameter)
git rev-parse --short HEAD^
git rev-parse --short HEAD^2
git rev-parse --short HEAD~1
git rev-parse --short HEAD~2
git rev-parse --short HEAD~3

# pretty formats and graph
git log --graph --decorate --oneline
git log -3 --pretty=tformat:%h

# working tree vs index vs HEAD
echo a2 > a.txt
git diff --name-only
git diff --stat
git add a.txt
git diff --cached --name-only
git diff --staged --name-status
```

## Sources

- [git-log(1)](https://raw.githubusercontent.com/git/git/master/Documentation/git-log.adoc) (accessed 2026-12-17)
- [git-diff(1)](https://raw.githubusercontent.com/git/git/master/Documentation/git-diff.adoc) (accessed 2026-12-17)
- [SPECIFYING REVISIONS](https://raw.githubusercontent.com/git/git/master/Documentation/revisions.adoc) (accessed 2026-12-17)
- [PRETTY FORMATS](https://raw.githubusercontent.com/git/git/master/Documentation/pretty-formats.adoc) (accessed 2026-12-17)
- [rev-list-options](https://raw.githubusercontent.com/git/git/master/Documentation/rev-list-options.adoc) (accessed 2026-12-17)
- [pretty-options](https://raw.githubusercontent.com/git/git/master/Documentation/pretty-options.adoc) (accessed 2026-12-17)
- [diff-options](https://raw.githubusercontent.com/git/git/master/Documentation/diff-options.adoc) (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
