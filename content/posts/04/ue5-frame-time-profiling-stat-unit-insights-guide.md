---
title: "Unreal Engine 5 Frame-Time Profiling Guide: stat unit, stat gpu, stat SceneRendering & Unreal Insights"
date: "2026-12-17"
lane: "04"
slug: "ue5-frame-time-profiling-stat-unit-insights-guide"
author: "AllieCat Productions"
description: "Find Unreal Engine 5 CPU, render-thread, and GPU bottlenecks fast using stat unit, stat gpu, stat SceneRendering, and Unreal Insights trace tools."
tags: ["unreal-engine-5", "ue5", "profiling", "unreal-insights", "frame-time", "gamedev"]
draft: false
categories: ["Game Optimization"]
review_passes: 3
---

# Unreal Engine 5 Frame-Time Profiling Guide: stat unit, stat gpu, stat SceneRendering & Unreal Insights

Guessing whether a dropped frame comes from Blueprints, draw calls, or shaders burns hours on the wrong fix. Every console command, trace channel, and Unreal Insights workflow below is checked directly against the official Unreal Engine 5.9 documentation (`dev.epicgames.com`, accessed 2026-12-17, HTTP 200); target frame-time budgets and triage ordering habits are labeled as practical UE5 profiling conventions, not engine requirements.

## Quick Copy-Paste Summary / Deliverable

### 1. Copy-paste PIE console triage sequence (press `` ` `` to open the console)

```text
stat Unit
stat UnitGraph
stat FPS
```

Once `stat Unit` shows which thread is highest, drill into that thread only:

```text
# If Game thread is highest:
stat Game
stat Hitches

# If Draw (rendering) thread is highest:
stat SceneRendering
stat InitViews

# If GPU time is highest:
stat GPU
```

To record a stat capture file into the project's `Profiling` directory:

```text
stat StartFile
stat StopFile
```

### 2. Copy-paste Unreal Insights live trace console commands

Launch `Engine\Binaries\[Platform]\UnrealInsights[.exe]` (or from the Editor bottom toolbar via **Trace -> Insights -> Unreal Insights (Session Browser)**), then run your project and use these documented Trace console commands:

```text
Trace.Status
Trace.Bookmark BossArenaEnter
Trace.Screenshot BossArenaEnter false
Trace.SnapshotFile hitch_capture.utrace
Trace.Stop
```

## Exact Configuration / Step-by-Step Walkthrough

### 1. Isolate the bottleneck with `stat Unit` first

Documented UE 5.9 stat commands (`dev.epicgames.com/documentation/en-us/unreal-engine/stat-commands-in-unreal-engine`):

| Console command | Documented behavior (UE 5.9 docs) | What to look for (convention) |
|---|---|---|
| `stat Unit` | Displays overall frame time along with game thread, rendering thread, and GPU times ("a great stat command to start with because it helps developers focus their profiling work") | Compare the thread times against your target frame budget (for example 16.67 ms for 60 FPS -- practical convention, not an engine requirement) to see which thread dominates |
| `stat UnitGraph` | Displays a live graph of the `stat Unit` data; pair with `stat Raw` to view unfiltered data | Spot periodic spikes and hitches that averages hide |
| `stat FPS` | Displays the Frames per Second counter | Quick reference; prefer milliseconds from `stat Unit` when comparing fixes because FPS is nonlinear |
| `stat Game` | Shows how long Gameplay Ticks are taking | Use when Game thread time dominates `stat Unit` |
| `stat SceneRendering` | Shows general rendering statistics ("a good starting point to find general areas of slow performance in the rendering process") | Use when Draw / rendering thread time dominates `stat Unit` |
| `stat InitViews` | Shows visibility culling time and effectiveness; docs note visible section count is the single most important stat for rendering thread performance, dominated by Visible Static Mesh Elements | Check when draw-call or culling overhead spikes |
| `stat GPU` | Displays GPU statistics for the frame | Use when GPU time dominates `stat Unit` |
| `stat Hitches` / `stat DumpHitches` | Uses `t.HitchFrameTimeThreshold` (in seconds) to flag hitches and write them to the log/Visual Studio debug output | Pair with `UnrealEditor.exe -silent LOG=MyLog.txt` to capture hitches in a log file |
| `stat StartFile` / `stat StopFile` | Starts and stops a statistics capture, writing a new capture file in the `Profiling` directory | Capture reproducible runs before and after an optimization |

**On-screen labels (UE 5.9 docs, `stat Unit` Use Case section):** the command "displays performance information for the project's Frame , Game , Draw , GPU , RHIT , and DynRes threads", and the docs equate the on-screen **Draw** label with the rendering thread: "If Frame time is close to Draw time, the game's performance is likely being bottlenecked by the rendering thread". So "Draw time" and "rendering thread time" are the same number under two names -- read the docs' Game / Draw / GPU rows as game thread / rendering thread / GPU.

### 2. Capture deep CPU and GPU timelines with Unreal Insights

Documented Unreal Insights architecture (`dev.epicgames.com/documentation/en-us/unreal-engine/unreal-insights-in-unreal-engine` and `trace-quick-start-guide-in-unreal-engine`):

- **Three core components:** **Trace events** (structured instrumentation from the running engine), the background **Unreal Trace Server** (`UnrealTraceServer.exe`, enabled for all desktop platforms since UE 5.3, listening on **port 1981** via the Trace Recorder and managing `.utrace` / `.ucache` files in the Trace Store), and the **Unreal Insights** UI (Session Browser + Timing Insights CPU and GPU tracks).
- **Default Trace Store paths:**
  - Windows: `%LOCALAPPDATA%/UnrealEngine/Common/UnrealTrace`
  - macOS / Linux: `~/UnrealEngine/UnrealTrace`
- **Default auto-connect workflow:** If Unreal Insights is already open before you launch your project, the project connects to the local Trace Server automatically and enables the five default channels: **`Gpu`, `Bookmark`, `Frame`, `Cpu`, and `Log`**. Run `Trace.Status` in the console to verify active channels.
- **Late Connect (when you forgot to open Insights first):** Run `Trace.Stop` in the console if a session is already running, open Unreal Insights, switch to the **Connection** tab, confirm settings, click **Connect**, and return to the **Trace Store** tab to see the new `LIVE` session.
- **Non-disruptive snapshots & bookmarks:** `Trace.SnapshotFile <filename>` writes the current in-memory trace buffer to a second `.utrace` file in parallel without stopping an active trace. `Trace.Bookmark <name>` and `Trace.Screenshot <Name> <bIncludeUI>` drop vertical markers directly onto the Timing Insights timeline so you can jump straight to a slow area.
- **Stopping the background Trace Server:** Run `UnrealTraceServer kill` from a command prompt when you want to shut down the background server cleanly.

### 3. Practical profiling workflow (convention, not an engine requirement)

Practical UE5 profiling conventions:

- Profile in a standalone or packaged Development build rather than only inside PIE when measuring final shipping frame budgets, because Editor UI and viewport overhead share CPU and GPU time.
- Change one variable at a time (for example shadow resolution, Nanite/Lumen quality, or tick intervals) and compare Timing Insights traces from the same camera angle and `Trace.Bookmark` point.
- Keep `stat Raw` handy alongside `stat UnitGraph` so moving averages do not mask single-frame stutters.

## Common Failure Modes & Practical Fixes

| Failure mode | Practical fix | Source |
|---|---|---|
| Optimizing shaders while Game thread is the real bottleneck | Always start with `stat Unit`; only profile shaders/passes with `stat GPU` when GPU time is the largest thread | dev.epicgames.com (Stat Commands) |
| High Draw / rendering thread time even with simple shaders | Run `stat SceneRendering` and `stat InitViews`; reduce Visible Static Mesh Elements and visible sections per frame | dev.epicgames.com (Stat Commands) |
| Hitch disappears before you can read `stat Unit` | Set `t.HitchFrameTimeThreshold`, run `stat Hitches` / `stat DumpHitches` with `LOG=MyLog.txt`, or capture the in-memory ring buffer immediately with `Trace.SnapshotFile <filename>` | dev.epicgames.com (Stat Commands, Trace Quick Start) |
| No `LIVE` session appears in Unreal Insights Session Browser | Launch Unreal Insights BEFORE starting the project so it connects automatically on port 1981, or use the **Connection** tab's **Late Connect** flow (`Trace.Stop` first if needed) | dev.epicgames.com (Trace Quick Start, Unreal Insights) |
| Hard to locate a specific gameplay moment inside a long `.utrace` file | Emit markers during play using `Trace.Bookmark <name>` or `Trace.Screenshot <Name> false` to place vertical lines on the Timing Insights timeline | dev.epicgames.com (Trace Quick Start) |
| `stat StartFile` keeps writing a huge capture | Remember to run `stat StopFile` to finalize and close the capture file in the `Profiling` directory | dev.epicgames.com (Stat Commands) |
| Comparing FPS numbers across different frame rates misleads speedup math | Compare frame time in milliseconds from `stat Unit` (1000 / FPS) rather than raw FPS deltas | This guide |

## Sources (accessed 2026-12-17, all HTTP 200)

- https://dev.epicgames.com/documentation/en-us/unreal-engine/stat-commands-in-unreal-engine -- `stat Unit`, `stat UnitGraph`, `stat Raw`, `stat FPS`, `stat Game`, `stat SceneRendering`, `stat InitViews`, `stat GPU`, `stat Hitches`/`DumpHitches`, `stat StartFile`/`StopFile`, `LOG=`
- https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-insights-in-unreal-engine -- `.utrace`/`.ucache`, `UnrealTraceServer` (port 1981, `UnrealTraceServer kill`), Trace Store paths, Session Browser, Timing Insights CPU/GPU tracks
- https://dev.epicgames.com/documentation/en-us/unreal-engine/trace-quick-start-guide-in-unreal-engine -- default channels (`Gpu`, `Bookmark`, `Frame`, `Cpu`, `Log`), `Trace.Status`, `Trace.Bookmark`, `Trace.Screenshot`, `Trace.SnapshotFile`, `Trace.Stop`, Late Connect workflow

*Published by AllieCat Productions (online digital publishing & tools).*
