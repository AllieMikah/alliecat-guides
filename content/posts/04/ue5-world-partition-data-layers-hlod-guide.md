---
title: "Unreal Engine 5 World Partition, Data Layers and HLOD Guide: Open-World Streaming Setup Without Hitches"
date: "2026-12-17"
lane: "04"
slug: "ue5-world-partition-data-layers-hlod-guide"
author: "AllieCat Productions"
description: "Set up UE5 World Partition grid streaming, Runtime and Editor Data Layers, and HLODs with the Build HLODs commandlet, and fix common hitches."
tags: ["ue5", "world-partition", "data-layers", "hlod", "open-world", "streaming"]
draft: false
categories: ["Game Optimization"]
review_passes: 3
---

# Unreal Engine 5 World Partition, Data Layers and HLOD Guide: Open-World Streaming Setup Without Hitches

World Partition is how Unreal Engine 5 handles large open worlds. Instead of one giant level that loads whole, the engine splits your level into grid cells and streams them in as the player moves. This guide walks through the three pieces that matter -- World Partition itself, Data Layers, and HLODs -- with the exact documented behavior quoted from the official Epic docs (Unreal Engine 5.9 Documentation, accessed 2026-12-17), then a quick setup checklist and the failure modes that actually cause hitches.

## Quick Copy-Paste Summary / Deliverable

The whole setup in five moves:

1. Enable World Partition on your level (the docs describe creating new projects from a Games template, or converting an existing level from the command line -- see the commandlet reference below).
2. Place Streaming Source actors in the level. Streaming of grid cells is distance-driven: "Streaming of grid cells within the grid at runtime is determined by two factors: Streaming Sources" and Runtime Grid Settings. The player needs no extra placement: "Each player controller is a World Partition streaming source when its Enable Streaming Source option is enabled, which is the default" -- extra Streaming Source components add extra focus points (teleport destinations, quest hubs).
3. Add Data Layers for the actors that should group together, and set their states. Runtime Data Layers carry three runtime states -- Unloaded (not in memory and not visible), Loaded (in memory, not visible), and Activated (in memory, visible, ticking and colliding) -- quoted verbatim below.
4. Configure an HLOD Layer, then build HLODs from the Build menu ("the Build HLODs option found in the World Partition section of the Build menu") or by using the "World Partition HLODs Builder commandlet".
5. Pre-stage cells that would otherwise pop in: the docs note "The Loaded state is used to stage content and pay its performance costs early, making the switch to the Activated state" cheaper at the moment it matters (practical reading: use Loaded/staging ahead of arrival to avoid visible pop-in).

Documented cell state hierarchy, verbatim from the World Partition doc page:

- "Unloaded: The content is not in memory and not visible."
- "Loaded: The content is in memory but not visible. The cell's actors exist in the world but do not tick or collide."
- "Activated: The content is in memory and visible in the world. The cell's actors tick and collide."

## Exact Configuration / Step-by-Step Walkthrough

### Step 1 -- Enable World Partition

The docs describe the system this way: it "removes the previous need to divide large levels into sublevels by storing your world in a single persistent level separated into grid cells, and provides you with an automatic streaming system to load and unload those cells based on distance from a streaming source."

For an existing level, the docs give the conversion commandlet in exact command-line form:

```
UnrealEditor.exe Project -run=WorldPartitionConvertCommandlet Map.umap -AllowCommandletRendering
```

### Step 2 -- Streaming Sources and Runtime Grid Settings

Per the docs, runtime cell streaming is determined by Streaming Sources and Runtime Grid Settings, and "The first is the position of streaming sources in the level." The player is already covered: "Each player controller is a World Partition streaming source when its Enable Streaming Source option is enabled, which is the default," and "By default, the streaming source follows the Player Controller's pawn. Set wp.Runtime.PlayerController.ForceUsingCameraAsStreamingSource to 1 to use the camera instead." Place extra Streaming Source actors where you want additional player-relevant focus points (spawn, key landmarks, quest hubs); "Other streaming sources can be added to the world using the World Partition Streaming Source component." Practical convention: place one at the player spawn and at every major point of interest; leave grid cell size at defaults until you have measured hitching, then tune (this tuning advice is a practical convention, not a documented requirement).

### Step 3 -- Data Layers

"Data Layers is a system within World Partition you can use to organize your Actors both in the Editor and at runtime." The docs describe the division of labor: World Partition options "define how content streams through the Is Spatially Loaded, Runtime Grid, and Enable Streaming options, while Data Layers act as a filter on top of that streaming."

Runtime vs Editor behavior, documented:

- "At runtime, you can change the state of Runtime Data Layers from Blueprints or C++ to drive gameplay such as quests, progression, in-game events, scenario and world variations, and the content of sequences."
- "Runtime Data Layers have three runtime states: Unloaded... Loaded... Activated" (definitions quoted in the summary above).
- "Each Data Layer Instance sets the layer starting state using Initial Runtime State, per world."
- "In the editor, every Data Layer also has two editor states, loaded and visible," controlled by "Is Initially Loaded and Is Initially Visible."
- Each Data Layer Instance has a "Streaming Priority" property: "Determines the streaming priority." The docs add: "A lower value means a higher priority relative to the target grid cells. 0 is the same priority as the cells."

Practical convention: use Editor Data Layers for team separation (the docs note artists "can work on specific elements without interacting with gameplay triggers or objects") and Runtime Data Layers for anything gameplay toggles during play.

### Step 4 -- HLODs

The HLOD system "uses custom HLOD Layers to organize large numbers of static mesh actors and generate a proxy representation of them, such as a single merged mesh and material or a set of instanced meshes. This technique is used to visualize unloaded World Partition grid cells, to reduce the number of draw calls per frame, and to increase performance, especially when used with large open worlds." (Verbatim from the HLOD doc page.)

Building, verbatim from the World Partition doc page:

- "HLODs are generated using the Build HLODs option found in the World Partition section of the Build menu, or by using the World Partition HLODs Builder commandlet. Running this commandlet creates the HLOD actors for your World Partition cells according to the settings of your HLOD Layers."
- "You can also build the HLODs of a single HLOD actor from its Details panel with Build HLOD."
- On a Runtime Hash Set world: "the streaming settings for HLODs (cell size, loading range, and whether they are spatially loaded) are set on the HLOD Partitions of each runtime partition, not on the HLOD Layer asset."
- For Streaming Source HLOD partitions: "Leave the list empty to affect every partition. You can also name HLOD partitions here."

Note on the commandlet name: the World Partition doc page writes it as "World Partition HLODs Builder commandlet" (spaced display form), and the linked HLOD doc page quotes the full command line verbatim:

```
UnrealEditor.exe YourProject YourMap -run=WorldPartitionBuilderCommandlet -Builder=WorldPartitionHLODsBuilder -AllowCommandletRendering
```

Per the HLOD page, `-run=WorldPartitionBuilderCommandlet` names the commandlet to run, `-Builder=WorldPartitionHLODsBuilder` selects the HLODs builder, and `-AllowCommandletRendering` is required whenever HLOD geometry is built.

### Comparison table: World Partition vs Data Layers vs HLOD

| Piece | What it is (documented) | What it controls | States / knobs |
| --- | --- | --- | --- |
| World Partition | "a single persistent level separated into grid cells" with "an automatic streaming system" | Which grid cells load/unload at runtime | Unloaded / Loaded / Activated; Streaming Sources; Runtime Grid Settings |
| Data Layers | "a system within World Partition you can use to organize your Actors both in the Editor and at runtime" | Groups of actors acting as "a filter on top of" WP streaming | Runtime states Unloaded / Loaded / Activated; Initial Runtime State; editor loaded/visible; Streaming Priority |
| HLOD | "organize multiple Static Mesh Actors and combine them into a single proxy mesh and Material at long view distances" | Render cost at distance ("reduces the number draw calls per frame") | HLOD Layers; Build HLODs menu option; World Partition HLODs Builder commandlet; HLOD Partitions on Runtime Hash Set worlds |

### Commandlet and settings reference

| Item | Exact form / value | Source |
| --- | --- | --- |
| Convert existing level | `UnrealEditor.exe Project -run=WorldPartitionConvertCommandlet Map.umap -AllowCommandletRendering` | World Partition doc page |
| Build HLODs (editor) | Build menu > World Partition section > Build HLODs | World Partition doc page |
| Build HLODs (commandlet) | "World Partition HLODs Builder commandlet"; verbatim command: `UnrealEditor.exe YourProject YourMap -run=WorldPartitionBuilderCommandlet -Builder=WorldPartitionHLODsBuilder -AllowCommandletRendering` | World Partition doc page + HLOD doc page |
| Build one HLOD actor | Details panel > Build HLOD | World Partition doc page |
| HLOD streaming settings location | On HLOD Partitions of each runtime partition, not on the HLOD Layer asset (Runtime Hash Set worlds) | World Partition doc page |
| Data Layer start state | Initial Runtime State, per world (Data Layer Instance) | Data Layers doc page |
| Data Layer editor states | Is Initially Loaded, Is Initially Visible | Data Layers doc page |

## Common Failure Modes & Practical Fixes

| Failure mode | Documented cause | Fix | Source |
| --- | --- | --- | --- |
| Cells never stream in | Streaming is driven by Streaming Sources and Runtime Grid Settings; cells load "based on distance from a streaming source" | Check that Enable Streaming Source is enabled on the Player Controller (default on), add Streaming Source components where extra focus points are needed, and check Runtime Grid Settings | World Partition doc page |
| Visible pop-in on arrival | Cell states move Unloaded -> Loaded -> Activated; the docs say Loaded exists to "stage content and pay its performance costs early" | Pre-load/stage cells before the player arrives; drive it from Runtime Data Layers via Blueprints or C++ | World Partition doc page |
| HLODs missing or stale | HLOD actors are created by running the Build HLODs option or commandlet "according to the settings of your HLOD Layers" | Rebuild HLODs after changing meshes; rebuild single actors with Build HLOD from the Details panel | World Partition doc page + HLOD doc page |
| HLOD streaming settings ignored on Runtime Hash Set worlds | Streaming settings live "on the HLOD Partitions of each runtime partition, not on the HLOD Layer asset" | Set cell size, loading range, and spatial loading on the HLOD Partitions instead | World Partition doc page |
| Data Layer will not toggle at runtime | States are driven by Initial Runtime State and runtime changes from Blueprints or C++ | Change the layer state at runtime from gameplay code; check Initial Runtime State per world | Data Layers doc page |
| Editor team steps on each other | Editor Data Layers separate elements so artists "can work on specific elements without interacting with gameplay triggers or objects" | Split work into Editor Data Layers and use Is Initially Loaded / Is Initially Visible per layer | Data Layers doc page |

Practical UE5 convention (not a documented requirement): run the HLODs Builder commandlet in CI or a pre-build step so HLODs are never stale in a build, and keep one Streaming Source at the player spawn so first-frame streaming has an anchor.

## Sources

All accessed 2026-12-17. Unreal Engine 5.9 Documentation (Epic Games):

- World Partition in Unreal Engine: https://dev.epicgames.com/documentation/en-us/unreal-engine/world-partition-in-unreal-engine
- World Partition - Data Layers: https://dev.epicgames.com/documentation/en-us/unreal-engine/data-layers-in-unreal-engine (the canonical en-us URL served a JavaScript-only shell whose server-rendered text was just a "Table of Contents" placeholder on re-check; quotes were drawn from the linked full page https://dev.epicgames.com/documentation/unreal-engine/world-partition-data-layers-in-unreal-engine)
- World Partition - Hierarchical Level of Detail: https://dev.epicgames.com/documentation/unreal-engine/world-partition-hierarchical-level-of-detail-in-unreal-engine (linked from the World Partition page; the triple-dash variant https://dev.epicgames.com/documentation/unreal-engine/world-partition---hierarchical-level-of-detail-in-unreal-engine served a 19-char JavaScript shell, so the single-dash linked page carries the full content)
- Hierarchical Level of Detail in Unreal Engine: https://dev.epicgames.com/documentation/en-us/unreal-engine/hierarchical-level-of-detail-in-unreal-engine (a short overview page; the comparison-table HLOD row quotes its wording)

*Published by AllieCat Productions (online digital publishing & tools).*
