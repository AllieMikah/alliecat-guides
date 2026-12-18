---
title: "Git Submodules, Hooks & .gitattributes: A Line-Ending and Workflow Cookbook"
date: "2026-12-18"
lane: "12"
slug: "git-submodules-hooks-gitattributes-line-endings-cookbook"
author: "AllieCat Productions"
description: "Submodules, hooks, and .gitattributes line endings: documented flags, precedence rules, failure modes, and copy-paste recipes, quoted from upstream."
tags: ["git", "submodules", "hooks", "gitattributes", "line-endings", "cli"]
draft: false
categories: ["CLI & Git Recipes"]
review_passes: 3
---

# Git Submodules, Hooks & .gitattributes: A Line-Ending and Workflow Cookbook

Three mechanisms keep a Git project honest: submodules mount one
repository inside another, `.gitattributes` decides how file contents
are stored and compared, and hooks run your own programs at the exact
moments Git is about to act. Everything below is quoted from the
upstream Git documentation (master branch, accessed 2026-12-18), and
the workflow snippets were exercised against a real Git client
(version 2.55.0.windows.3) in scratch repos -- your own hashes and
paths will differ, the documented behavior does not.

## Quick Copy-Paste Cookbook

```bash
# 1. SUBMODULES - mount another repo inside this one
git submodule add <URL> <path>          # records URL in .gitmodules, clones into <path>
git submodule status                    # SHA-1 per submodule, with -/+ /U prefixes
git clone --recurse-submodules <URL>    # clone a superproject WITH its submodules
git submodule update --init --recursive # init + checkout every (nested) submodule
git -C <path> checkout <new-version>    # move a submodule to a new version
git add <path> && git commit -m "update submodule to new version"
git submodule sync                      # re-sync URLs after upstream changes
git submodule foreach 'echo $sm_path `git rev-parse HEAD`'

# 2. LINE ENDINGS - one .gitattributes per repo root
#    *.txt      text            # normalize .txt on checkin/checkout
#    *.vcproj   text eol=crlf   # CRLF in the working directory
#    *.sh       text eol=lf     # LF in the working directory
#    *.jpg      -text           # never touch these
printf '* text=auto\n' > .gitattributes
git add --renormalize .                # normalize already-tracked files
git status                             # show what will be normalized
git commit -m "Introduce end-of-line normalization"

# 3. HOOKS - run your programs at Git decision points
git config core.hooksPath .githooks    # move hooks out of .git/hooks
# .githooks/pre-commit  (must have the executable bit set)
#   #!/bin/sh
#   exit 1                             # non-zero exit aborts the commit
git commit --no-verify                 # bypass pre-commit/commit-msg/etc.
```

## Walkthrough: the submodule lifecycle

**Step 1 -- add.** From inside the superproject:

```bash
git submodule add <URL> <path>
```

Upstream wording: "Add the given repository as a submodule at the
given path to the changeset to be committed next to the current
project: the current project is termed the "superproject"." The URL is
recorded into `.gitmodules` "for use by subsequent users cloning the
superproject." A relative URL like `../foo.git` is resolved against the
superproject's default remote -- and the docs warn you must write
`../foo.git`, not `./foo.git`, "as one might expect when following the
rules for relative URLs - because the evaluation of relative URLs in Git
is identical to that of relative directories."

A live check produced exactly this file:

```ini
[submodule "lib"]
	path = lib
	url = ../subwork
```

The superproject now tracks the submodule via a `gitlink` entry -- the
docs: "The `gitlink` entry contains the object name of the commit that
the superproject expects the submodule's working directory to be at."

**Step 2 -- move to a new version.** Submodules are pinned to a commit,
not a branch. Upstream workflow:

```bash
git -C <path> checkout <new-version>
git add <path>
git commit -m "update submodule to new version"
```

**Step 3 -- clone it elsewhere.** "When cloning or pulling a repository
containing submodules the submodules will not be checked out by
default; you can instruct `clone` to recurse into submodules." A live
`git clone --recurse-submodules` printed:

```text
Submodule 'lib' (<url>) registered for path 'lib'
Cloning into 'clone/lib'...
Submodule path 'lib': checked out '<sha>'
```

To make recursion the default for the commands that support it:
`git config --global submodule.recurse true` -- but note "Unlike most
other commands below, clone still needs its own recurse flag."

**Step 4 -- read status prefixes.** `git submodule status` prints the
SHA-1 of the currently checked out commit for each submodule, with
prefixes: `-` if the submodule is not initialized, `+` if the checked
out commit does not match the SHA-1 in the index of the containing
repository, and `U` if the submodule has merge conflicts. A live
deinit/update round trip confirmed it: after `git submodule deinit lib`
the status line read `-<sha> lib`, and after `git submodule update --init lib`
the prefix disappeared.

**Step 5 -- fix URLs after upstream moves.** `git submodule sync`
"Synchronize submodules' remote URL configuration setting to the value
specified in `.gitmodules`." The live run printed `Synchronizing
submodule url for 'lib'`.

**Step 6 -- fan out across all submodules.** `git submodule foreach`
"Evaluate an arbitrary shell `<command>` in each checked out
submodule," with the variables `$name`, `$sm_path`, `$displaypath`,
`$sha1` and `$toplevel` available. A non-zero return from the command in
any submodule causes the processing to terminate -- append `||:` to the
end of the command if you want to override that.

## .gitattributes: line endings, diff, binary, merge

A `.gitattributes` file "is a simple text file that gives `attributes`
to pathnames." Each line is a pattern followed by an attribute list; an
attribute can be set, unset (prefixed with `-`), given a string value,
or left unspecified. An exclamation point `!` prefix overrides a
setting from a lower-precedence file. Precedence, highest first:
`$GIT_DIR/info/attributes`, then `.gitattributes` in the same directory
as the path, walking up toward the work tree root.

### The text/eol/crlf/auto matrix

- `text` set: "enables end-of-line conversion on checkin and checkout" --
  line endings are normalized to LF in the index every time the file is
  checked in.
- `text` unset: "tells Git not to attempt any end-of-line conversion upon checkin or checkout."
- `text=auto`: "Git decides by itself whether the file is text or
  binary. If it is text and the file was not already in Git with CRLF
  endings, line endings are converted on checkin and checkout as described above."
- `text` unspecified: "Git uses the `core.autocrlf` configuration
  variable to determine if the file should be converted."
- `eol=crlf` / `eol=lf`: "marks a path to use a specific line-ending
  style in the working tree when it is checked out. It has effect only
  if `text` or `text=auto` is set (see above), but specifying `eol`
  automatically sets `text` if `text` was left unspecified." When
  `eol` is unspecified, working-tree endings come from `core.autocrlf`
  or `core.eol`; "If `text` is set but neither of those variables is,
  the default is `eol=crlf` on Windows and `eol=lf` on all other
  platforms."
- Legacy compatibility: `crlf` is interpreted as `text`, `-crlf` as
  `-text`, and `crlf=input` as `eol=lf`.

The docs' own fine-grained example:

```ini
*               text=auto
*.txt		text
*.vcproj	text eol=crlf
*.sh		text eol=lf
*.jpg		-text
```

A live check on git 2.55.0.windows.3 confirmed the mechanics: with
`a.txt text eol=lf` and `b.txt text eol=crlf` (both authored with the
other platform's endings), `git ls-files --eol` reported `i/lf w/lf`
for a.txt and `i/lf w/crlf` for b.txt -- zero CR bytes in the
eol=lf working file, two CR bytes in the eol=crlf working file. The
renormalize workflow (`git add --renormalize .`) rewrites already-tracked
files into the normalized form; untracked files are not touched by it.

If you want CRLF in the working directory "regardless of the repository
you are working with," the docs say to set `core.autocrlf = true`
without using any attributes. If you want to force normalization for
every contributor, set `* text=auto`.

Pick your EOL strategy: per-path `text` plus `eol` pinning when one
repository must behave identically on every platform, `* text=auto`
when every contributor's text files should normalize, and
`core.autocrlf` as the personal default that follows you across
repositories.

### diff, binary marking, and textconv

The `diff` attribute "affects how Git generates diffs for particular
files":

- Set: the path "is treated as text, even when they contain byte values
  that normally never appear in text files, such as NUL."
- Unset: generates `Binary files differ` (or a binary patch, if binary
  patches are enabled).
- Unspecified: contents are inspected; text-looking files smaller than
  `core.bigFileThreshold` are treated as text.
- String value: the named diff driver is used; driver options live in
  the `diff.foo` section of the config file (for example
  `textconv = ps2ascii`).

The docs' "Marking files as binary" section gives the simplest form as
`*.ps -diff`, and warns: "You cannot specify both `-diff` and
`diff=ps` attributes. The solution is to use the `diff.*.binary`
config option" -- which lets you pair `textconv` with binary treatment.
You can also pin the diff algorithm per path (`*.json diff=<name>`,
then `diff.<name>.algorithm` set to `myers`, `patience`, `minimal`, or
`histogram`).

### merge attributes and built-in drivers

The `merge` attribute "affects how three versions of a file are merged
when a file-level merge is necessary during `git merge`, and other
commands such as `git revert` and `git cherry-pick`":

- Set: built-in 3-way merge driver, "similar to 'merge' command of
  `RCS` suite. This is suitable for ordinary text files."
- Unset: "Take the version from the current branch as the tentative
  merge result, and declare that the merge has conflicts. This is
  suitable for binary files that do not have a well-defined merge
  semantics."
- Unspecified: same as set, unless `merge.default` names another driver.
- String value: the named custom driver.

Built-in drivers you can request by name: `text` (usual 3-way merge,
conflict markers `<<<<<<<`, `=======`, `>>>>>>>`), `binary` (keep your
branch version in the work tree, leave the path conflicted), and
`union` (take lines from both versions instead of leaving conflict
markers -- "This tends to leave the added lines in the resulting file
in random order"; the docs say do not use it if you do not understand
the implications).

A custom merge driver is defined in the config file:

```ini
[merge "filfre"]
	name = feel-free merge driver
	driver = filfre %O %A %B %L %P
	recursive = binary
```

`%O` is the common ancestor, `%A` the current version, `%B` the other
branch, `%L` the conflict marker size, `%P` the pathname of the merged
result. The driver "is expected to leave the result of the merge in the
file named with `%A` by overwriting it, and exit with zero status if it
managed to merge them cleanly, or non-zero if there were conflicts."
A crash (exit status higher than 128) counts as a failure, not a
conflict.

## Hooks: your programs at Git decision points

"Hooks are programs you can place in a hooks directory to trigger
actions at certain points in git's execution. Hooks that don't have
the executable bit set are ignored." The default hooks directory is
`$GIT_DIR/hooks`, "but that can be changed via the `core.hooksPath` configuration variable (see git-config(1))." Before Git invokes a hook, it changes its
working directory to `$GIT_DIR` in a bare repository or the root of the
working tree in a non-bare one -- push-time hooks (`pre-receive`,
`update`, `post-receive`, `post-update`, `push-to-checkout`) always run
in `$GIT_DIR`. `GIT_DIR`, `GIT_WORK_TREE` and friends are exported, so
a hook working in a foreign repo should clear them first
(`unset $(git rev-parse --local-env-vars)`).

The exit-code gating rule repeats across the set: a non-zero exit aborts
the operation. `git init` may copy the default template hooks into a new
repository.

### pre-commit

Invoked by `git commit`, "and can be bypassed with the `--no-verify`
option. It takes no parameters, and is invoked before obtaining the
proposed commit log message and making a commit. Exiting with a
non-zero status from this script causes the `git commit` command to
abort before creating a commit." The default pre-commit hook "prevents
the introduction of non-ASCII filenames and lines with trailing
whitespace"; that check is off when `hooks.allownonascii` is `true`.
All `git commit` hooks run with `GIT_EDITOR=:` when no editor will be
shown.

### commit-msg

Invoked by `git commit` and `git merge`, bypassable with `--no-verify`.
"It takes a single parameter, the name of the file that holds the
proposed commit log message. Exiting with a non-zero status causes the
command to abort." The hook may edit the message file in place. The
default hook "detects duplicate `Signed-off-by` trailers, and aborts the
commit if one is found." (`prepare-commit-msg` runs earlier -- after the
default message is prepared, before the editor starts -- and is NOT
suppressed by `--no-verify`.)

### pre-push

"This hook is called by git-push(1) and can be used to prevent a push from taking place." It receives two parameters (remote name and location) and then
reads lines of the form `<local-ref> SP <local-object-name> SP
<remote-ref> SP <remote-object-name> LF` on standard input -- for
example `refs/heads/master 67890 refs/heads/foreign 12345`. A ref to be
deleted arrives as `(delete)` with an all-zeroes object name. "If this
hook exits with a non-zero status, `git push` will abort without pushing
anything. Information about why the push is rejected may be sent to the
user by writing to standard error."

### Live gate check

With `core.hooksPath` pointed at a custom directory containing a
`pre-commit` script that exits 1, a real `git commit` aborted with exit
code 1; the same commit with `--no-verify` succeeded with exit code 0;
and a `commit-msg` script exiting 1 aborted the commit again. That is
the documented gating behavior, reproduced.

## Flags Reference Table

### git submodule add / update / status

| Item | Documented behavior (upstream) |
|---|---|
| `add [<options>] [--] <repository> [<path>]` | Adds the repo as a submodule at `<path>`; URL recorded in `.gitmodules`. Without `<path>`, the canonical part of the source repo name is used. If `<path>` already exists as a valid Git repo, "it is staged for commit without cloning." |
| `-b<branch>` / `--branch=<branch>` | Branch recorded as `submodule.<name>.branch` for `update --remote`; special value `.` means "the same name as the current branch in the current repository." Defaults to the remote `HEAD`. |
| `--name=<name>` | Sets the submodule's logical name instead of defaulting to its path. |
| `--depth=<depth>` | "Create a 'shallow' clone with a history truncated to the `<depth>` revisions." |
| `--reference=<repository>` | Passes a local repo as a reference when cloning (docs say read the git-clone note first). |
| `status` prefixes | `-` not initialized, `+` checked-out commit differs from the index, `U` merge conflicts. `--cached` prints the SHA-1 recorded in the superproject instead. |
| `update --init` | "Initialize all submodules for which `git submodule init` has not been called so far before updating." |
| `update --recursive` | "If `--recursive` is specified, this command will recurse into the registered submodules, and update any nested submodules within." |
| `update --remote` | Uses the submodule's remote-tracking branch instead of the recorded SHA-1; fetches before calculating the SHA-1 unless `--no-fetch`. |
| `update` procedures | `checkout` (default; detached HEAD), `rebase`, `merge`, `!<custom-command>`, `none`. Command line option takes precedence over `submodule.<name>.update`. |
| `sync` | Syncs remote URL config to `.gitmodules`; only affects submodules that already have a URL entry in `.git/config`. |
| `foreach` | Runs a shell command in each checked out submodule with `$name`, `$sm_path`, `$displaypath`, `$sha1`, `$toplevel`. Non-zero return terminates processing unless `||:` is appended. |
| `deinit` | Removes the `submodule.$name` section from `.git/config` together with the work tree; later `update`/`foreach`/`sync` skip it until re-initialized. Run without a pathspec, "it errors out, instead of deinit-ing everything, to prevent mistakes." |

### gitattributes line-ending attributes

| Attribute | Documented behavior (upstream) |
|---|---|
| `text` (set/unset) | Set enables LF normalization in the index on checkin and configurable conversion on checkout; unset disables conversion entirely. |
| `text=auto` | Git decides text vs binary per file; conversion happens if the file was not already in Git with CRLF endings. |
| `eol=crlf` / `eol=lf` | Working-tree ending style on checkout; effective only with `text`/`text=auto` (specifying `eol` sets `text` implicitly). |
| `crlf` (legacy) | Interpreted as `text`; `crlf=input` as `eol=lf`. |
| `diff` | Set forces text treatment (even with NUL bytes); unset yields `Binary files differ`; unspecified triggers content inspection against `core.bigFileThreshold`; string names a diff driver. |
| `merge` | Set uses the built-in 3-way driver; unset takes the current branch and declares conflicts; string names a custom driver; `merge.default` covers unspecified paths. |
| `!attribute` | Overrides a setting inherited from a lower-precedence attributes file. |

### hooks configuration

| Item | Documented behavior (upstream) |
|---|---|
| `core.hooksPath` | Relocates the hooks directory away from `$GIT_DIR/hooks`. |
| Executable bit | "Hooks that don't have the executable bit set are ignored." |
| Non-zero exit | Aborts the owning operation: `git commit` (pre-commit, commit-msg, prepare-commit-msg), `git merge` (pre-merge-commit), `git am` (applypatch-msg, pre-applypatch), `git push` (pre-push), `git send-pack` (pre-receive). |
| `--no-verify` | Bypasses pre-commit, commit-msg, pre-merge-commit -- but NOT prepare-commit-msg. |
| `GIT_EDITOR=:` | Set for `git commit` hooks when no editor will be shown. |
| `hooks.allownonascii` | `true` turns off the default pre-commit non-ASCII filename check. |

## Common Failure Modes

| Symptom | Cause | Fix (documented) |
|---|---|---|
| Fresh clone has empty submodule directories | Submodules are not checked out by default | `git clone --recurse-submodules`, or `git submodule update --init --recursive` |
| `git submodule add` fails on a name clash | Path-derived name already registered | `--force` generates a unique name by appending a number |
| Status shows `+` for a submodule | Checked-out commit differs from the index SHA-1 | Commit the gitlink update, or `git submodule update` to re-match the index |
| CRLF keeps reappearing cross-platform | No attribute pinning the style | Set `text` plus explicit `eol=crlf`/`eol=lf` per pattern |
| Renormalize seems to miss files | `git add --renormalize .` only rewrites tracked files | Add untracked files normally first, then renormalize |
| Hook never runs | Missing executable bit, or wrong hooks path | `chmod +x` the hook; check `core.hooksPath` |
| pre-commit passes but commit message is wrong | Different hook stage | `commit-msg` / `prepare-commit-msg` are separate stages with separate parameters |
| Merge of a binary file conflicts confusingly | Default 3-way driver on undefined semantics | Set `merge` unset (take current branch) or a custom driver |
| `-diff` and a diff driver both wanted | Attributes are mutually exclusive | Use the `diff.*.binary` config option instead |

## Key Rules from the Git Documentation

> "A submodule is a repository embedded inside another repository. The submodule has its own history; the repository it is embedded in is called a superproject." -- gitsubmodules.adoc, DESCRIPTION

> "The `gitlink` entry contains the object name of the commit that the superproject expects the submodule's working directory to be at." -- gitsubmodules.adoc, DESCRIPTION

> "When cloning or pulling a repository containing submodules the submodules will not be checked out by default; you can instruct `clone` to recurse into submodules. The `init` and `update` subcommands of `git submodule` will maintain submodules checked out and at an appropriate revision in your working tree." -- gitsubmodules.adoc, Implementation details

> "Add the given repository as a submodule at the given path to the changeset to be committed next to the current project: the current project is termed the "superproject"." -- git-submodule.adoc, `add`

> "Each SHA-1 will possibly be prefixed with `-` if the submodule is not initialized, `+` if the currently checked out submodule commit does not match the SHA-1 found in the index of the containing repository and `U` if the submodule has merge conflicts." -- git-submodule.adoc, `status`

> "This attribute marks the path as a text file, which enables end-of-line conversion: When a matching file is added to the index, the file's line endings are normalized to LF in the index." -- gitattributes.adoc, `text`

> "If `text` is set but neither of those variables is, the default is `eol=crlf` on Windows and `eol=lf` on all other platforms." -- gitattributes.adoc, `eol` Unspecified

> "You cannot specify both `-diff` and `diff=ps` attributes. The solution is to use the `diff.*.binary` config option." -- gitattributes.adoc, Marking files as binary

> "Hooks are programs you can place in a hooks directory to trigger actions at certain points in git's execution. Hooks that don't have the executable bit set are ignored." -- githooks.adoc, DESCRIPTION

> "By default the hooks directory is `$GIT_DIR/hooks`, but that can be changed via the `core.hooksPath` configuration variable." -- githooks.adoc, DESCRIPTION

> "Exiting with a non-zero status from this script causes the `git commit` command to abort before creating a commit." -- githooks.adoc, pre-commit

> "If this hook exits with a non-zero status, `git push` will abort without pushing anything. Information about why the push is rejected may be sent to the user by writing to standard error." -- githooks.adoc, pre-push

## Sources

- [gitsubmodules(7)](https://raw.githubusercontent.com/git/git/master/Documentation/gitsubmodules.adoc) (accessed 2026-12-18)
- [git-submodule(1)](https://raw.githubusercontent.com/git/git/master/Documentation/git-submodule.adoc) (accessed 2026-12-18)
- [gitattributes(5)](https://raw.githubusercontent.com/git/git/master/Documentation/gitattributes.adoc) (accessed 2026-12-18)
- [githooks(5)](https://raw.githubusercontent.com/git/git/master/Documentation/githooks.adoc) (accessed 2026-12-18)

*Published by AllieCat Productions (online digital publishing & tools).*
