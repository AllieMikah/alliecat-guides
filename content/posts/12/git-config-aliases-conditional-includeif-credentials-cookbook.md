---
title: "Git Config Cookbook: Scopes, Aliases, Conditional includeIf & Credential Helpers"
date: "2026-12-18"
lane: "12"
slug: "git-config-aliases-conditional-includeif-credentials-cookbook"
author: "AllieCat Productions"
description: "Git config scopes, aliases, conditional includeIf rules, and credential helpers: exact documented flags and copy-paste recipes quoted from upstream."
tags: ["git", "git-config", "aliases", "includeif", "credential-helpers", "cli"]
draft: false
categories: ["CLI & Git Recipes"]
review_passes: 3
---

# Git Config Cookbook: Scopes, Aliases, Conditional includeIf & Credential Helpers

One command, `git config`, reads and writes every setting Git has, and it
does so across four file scopes plus the command scope (-c and GIT_CONFIG_* environment variables). This cookbook
quotes the upstream documentation for each piece: where each scope lives,
how aliases work, how `includeIf` pulls in config conditionally, and how
credential helpers stop you re-typing passwords. Everything below was
checked against the official pages on 2026-12-18, plus a live run on Git
2.55.0.windows.3.

## Quick Copy-Paste Config Cookbook

```bash
# 1. SCOPES - read and write at the right level
git config --system   --list        # $(prefix)/etc/gitconfig
git config --global   --list        # ~/.gitconfig (or $XDG_CONFIG_HOME/git/config)
git config --local    --list        # $GIT_DIR/config (the default for writes)
git config --worktree --list        # $GIT_DIR/config.worktree
git config --global   user.name "Your Name"
git config --local    core.autocrlf true   # you can say --local; that is the default

# 2. INSPECT - where did each value come from, and at which scope?
git config --list --show-origin
git config --list --show-scope      # annotates worktree, local, global, system, command

# 3. ALIASES
git config --global alias.st status
git config --global alias.lg "log --oneline --graph --decorate"
git config --global alias.new "!gitk --all --not ORIG_HEAD"   # shell alias

# 4. CONDITIONAL INCLUDES (global config that adapts per repo/branch)
git config --global --get-regexp '^includeIf\.'

# 5. CREDENTIALS
git config --global credential.helper cache        # in-memory, short period
git config --global credential.helper store        # indefinitely on disk
git config --global credential.helper "cache --timeout=3600"
git config --global credential.https://example.com.username me
```

## The Scopes, Word for Word

> "Each configuration source falls within a configuration scope. The scopes are: system $(prefix)/etc/gitconfig; global $XDG_CONFIG_HOME/git/config ~/.gitconfig; local $GIT_DIR/config; worktree $GIT_DIR/config.worktree; command GIT_CONFIG_{COUNT,KEY,VALUE} environment variables; the -c option." -- git-config, SCOPES

> "With the exception of command, each scope corresponds to a command line option: --system, --global, --local, --worktree. When reading options, specifying a scope will only read options from the files within that scope. When writing options, specifying a scope will write to the files within that scope (instead of the repository specific configuration file)." -- git-config, SCOPES

> "Protected configuration refers to the system, global, and command scopes. For security reasons, certain options are only respected when they are specified in protected configuration, and ignored otherwise." -- git-config, SCOPES

Writing defaults to the repository local file: "the new value is written to the repository local configuration file by default... (you can say --local but that is the default)." Failures come with exit codes: ret=1 invalid section or key, ret=2 no section or name provided, ret=3 invalid config file, ret=4 config file cannot be written, ret=5 unset of a nonexistent option or a multi-line match.

## --show-origin and --show-scope

> "--show-origin: Augment the output of all queried config options with the origin type (file, standard input, blob, command line) and the actual origin (config file path, ref, or blob id if applicable)." -- git-config, OPTIONS

> "--show-scope: Similar to --show-origin in that it augments the output of all queried config options with the scope of that value (worktree, local, global, system, command)." -- git-config, OPTIONS

A live run on Windows (Git 2.55.0.windows.3) with a custom global file shows exactly this shape:

```bash
$ git config --list --show-origin --show-scope
global  file:"C:/Temp/git-demo/global.cfg"  alias.st=status
local   file:.git/config                    core.ignorecase=true
command command line:                       maintenance.auto=false
```

The `command` scope line reflects what the invocation itself passed in through `-c` options or the `GIT_CONFIG_*` environment variables -- here the test run carried `maintenance.auto=false` and `gc.auto=0`, which is why they show up under `command` rather than in any file; a good example of why `--show-scope` beats eyeballing `--list`.

## Aliases: Two Syntaxes

> "Without a subsection, e.g., [alias] co = checkout. The alias name ('co' in this example) is limited to ASCII alphanumeric characters and -, and is matched case-insensitively. With a subsection, e.g., [alias 'co'] command = checkout. The alias name can contain any characters (except for newlines and NUL bytes), including UTF-8, and is matched case-sensitively as raw bytes." -- git-config, ALIASES

```ini
[alias]
    co = checkout
    st = status

[alias "undo-one"]
    command = reset --soft HEAD~1

[alias "plz-push"]
    command = push origin HEAD
```

Shell expansion, word for word:

> "If the alias expansion is prefixed with an exclamation point, it will be treated as a shell command. For example, defining alias.new = !gitk --all --not ORIG_HEAD, the invocation git new is equivalent to running the shell command gitk --all --not ORIG_HEAD." -- git-config, ALIASES

Two notes from the same section: shell commands are executed from the top-level directory of a repository, which may not be the current directory, and `GIT_PREFIX` is set as returned by `git rev-parse --show-prefix` from the original current directory. Flags can be baked into aliases too -- `loud-rebase = -c commit.verbose=true rebase` -- and a trailing flag like `ps = -p status` paginates where the plain command would not.

## Conditional Includes: [include] and [includeIf]

> "The contents of the included file are inserted immediately, as if they had been found at the location of the include directive. If the value of the variable is a relative path, the path is considered to be relative to the configuration file in which the include directive was found." -- git-config, INCLUDE/INCLUDED FILES

Plain `[include]` always fires. `[includeIf ...]` may be ignored when its condition does not evaluate to true. The condition forms, exactly as documented:

```ini
[include]
    path = ~/.gitconfig-shared

[includeIf "gitdir:~/work/"]
    path = ~/.gitconfig-work

[includeIf "gitdir/i:C:/Projects/"]
    path = ~/.gitconfig-projects

[includeIf "onbranch:release/"]
    path = ~/.gitconfig-release

[includeIf "hasconfig:remote.*.url:https://*/**"]
    path = ~/.gitconfig-https
```

Pattern rules, straight from the docs:

- `~/` is substituted with the content of the `HOME` environment variable.
- `./` is replaced with the directory containing the current config file.
- A pattern that starts with neither `~/`, `./`, nor `/` gets `**/` automatically prepended (pattern `foo/bar` becomes `**/foo/bar`).
- A pattern ending with `/` gets `**` automatically added, so `foo/` matches `foo` and everything inside, recursively.

> "gitdir/i: This is the same as gitdir except that matching is done case-insensitively (e.g. on case-insensitive file systems)." -- git-config, CONDITIONAL INCLUDES

> "onbranch: The data that follows the keyword onbranch and a colon is taken to be a pattern with standard globbing wildcards and two additional ones, **/ and /**, that can match multiple path components. If we are in a worktree where the name of the branch that is currently checked out matches the pattern, the include condition is met... the pattern foo/ becomes foo/**. In other words, it matches all branches that begin with foo/." -- git-config, CONDITIONAL INCLUDES

> "hasconfig:remote.*.url: The data that follows this keyword and a colon is taken to be a pattern with standard globbing wildcards and two additional ones, **/ and /**, that can match multiple components. The first time this keyword is seen, the rest of the config files will be scanned for remote URLs (without applying any values). If there exists at least one remote URL that matches this pattern, the include condition is met." -- git-config, CONDITIONAL INCLUDES

A `worktree` condition also exists: the data after `worktree:` is a glob pattern matched against the working directory of the current worktree, with `worktree/i` the case-insensitive variant.

## Field Note: includeIf on Windows

Live-tested on Git 2.55.0.windows.3. `git rev-parse --show-toplevel` returned `C:/temp/git-demo/repo` -- note the lowercase `temp` segment; the drive letter `C:` is uppercase in both paths, so the case difference is `temp` vs `Temp`. An absolute pattern written as `gitdir:C:/Temp/...` with a capital T silently missed the condition, while `gitdir:./repo/` (relative to the config file's directory) fired exactly as documented. Two candidate causes for the miss: (1) case sensitivity -- plain `gitdir` matching is case-sensitive, so `C:/Temp/...` does not match a reported path of `C:/temp/...`; (2) the `**/` auto-prepend rule -- a pattern starting with neither `~/`, `./`, nor `/` gets `**/` prepended, so `C:/Temp/...` is treated as `**/C:/Temp/...`, which changes what it can match. The fix is to mirror the case git reports, use `gitdir/i` on case-insensitive filesystems, or write the pattern relative with `./`. The `onbranch:master` condition and the `st = status` alias both worked on the first try, with `branch.master.rebase=true` resolving through a chained include.

## Credential Helpers

> "Credential helpers, on the other hand, are external programs from which Git can request both usernames and passwords; they typically interface with secure storage provided by the OS or other programs." -- gitcredentials, DESCRIPTION

The two built-in helpers, quoted:

> "cache: Cache credentials in memory for a short period of time. store: Store credentials indefinitely on disk." -- gitcredentials, AVAILABLE HELPERS

Popular helpers with secure persistent storage listed alongside them: git-credential-libsecret (Linux), git-credential-osxkeychain (macOS), git-credential-wincred (Windows), and Git Credential Manager (cross platform, included in Git for Windows).

Selection and per-context settings:

```ini
[credential]
    helper = cache --timeout=3600
    username = me
    useHttpPath = true

[credential "https://example.com"]
    username = me

[credential "https://git.example.com"]
    username = deploy-bot
```

> "useHttpPath: By default, Git does not consider the 'path' component of an http URL to be worth matching via external helpers. This means that a credential stored for https://example.com/foo.git will also be used for https://example.com/bar.git. If you do want to distinguish these cases, set this option to true." -- gitcredentials, OPTIONS

> "git config credential.helper '$helper $options'" -- gitcredentials, SYNOPSIS

Static per-context usernames need no helper at all: `[credential "https://example.com"] username = me` is "simple and appropriate if you do not have secure storage available for a password."

## Sources

- [git-config](https://git-scm.com/docs/git-config) (accessed 2026-12-18)
- [gitcredentials](https://git-scm.com/docs/gitcredentials) (accessed 2026-12-18)

*Published by AllieCat Productions (online digital publishing & tools).*
