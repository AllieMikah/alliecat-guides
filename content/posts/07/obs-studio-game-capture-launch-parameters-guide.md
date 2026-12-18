---
title: "OBS Studio Game Capture & Launch Parameters Guide"
date: "2026-12-17"
lane: "07"
slug: "obs-studio-game-capture-launch-parameters-guide"
author: "AllieCat Productions"
description: "Set up OBS Game Capture for fullscreen, window, and hotkey modes, troubleshoot hook and overlay conflicts, and automate OBS with launch parameters."
tags: ["obs-studio", "game-capture", "launch-parameters", "streaming-setup", "troubleshooting"]
draft: false
categories: ["Streaming & OBS"]
review_passes: 3
---

# OBS Studio Game Capture & Launch Parameters Guide

Two jobs make a stream or recording session smooth: getting your game into OBS cleanly with the Game Capture source, and automating what OBS does the moment it starts with launch parameters. This guide walks both, built entirely from the OBS knowledge base pages cited in Sources at the end.

## Adding a Game Capture source

In your Sources box, select the + and choose Game Capture. The setup guide says: "Add a new source named after your game, or select one from the list if you have previously added game captures from other scenes in the current scene collection."

A structural rule worth keeping: "it is recommended to only have one game capture source per scene if you are specifying each game individually, otherwise use the methods outlined in the Sources Guide for hotkey mode."

## The three capture modes

Once the properties window is open, you pick a mode. The setup guide documents exactly three:

1. **Fullscreen.** "Fullscreen will simply capture any fullscreen game regardless of what the application is once the application is turned on." This is the zero-fuss option: launch the game, and OBS hooks it.
2. **Capture specific window.** "Capture specific window (as shown below) lets you specify the exact game you want. If you choose that method, the game must be on - then select it's name in the Window dropdown." (The original page references a screenshot here; the operative detail is that the game must be running before you pick its name from the dropdown.)
3. **Hotkey method.** "Hotkey method (like in the guide above) will choose the game based on the hotkey you press." Press a hotkey and OBS picks up whatever game is active.

For the options in the properties window, "it's generally a good idea to leave them on the default as shown." One documented warning: "SLI Capture often causes game capture to break if it's not a specific hardware setup."

Workflow advice from the same page: "If you change games often, try out the hotkey mode, which lets you press a key to select your active game. Otherwise create individual scenes with the single game capture set to specified window to keep scenes clean."

## Troubleshooting hook issues

The troubleshooting page covers what to do when a game capture source shows nothing.

### Run as administrator

"Select games require OBS Studio to run as administrator in order to be properly captured. This includes games as Call of Duty, Valorant, and others. It will also help with performance in some cases."

### Conflicting software

"Check for Known Application Conflicts, such as overlays, FPS counters, anti-virus programs, etc. As of 27.1, Rivatuner/MSI Afterburner are especially prevalent conflicts, even though they have always been listed as such. Turn those off before hooking into a game with OBS. If you have RTSS version 7.3.2 or newer, you can enable compatibility with OBS by selecting the "Use Microsoft Detours API hooking" option in RTSS' Setup."

### Fullscreen games and alt+tab

"If a game is set to run in full-screen mode, when you alt+tab out the game, it will stop rendering. This means that you will not see the game in OBS while it is minimized. Either make a test recording and check it to verify the capture worked properly, or move OBS to a second monitor if you have one."

Some games refuse the hook entirely: "Certain games, like Destiny 2 and Counter-Strike 2 do not allow OBS to hook in with game capture. We recommend running the game in either windowed or borderless fullscreen and using a Window Capture instead." The same page notes that emulators and older games are often not compatible with modern game hooking processes, so Window Capture is the fallback there.

### DirectX 12 games

"Certain DX12 games, like Fortnite when running on DX12 mode, may cause the game to crash if run with OBS, and DX12 capture may sometimes have weird frame issues, due to the graphics API. If the game has DX11 API it is recommended to try that option to see if problems resolve."

### Laptops and all-in-one computers with multiple GPUs

"If you are using a laptop or all-in-one computer, make sure your OBS and the game you are running are using the High-performance GPU... Certain games, such as Minecraft: Java Edition and osu! default to the integrated GPU on multi-GPU systems. Use the Minecraft guide to change these games to the high-performance GPU, then restart the game and OBS Studio." (omitting the page's inline link to the GPU Selection Guide)

### Game captured at the wrong size

"Sometimes you may see the red dot in the upper left corner of your preview with a Game Capture source. This means that the source's size has become stuck. Right-click on the source, select the Transform menu, then click Reset Transform (Ctrl-R). In the same menu, click Fit to Screen (Ctrl-F). This will fit the source to your preview screen so that the game takes up as much of the screen as possible."

### Known-issues games

The troubleshooting page lists solutions for twelve games:

| Game | Solution(s) |
| --- | --- |
| Call of Duty | Run OBS Studio as administrator |
| Counter-Strike 2 | Use windowed/borderless fullscreen or use Window Capture |
| Destiny 2 | Use windowed/borderless fullscreen and Window Capture instead of Game Capture |
| Fortnite | If you experience crashes or framerate issues in DX12 mode, switch to DX11 mode |
| Genshin Impact | Run OBS Studio as administrator |
| Grand Theft Auto: San Andreas | Use windowed/borderless fullscreen and Window Capture instead of Game Capture |
| Honkai: Star Rail | Run OBS Studio as administrator |
| League of Legends | Create two scenes. In the first scene, add a Window Capture of the LoL launcher/lobby. In the second scene, run the game to add a Game Capture of the game itself. Finally, configure the Scene Switcher to automatically swap between them. |
| Minecraft: Java Edition | For laptops and all-in-one computers, follow the Minecraft guide |
| Roblox | Use window Capture instead of Game Capture |
| San Andreas Multiplayer | Use Window Capture or Display Capture instead of Game Capture |
| Zenless Zone Zero | Run OBS Studio as administrator |

## Launch parameters

The launch parameters page opens with: "OBS Studio supports the following launch parameters for automation and portable use." Twenty-one parameters are documented:

| Parameter | Description |
| --- | --- |
| --help, -h | Get list of available parameters. |
| --version, -v | Get OBS version.* |
| --startstreaming | Automatically start streaming. |
| --startrecording | Automatically start recording. |
| --startvirtualcam | Automatically start virtual camera. |
| --startreplaybuffer | Automatically start Replay Buffer. |
| --collection "name" | Start with given scene collection. |
| --profile "name" | Start with given profile. |
| --scene "name" | Start with given scene. |
| --studio-mode | Start with Studio Mode active. |
| --minimize-to-tray | Start minimized to system tray. |
| --portable, -p | Use portable mode. |
| --multi, -m | Don't warn when launching multiple instances. |
| --always-on-top | Start in 'always on top' mode. |
| --verbose | Make log more verbose. |
| --unfiltered_log | Disable log filter (do not suppress repeated lines). |
| --disable-updater | Disable built-in updater (Windows/macOS only). |
| --allow-opengl | Allow OpenGL renderer on Windows. |
| --only-bundled-plugins | Launch with only built-in modules |
| --safe-mode | Force OBS to start in safe mode, disabling all third-party plugins, scripts, and websockets. |
| --disable-missing-files-check | Disable the missing files dialog which can appear on startup |

Footnote from the page: "* = Not available on Windows" applies to --version, -v.

## Setting launch parameters on Windows

The documented procedure: "create a copy of a shortcut to OBS Studio or select an existing one (from the Start menu, taskbar, etc.)", then "right-click on the shortcut and click Properties", then "add the launch parameters following the path to obs64.exe in the Target field".

A typical Target field after appending parameters (practical convention -- install paths vary):

```text
"C:\Program Files\obs-studio\bin\64bit\obs64.exe" --profile "Streaming" --scene "Main scene" --startrecording
```

For automation, the page adds: "To launch OBS Studio via scheduled tasks or other automated means, make sure to also set a working directory ("Start in...") which must point to the folder where obs64.exe is located."

## Setting launch parameters on macOS

The documented procedure uses the Automator app in the /Applications folder: create a new workflow or application, click the Utilities section on the left, then drag in a Run Shell Script action. "copy-paste the following text into the Run Shell Script action: open -a "OBS" --args, followed by a space", then add the launch parameters and save. Example:

```bash
open -a "OBS" --args --profile "Streaming" --startrecording
```

You can also copy-paste `open -a "OBS" --args` directly to a Terminal app.

## Sources

- [Game Capture Setup Guide](https://obsproject.com/kb/game-capture-setup-guide) (accessed 2026-12-17)
- [Game Capture Troubleshooting](https://obsproject.com/kb/game-capture-troubleshooting) (accessed 2026-12-17)
- [Launch Parameters](https://obsproject.com/kb/launch-parameters) (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
