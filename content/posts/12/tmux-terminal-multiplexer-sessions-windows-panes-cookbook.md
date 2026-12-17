---
title: "tmux Terminal Multiplexer Cookbook: Persistent Sessions, Split Panes, Copy Mode & Clean Config"
date: "2026-12-17"
lane: "12"
slug: "tmux-terminal-multiplexer-sessions-windows-panes-cookbook"
author: "AllieCat Productions"
description: "Copy-paste tmux cookbook: persistent sessions, split panes, copy mode search, and a clean .tmux.conf checked against the official tmux man page."
tags: ["tmux", "terminal", "linux", "cli", "productivity"]
draft: false
categories: ["CLI & Git Recipes"]
review_passes: 3
---

# tmux Terminal Multiplexer Cookbook: Persistent Sessions, Split Panes, Copy Mode & Clean Config

tmux is a terminal multiplexer. Per the official manual page: "it enables a number of terminals to be created, accessed, and controlled from a single screen. tmux may be detached from a screen and continue running in the background, then later reattached." That last sentence is the whole point: close the terminal, lose the SSH connection, let the laptop sleep -- the session keeps running, and comes back later intact.

On Windows, run tmux inside WSL; the `~/.tmux.conf` referenced below then lives in the WSL home directory (practical convention, not a tmux requirement).

## Quick Copy-Paste Summary

```bash
tmux new-session -s work          # create a named session (alias: tmux new -s work)
tmux attach-session -t work       # reattach later (alias: tmux attach -t work)
tmux ls                           # list all sessions managed by the server
tmux kill-session -t work         # destroy one session

# inside tmux, the prefix is C-b (Ctrl+b) by default:
#   d  detach the client     c  new window       n / p  next / previous window
#   "  split top and bottom  %  split left/right z  zoom current pane
#   ,  rename current window [  copy mode        arrows move between panes
```

Minimal `~/.tmux.conf`:

```
set -g mouse on
set -g history-limit 50000
set -g base-index 1
set -s escape-time 0
```

## Step-by-Step Walkthrough

### 1. Create a named, persistent session

```bash
tmux new-session -s work
```

The documented synopsis is `new-session [ -AdDEPX ] [ -c start-directory ] [ -e environment ] [ -f flags ] [ -F format ] [ -n window-name ] [ -s session-name ] [ -t group-name ] [ -x width ] [ -y height ] [shell-command [argument ...]]`, with `new` as an alias. The `-s` flag sets the session name. Always name sessions: unnamed sessions are awkward to reattach to when several are running.

### 2. Detach, then reattach

Inside tmux press `C-b d` to detach -- documented as "Detach the current client." The session keeps running in the background. Reattach from a shell:

```bash
tmux attach-session -t work
```

Documented: "If run from outside tmux, attach to target-session in the current terminal." The synopsis is `attach-session [ -dErx ] [ -c working-directory ] [ -f flags ] [ -t target-session ]`, alias `attach`. If the terminal was closed outright, reattach from any new shell on the same machine.

### 3. List and kill sessions

```bash
tmux ls                  # list-sessions (alias: ls): "List all sessions managed by the server."
tmux kill-session -t work
```

`kill-session` takes `[ -aCg ] [ -f filter ] [ -t target-session ]` and will "Destroy the given session, closing any windows linked to it and no other sessions, and detaching all clients attached to it." Kill by name only after checking `tmux ls` -- this is destructive to that session's state.

You can also detach a specific client explicitly with `detach-client [ -aP ] [ -E shell-command ] [ -s target-session ] [ -t target-client ]` (alias `detach`).

### 4. Split panes and navigate

Press the prefix, then:

| Keys | Documented default behavior |
|------|-----------------------------|
| C-b | Send the prefix key (C-b) through to the application |
| " | Split the current pane into two, top and bottom |
| % | Split the current pane into two, left and right |
| Up, Down, Left, Right | Change to the pane above, below, to the left, or to the right of the current pane |
| z | Toggle zoom state of the current pane |
| x | Kill the current pane |
| ! | Break the current pane out of the window |
| c | Create a new window |
| n | Change to the next window |
| p | Change to the previous window |
| , | Rename the current window |

`z` (zoom) is the fast way to give one pane the whole screen, then press it again to restore the split layout -- no re-splitting needed.

### 5. Copy mode: scroll history and search

Press `C-b [` to enter copy mode -- documented as "Enter copy mode to copy text or view the history." `Page Up` enters copy mode and scrolls one page up.

Inside copy mode, the documented search commands are:

- `search-forward text` -- key `vi: /`
- `search-forward-incremental text` -- key `emacs: C-s`

The manual states: "The default incremental search key bindings, C-r and C-s, are designed to emulate emacs(1). When first pressed they allow a new search term to be entered; if pressed with an empty search term they repeat the" last search. So `C-s` searches forward and `C-r` searches backward through the scrollback.

With `mouse on` (below), you can also scroll and select with the mouse directly.

### 6. A clean ~/.tmux.conf

```
set -g mouse on
set -g history-limit 50000
set -g base-index 1
set -s escape-time 0
```

| Option | Documented meaning |
|--------|--------------------|
| mouse | `mouse` with values `on` or `off` -- "If on, tmux captures the mouse and allows mouse events to be bound as key bindings." The MOUSE SUPPORT section lists the events (WheelUp/WheelDown, MouseDown/DoubleClick, drags); with the mouse on, the default bindings let you select and resize panes, copy text, and change window using the status line. |
| history-limit | "Set the maximum number of lines held in pane history." |
| base-index | "Set the base index from which an unused index should be searched when a new window is created. The default is zero." |
| escape-time | "Set the time in milliseconds for which tmux waits after an escape is input to determine if it is part of a function or meta key sequences." |

Scope note: `escape-time` is a server option (set it with `set -s`); `mouse`, `history-limit` and `base-index` are session options (`set -g` sets the global default, while an already-running session with its own per-session override keeps that value until updated). Every default quoted in this guide reflects the tmux(1) manual page as served at man.openbsd.org/tmux.1 on 2026-12-17 -- that page prints no tmux version string, so the quotes are scoped to that snapshot.

Notes on the practical picks:

- `mouse on` lets the wheel scroll pane history and the mouse select panes -- the single highest-value line for most users.
- `history-limit` is how much scrollback each pane keeps; 50000 lines is a common practical default (tmux's documented default is 2000 -- raise it to taste).
- `base-index 1` makes window numbering start at 1 so `C-b 1` sits next to `C-b 2` on the keyboard. Documented default is zero; this is a convention change, not a requirement.
- `escape-time 0` removes the wait after an escape keypress. Some people prefer a small nonzero value on slow SSH links; on a local terminal, 0 makes `Esc` feel instant. Practical convention (not a tmux requirement): the man page documents the option, not the value -- 0 is a deliberate pick for local terminals.

Reload the config after editing with the documented `source-file` command. The manual's example configuration shows `bind-key R source-file`, i.e. binding a key to reload -- practical convention: bind reload to a key so you never have to kill sessions to apply config changes.

## Common Failure Modes & Practical Fixes

1. **Nested prefix (tmux inside tmux, e.g. over SSH).** The outer tmux eats your first `C-b`. Documented fix: the `C-b` binding "Send[s] the prefix key (C-b) through to the application" -- press `C-b` twice to deliver a literal prefix to the inner session. Practical convention: give the inner session a different prefix in its own `~/.tmux.conf` if you live in nested shells.
2. **Scrollback mysteriously short.** History is capped per pane by `history-limit` ("Set the maximum number of lines held in pane history."). The documented default is 2000 lines ("By default, up to 2000 lines are kept"). On tmux 3.8, raising the limit applies immediately to output that arrives afterwards, lines already discarded under the old limit are gone for good, and lowering it truncates existing history right away (older tmux releases may keep an existing pane's creation-time limit). New panes and windows start with the current limit, so set `history-limit` in `~/.tmux.conf` before creating sessions if you want every pane to start with the higher cap.
3. **Dead panes.** When the shell running inside a pane exits, that pane closes. Recover by checking `tmux ls` and reattaching. Inside a live session, `!` breaks the current pane out of the window so it survives window switches, and `x` kills a pane deliberately. Practical convention: run long or risky commands in their own window so an exit does not take your layout with it.
4. **Config changes not applying.** tmux reads `~/.tmux.conf` when the tmux server first starts -- not on every new session inside an existing server -- and loads configuration files once when the server process has started. Running sessions do not pick up edits automatically. Use `source-file ~/.tmux.conf` (or a reload key bound to it) inside the session instead of killing and restarting everything.

## Sources

- tmux(1) manual page, OpenBSD manual pages: https://man.openbsd.org/tmux.1 (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
