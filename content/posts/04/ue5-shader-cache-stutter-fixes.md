---
title: "Fix Shader-Cache Stutter in Unreal Engine 5 Games: Exact Console Commands (Copy-Paste)"
date: "2026-12-16"
lane: "04"
slug: "ue5-shader-cache-stutter-fixes"
author: "AllieCat Productions"
description: "Copy-paste UE5 fixes for shader-cache stutter: PSO precaching cvars, bundled cache workflow, driver-cache switches, and validation commands."
tags: ["unreal-engine-5", "ue5", "shader-cache", "pso", "game-performance"]
draft: false
categories: ["Game Optimization"]
review_passes: 3
---

# Fix Shader-Cache Stutter in Unreal Engine 5 Games: Exact Console Commands (Copy-Paste)

Shader-cache stutter is the hitch you feel the first time a new effect, material, or area appears on screen. The cause is boring and specific: before the GPU can draw anything, the driver needs the shaders and GPU state packaged as a Pipeline State Object (PSO), and according to Epic's Unreal Engine 5.9 documentation, "creating a new PSO on demand can take 100 or more milliseconds, because the driver has to compile its shaders and configure every parameter. If this happens the first time something appears on screen, players see a hitch. If it happens during startup, players see long load times."

This guide gives you the exact console variables, command-line switches, and workflow steps to kill that stutter, quoted straight from the official UE 5.9 documentation (fetched 2026-12-16).

## Quick Copy-Paste Summary / Deliverable

**The core block -- PSO precaching, enabled by default in UE 5.9, confirmed on with these cvars:**

```
r.PSOPrecaching 1
r.PSOPrecache.Components 1
r.PSOPrecache.GlobalShaders 1
r.PSOPrecache.ProxyCreationWhenPSOReady 1
r.PSOPrecache.ProxyCreationDelayStrategy 0
stat PSOPrecache
```

**The testing block -- run your game with these command-line switches to measure honestly:**

```
-clearPSODriverCache
-corelimit=8
-processaffinity=8
```

**The validation block -- track misses and hitches:**

```
r.PSOPrecache.Validation 2
r.PSO.RuntimeCreationHitchThreshold 20
```

## Exact Configuration / Step-by-Step Walkthrough

### 1. Confirm PSO precaching is on (the default system)

PSO precaching "automatically collects the PSOs that loaded components could need, and compiles them in the background" and is enabled by default. The console variables that control it in UE 5.9, with their documented default states (all rows below are from the 5.9 docs):

| Console Variable | Description | Default State |
| --- | --- | --- |
| `r.PSOPrecaching` | Global console variable to enable PSO precaching (relies on the RHI flag `GRHISupportsPSOPrecaching`). | Enabled |
| `r.PSOPrecache.Components` | Precache PSOs used by components. | Enabled |
| `r.PSOPrecache.Resources` | Precache PSOs used by all resources (`UStaticMesh`, `USkinnedMesh`, and so on). They might not have the correct render states, but they give the driver the correct shaders to compile. | Disabled |
| `r.PSOPrecache.ProxyCreationWhenPSOReady` | Wait for component proxy creation until all required PSOs are compiled. | Enabled |
| `r.PSOPrecache.ProxyCreationDelayStrategy` | Behavior when PSOs are still compiling during proxy creation: `0` = skip the draw until the PSO is ready; `1` = fallback to the engine's default material until ready. | 0 |
| `r.PSOPrecaching.WaitForHighPriorityRequestsOnly` | Only wait for high-priority PSOs during loading; non-essential PSOs still compile during gameplay. | Disabled |
| `r.PSOPrecache.GlobalShaders` | Precache global compute and graphics PSOs during engine startup (Slate, Deferred Lights, Cascade Particle Simulation, Volumetric fog). | Enabled |

Global shader PSOs matter because "most of the global graphic PSOs are created during the first few frames right after loading, and hitches can be noticed during these frames."

### 2. Tune the precache thread pool

UE 5.9 uses a PSO precaching thread pool by default. Documented variables in 5.9:

| Console Variable | Description | Default |
| --- | --- | --- |
| `r.pso.PrecompileThreadPoolSize` | Exact thread count for the pool. | 0 |
| `r.pso.PrecompileThreadPoolPercentOfHardwareThreads` | Pool size as a percentage of hardware threads. | 75 |
| `r.pso.PrecompileThreadPoolSizeMin` | Minimum threads. | 2 |
| `r.pso.PrecompileThreadPoolSizeMax` | Maximum threads. | INT_Max |

Memory note from the docs: "Each thread compiling PSOs can use up to 2 Gbs of memory, so limiting this amount might make sense for your project." On memory-tight systems, cap the pool. During gameplay, 75% of hardware threads can contend with foreground threads and cause minor frame drops; raising the value during loading and lowering it during gameplay (via your own engine code -- the docs note the engine does not support changing these at runtime out of the box) helps.

### 3. Validate and measure

```
r.PSOPrecache.Validation 2
stat PSOPrecache
```

In UE 5.9, `r.PSOPrecache.Validation` takes: `0` = disabled; `1` = lightweight tracking with high-level numbers only, minimal performance impact, usable in shipped titles; `2` = detailed tracking and logging on PSO precache misses. Then run `stat PSOPrecache` to inspect the collected stats.

The stats track Missed, Untracked, Hit, Too late, Used, and Precached per PSO group (Shader-only, Minimal, Full). The **Shader Pipeline Cache** also counts actual runtime hitches: "A PSO compilation is marked as a hitch if the compilation took longer than a certain amount of milliseconds for the runtime PSO to be compiled. The default threshold is 20 milliseconds. You can modify this with `r.PSO.RuntimeCreationHitchThreshold`, but you should keep it as small as possible." The docs note 20 ms is a high default because first hits on the driver cache can take a long time.

On a miss, UE prints a `PSO PRECACHING MISS:` block with the material, vertex factory type, mesh pass name, and shader hashes -- your starting point for debugging. In Unreal Insights, add the timers `PSOPrecache: Missed` and `PSOPrecache: Too Late` to the game frame state series for an overview of all hitches over time.

### 4. Driver-cache behavior switches

The driver-cache switches below are the UE 5.9 set:

```
D3D12.PSOPrecache.KeepLowLevel 1
r.PSOPrecache.KeepInMemoryUntilUsed 1
```

- `D3D12.PSOPrecache.KeepLowLevel` (D3D12): disables deletion of precached PSOs after compilation. By default UE deletes them to save memory ("hundreds of megabytes or even gigabytes" if not), keeping them in the compressed driver cache instead.
- `r.PSOPrecache.KeepInMemoryUntilUsed` (NVIDIA option): keeps the last N precached PSOs in memory and avoids the driver-cache performance hit. Adjust the caps with `r.PSOPrecache.KeepInMemoryGraphicsMaxNum` and `r.PSOPrecache.KeepInMemoryComputeMaxNum`. The docs recommend testing the resulting memory cost for your application.

### 5. Bundled PSO cache workflow (for developers)

When precaching alone still leaves hitches, ship a recorded cache. File types per the UE 5.9 docs: **recorded PSO caches** are `.upipelinecache` files (identified by shader bytecode SHA hashes); **stable PSO caches** are `.spc` files generated when cooking, identified by stable keys in `.shk` files (`.scl.csv` in versions before 5.x).

Setup in `DefaultEngine.ini` (or the per-platform `Engine.ini`):

```
[DevOptions.Shaders]
NeedsShaderStableKeys=true
```

In `DefaultGame.ini`:

```
[/Script/UnrealEd.ProjectPackagingSettings]
bShareMaterialShaderCode=True
bSharedMaterialNativeLibraries=True
```

Make sure `r.ShaderPipelineCache.Enabled` is set to 1. Then:

1. Run the packaged application with the `-logPSO` command line switch.
2. Play through as many paths as possible, changing graphics settings. Each run produces `rec.pipelinecache` files under `Saved/CollectedPSOs`. Collect them into one folder.
3. Cook/package your project, then copy the stable shader key (`.shk`) files from `(Project)/Saved/Cooked/(Platform)/(ProjectName)/Metadata/PipelineCaches` into the folder with your `rec.pipelinecache` files.
4. Run the commandlet (from the engine installation directory):

```
Engine\Binaries\Win64\UnrealEditor-Cmd.exe [ProjectName] -run=ShaderPipelineCacheTools expand C:\PSOCache\*.rec.upipelinecache C:\PSOCache\*.shk C:\PSOCache\[YourPrefix][ProjectName][ShaderFormatName].spc
```

5. Place the `.spc` file into `Build/[PlatformName]/PipelineCaches` (for example `Build/Windows/PipelineCaches`) and cook or package again. The cooker picks the caches up and logs the merge near the end of the cook.

Platform notes from the docs: bundled caches work on D3D12, Vulkan, Metal, and OpenGL ES (which uses "program objects" instead of PSOs), but **not D3D11**. Caches are not interchangeable between RHIs -- a D3D12-collected cache is not usable on Vulkan, so ship one cache per API you support. Compute PSOs are generated automatically at cook time (filtered by `r.ShaderPipelineCacheTools.IncludeComputePSODuringCook`), and ray-tracing PSO bundling is not supported.

### 6. Advanced Shader Delivery (Windows, Microsoft Store)

ASD moves shader compilation out of the game: you generate a State Object Database (SODB) from your cooked Windows build with the ASD Tool and submit it to the Microsoft Store, which compiles it into Precompiled Shader Databases (PSDBs) per GPU family and driver. Requirements and limits, straight from the UE 5.9 docs: Windows, D3D12 SM6 only; graphics PSOs are only included through a PSO cache, so the quality of your bundled cache determines coverage; stores only provide PSDBs for supported GPU families and a limited set of recent drivers, so keep PSO precaching and your bundled cache set up alongside it. Epic Games Store support is planned for early 2027.

### 7. For players

- **Update your GPU driver.** PSO precaching relies on the graphics driver's compressed cache, and driver updates are the single biggest lever most players control. The docs note first retrievals from these caches "can take a few milliseconds" and can be slow on certain hardware vendors.
- **Expect first-launch work.** "In most cases, the initial PSO compile time with an empty driver cache should take less than a minute on medium spec CPUs." If your first run after a driver update or game patch hitches more, that is the driver cache rebuilding -- it settles.
- **If the game exposes a console**, the cvars above (`stat PSOPrecache`, `r.PSOPrecache.Validation 1`) work the same way; whether a shipped title lets you open the console depends on the game.

## Common Failure Modes & Practical Fixes

1. **Stale caches make loading slower, not faster.** The docs are blunt: "Having stale PSOs in your cache will result in unnecessary longer loading times as those PSOs will be compiled but never used." Fix: regenerate caches after substantial content changes; collection is iterative, so you can add to a cache over time.
2. **Hitches masked by leftover driver cache during testing.** "Without it [-clearPSODriverCache], hitches may be masked by the PSO cache built by the graphics driver and left over from the previous runs." Fix: run every smoothness test with `-clearPSODriverCache`.
3. **Unrealistic core counts on big CPU test rigs.** Fix: test with `-corelimit=n` and `-processaffinity=n` (the docs recommend n=8, a typical consumer core count) so Windows schedules the game on physical cores like a real user.
4. **Memory blowout on many-core machines.** With an unbounded max thread pool, PSO compilation can run out of system memory -- each compiling thread can use up to 2 GB. Fix: set `r.pso.PrecompileThreadPoolSizeMax` or lower `r.pso.PrecompileThreadPoolPercentOfHardwareThreads`.
5. **Landscape and other meshes without a material fallback.** Landscape terrain "might not be advisable to replace with a default material or not render them." Fix: make your initial loading screen wait for outstanding precache requests -- use `FShaderPipelineCache::NumPrecompilesRemaining()` and keep the loading screen up until it reaches zero.
6. **D3D11 shipping.** Bundled PSO caches do not support D3D11. Fix: ship D3D12 (or Vulkan/Metal) if you want the full cache system.
7. **Ray tracing PSOs.** PSO precaching and ASD do not support ray tracing PSOs. Fix: budget for their compilation separately; they will not be covered by these systems.

## Downloadable Kit / Next Steps

**Project ini kit (paste into your config):**

```
; DefaultEngine.ini
[DevOptions.Shaders]
NeedsShaderStableKeys=true
r.ShaderPipelineCache.Enabled=1

; DefaultGame.ini
[/Script/UnrealEd.ProjectPackagingSettings]
bShareMaterialShaderCode=True
bSharedMaterialNativeLibraries=True
```

**Test checklist:**

1. Package, then launch with `-clearPSODriverCache -corelimit=8 -processaffinity=8`.
2. Set `r.PSOPrecache.Validation 2`, run `stat PSOPrecache`, record Missed / Too late counts.
3. Add `PSOPrecache: Missed` and `PSOPrecache: Too Late` timers in Unreal Insights.
4. If hitches remain, record a bundled cache with `-logPSO` and ship the `.spc` per RHI.
5. On Windows D3D12 SM6 builds going through the Microsoft Store, generate an SODB with the ASD Tool.

Sources: Epic Games, Unreal Engine 5.9 documentation -- "Optimizing Rendering with PSO Caches", "PSO Precaching", "Creating a Bundled PSO Cache", and "Console Variables Editor" (dev.epicgames.com/documentation/unreal-engine/), fetched 2026-12-16.

*Published by AllieCat Productions (online digital publishing & tools).*
