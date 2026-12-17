---
title: "Unreal Engine 5 Virtual Shadow Maps, TSR & Scalability Groups: Documented CVars, Cache Invalidation & Tuning Guide"
date: "2026-12-17"
lane: "04"
slug: "ue5-virtual-shadow-maps-tsr-scalability-performance-guide"
author: "AllieCat Productions"
description: "Tune UE5 with documented VSM page caching, cache invalidation causes, TSR history controls, and scalability group levels from Epic's official docs."
tags: ["unreal-engine-5", "virtual-shadow-maps", "temporal-super-resolution", "performance-tuning", "rendering", "gamedev"]
draft: false
categories: ["Game Optimization"]
review_passes: 3
---

# Unreal Engine 5 Virtual Shadow Maps, TSR & Scalability Groups: Documented CVars, Cache Invalidation & Tuning Guide

Everything below is checked against the official Unreal Engine documentation on dev.epicgames.com (all three pages listed in Sources, accessed 2026-12-17). Practical tuning habits are labeled as UE5 optimization conventions, not Epic requirements.

Guessing which shadow, upscaling, and scalability knobs actually move frame time burns hours on the wrong fix. This guide separates what Epic's documentation literally says from practical convention, and leads with one copy-paste baseline you can drop into a project before every milestone build.

## Quick Copy-Paste Summary / Deliverable

### Baseline configuration block

The console variables below all appear in the official Epic Games documentation (see Sources). Epic writes them across three syntaxes (console form, `BaseScalability.ini` sections, and per-group config snippets), so each block is labeled with the form the docs use. Placing the first block in `DefaultEngine.ini` under a `[SystemSettings]` section is a UE5 optimization convention, not a documented requirement.

**Console / `[SystemSettings]` form:**

```ini
r.Shadow.Virtual.Enable=1
r.AntiAliasingMethod=4
r.ScreenPercentage=100
r.Shadow.Virtual.Stats=1
```

**`BaseScalability.ini` anti-aliasing section, exactly as written on the TSR page:**

```ini
[AntiAliasingQuality@3]
r.FXAA.Quality=4
r.TemporalAA.Quality=2
r.TSR.History.R11G11B10=1
r.TSR.History.ScreenPercentage=200
r.TSR.History.UpdateQuality=3
r.TSR.ShadingRejection.Flickering=1
r.TSR.RejectionAntiAliasingQuality=2
r.TSR.Resurrection=1
```

### Console diagnostic checklist

Copy-paste this and work top to bottom before a milestone build:

1. [ ] Virtual Shadow Maps on: `r.Shadow.Virtual.Enable=1`.
2. [ ] Cache invalidation audit run first -- Epic's documented order is explicit: "Decreasing cache invalidations is best done by first visualizing the invalidations, then finding and reducing the things causing them."
3. [ ] `r.Shadow.Virtual.Stats` turned on while inspecting shadow page load.
4. [ ] TSR history settings checked: `r.TSR.History.ScreenPercentage`, `r.TSR.History.UpdateQuality`, and `r.TSR.History.R11G11B10`.
5. [ ] Flickering controls checked on high-complexity geometry: `r.TSR.ShadingRejection.Flickering`, plus its `.Period`, `.FrameRateCap`, and `.MaxParallaxVelocity` sub-controls.
6. [ ] Resolution scale set deliberately: `r.ScreenPercentage` "takes in a value from 10-100 with -1 also equaling 100%."
7. [ ] Scalability groups mapped: Shadows via `sg.ShadowQuality` (Low = 0, Epic = 3), anti-aliasing via `sg.AntiAliasingQuality` (0 = Low, 1 = Medium, 2 = High, 3 = Epic, and 4 = Cinematic qualities).
8. [ ] Visualizations run in-engine: the ShadowCasters and Virtual Shadow Map view modes, Coarse Pages visualization, and `r.TSR.Visualize`.

## Virtual Shadow Maps: Page Caching and Invalidation

Virtual Shadow Maps allocate shadow map pages on demand. Per the VSM documentation: "The pages are cached between frames unless they are invalidated by moving objects or light, which further improves performance."

The page also documents what VSM does not inherit from Nanite: "Nanite does not support many of the Stationary Light shadowing techniques, such as pre-shadows and per-object (or Inset) shadows."

### Common sources of cache page invalidations

The documentation lists the invalidation triggers directly:

- "Any light movement or rotation will invalidate all cached pages for that light"
- "Geometry that casts shadows moving, or being added or removed from the scene will invalidate any pages that overlap it" -- the sentence continues into the per-primitive class below.
- Materials that displace geometry without moving the primitive: "Geometry using materials that may modify mesh positions, such as World Position Offset (WPO) or Pixel Depth Offset (PDO)." The docs note this triggers invalidation "even though it does not actually move."

### Per-primitive invalidation control

Each shadow-casting primitive carries a Shadow Cache Invalidation Behavior option. The documented options:

- **Auto** (default): "Invalidates based on World Position Offset material and transform changes."
- **Always**: "Always invalidate shadows, can be used to flag a primitive" whose WPO motion is otherwise invisible to the invalidation system -- practical reading: flag anything whose material displaces vertices every frame.
- **Rigid**: "Suppress invalidations that would otherwise be generated by, for example, World Position Offset."
- **Static**: "In addition to the Rigid behavior, also suppress invalidations due to transform changes. Add/Remove still triggers invalidations. If the primitive is moved or animated, the visual result is undefined."

The documented workflow: "Decreasing cache invalidations is best done by first visualizing the invalidations, then finding and reducing the things causing them." The VSM page also covers Deformation and Foliage handling, disabling mesh deformation at a distance, separate static caching, moving lights, and coarse pages.

### Cache visualization modes

The page documents these visualization entries: ShadowCasters ("Enables the ShadowCasters visualization"), ShadowMap ("Enables the Virtual Shadow Map visualization"), and the `r.Shadow.Virtual.Visualize.*` family below. Coarse Pages has its own section on the same page.

## r.Shadow.Virtual.* CVar Reference

All names appear literally on the VSM page. The right column is a paraphrase from the CVar names and surrounding doc text -- labeled as convention where the docs do not spell out a default.

| CVar | What it controls |
|---|---|
| `r.Shadow.Virtual.Enable` | Master switch for Virtual Shadow Maps |
| `r.Shadow.Virtual.Cache` | Page cache control |
| `r.Shadow.Virtual.MaxPhysicalPages` | Cap on physically allocated shadow pages |
| `r.Shadow.Virtual.Stats` | Statistics output for shadow page work |
| `r.Shadow.Virtual.Visualize` | Base visualization toggle |
| `r.Shadow.Virtual.Visualize.Advanced` | Advanced visualization overlay |
| `r.Shadow.Virtual.Visualize.Layout` | Layout choice for the VSM visualization (full screen, thumbnail, split-screen) |
| `r.Shadow.Virtual.Visualize.LightName` | Per-light name overlay |
| `r.Shadow.Virtual.Visualize.DumpLightNames` | Dump light names for the overlay |
| `r.Shadow.Virtual.Visualize.NextLight` / `.PrevLight` | Step through lights in the visualization |
| `r.Shadow.Virtual.Visualize.ShowCachedPagesOnly` | Show only cached pages |
| `r.Shadow.Virtual.Clipmap.FirstLevel` / `.FirstCoarseLevel` | Clipmap level entry points |
| `r.Shadow.Virtual.Clipmap.LastLevel` / `.LastCoarseLevel` | Clipmap level exit points |
| `r.Shadow.Virtual.MarkCoarsePagesDirectional` / `.MarkCoarsePagesLocal` | Coarse page marking per light class |
| `r.Shadow.Virtual.MarkPixelPagesMipModeLocal` | Pixel page Mip mode marking for local lights |
| `r.Shadow.Virtual.MaxDOFResolutionBias` | Resolution bias cap for depth-of-field work |
| `r.Shadow.Virtual.NormalBias` | Normal bias for shadow rendering |
| `r.Shadow.Virtual.OnePassProjection` | Single-pass projection mode |
| `r.Shadow.Virtual.ResolutionLodBiasDirectional` / `.DirectionalMoving` | LOD bias for directional lights, static and moving |
| `r.Shadow.Virtual.ResolutionLodBiasLocal` / `.LocalMoving` | LOD bias for local lights, static and moving |
| `r.Shadow.Virtual.SMRT.MaxRayAngleFromLight` | Shadow map ray tracing angle cap |
| `r.Shadow.Virtual.SMRT.RayCountDirectional` / `.RayCountLocal` | Ray counts per light class |
| `r.Shadow.Virtual.SMRT.RayLengthScaleDirectional` | Ray length scale for directional lights |
| `r.Shadow.Virtual.SMRT.SamplesPerRayDirectional` / `.SamplesPerRayLocal` | Samples per ray per light class |
| `r.Shadow.Virtual.TranslucentQuality` | Translucent shadow quality |
| `r.Shadow.Virtual.UseFarShadowCulling` | Far shadow culling toggle |

The VSM page also documents Penumbra handling (Controlling Penumbra Shadow Quality, Penumbra Size Limits, Inconsistent Penumbra), Clipmaps for Directional Light, and Local Lights Caching as separate sections.

## Temporal Super Resolution (TSR)

Per the TSR page, TSR's documented benefits: "Rendered frames approach the quality of native 4K with input resolutions as low as 1080p. Less "ghosting" artifacts against high-frequency backgrounds than was visible with Unreal Engine 4's default anti-aliasing method, Temporal Anti-Aliasing. Reduced flickering on geometry with high complexity, such as those rendered with Nanite. Supports Dynamic Resolution scaling on console platforms." It runs on hardware supporting D3D11, D3D12, Vulkan, Metal, PlayStation 5, and Xbox Series S | X.

### Cost and screen percentage

Measured on the Valley of the Ancient sample project, the page gives these figures: "~0.79ms at r.ScreenPercentage=100" versus "~0.43ms at r.ScreenPercentage=50." The parallax heuristic "depends on the depth and velocity buffer rather than the scene color and translucency of the frame" -- so a missing or noisy velocity buffer shows up as parallax artifacts before it shows up anywhere else.

The documented comparison setup: "TSR with Epic scalability (r.AntiAliasingMethod=4, sg.AntiAliasingQuality=3) and Screen Percentage at 50%."

### Scalability group mapping

The page states it directly: "you can use the console to set the anti-aliasing scalability group with sg.AntiAliasingQuality, where 0 = Low, 1 = Medium, 2 = High, 3 = Epic, and 4 = Cinematic qualities." The TSR page also points to `BaseScalability.ini` in the `[Unreal Engine Root]/Engine/Config` folder as the source of the per-level settings: the page says the file contains listings of all scalability group settings.

### r.TSR.* CVar reference

All names appear literally on the TSR page. `r.TSR.AplhaChannel` is spelled that way on the page (Epic's spelling on the docs page, kept verbatim).

| CVar | What it controls |
|---|---|
| `r.AntiAliasingMethod` | Anti-aliasing method selector; TSR with Epic scalability uses `=4` |
| `r.ScreenPercentage` | Internal resolution scale; 10-100, with -1 also equaling 100% |
| `r.TSR.History.R11G11B10` | History buffer format (R11G11B10 float) |
| `r.TSR.History.ScreenPercentage` | History resolution relative to screen percentage |
| `r.TSR.History.UpdateQuality` | Quality of history updates |
| `r.TSR.History.Metadata` | History metadata handling |
| `r.TSR.UpdateHistory` | History update toggle |
| `r.TSR.ShadingRejection.SampleCount` | Samples used for shading rejection |
| `r.TSR.ShadingRejection.ExposureOffset` | Exposure offset for rejection tests |
| `r.TSR.ShadingRejection.Flickering` | Flickering rejection toggle |
| `r.TSR.ShadingRejection.Flickering.AdjustToFrameRate` | Adapt flickering tests to frame rate |
| `r.TSR.ShadingRejection.Flickering.FrameRateCap` | Frame rate cap for flickering tests |
| `r.TSR.ShadingRejection.Flickering.MaxParallaxVelocity` | Max parallax velocity for flickering tests |
| `r.TSR.ShadingRejection.Flickering.Period` | Period for flickering tests |
| `r.TSR.ShadingRejection.TileOverscan` | Tile overscan for rejection |
| `r.TSR.RejectionAntiAliasingQuality` | Rejection quality tied to AA scalability |
| `r.TSR.ReprojectionField` | Reprojection field control (enabled by default on high, epic, and cinematic AA groups) |
| `r.TSR.Resurrection` / `.PersistentFrameCount` / `.PersistentFrameInterval` | Re-insertion of disoccluded history |
| `r.TSR.Velocity.WeightClampingSampleCount` | Velocity weight clamping samples |
| `r.TSR.Velocity.WeightClampingPixelSpeed` | Velocity weight clamping pixel speed |
| `r.TSR.Visualize` | TSR visualization toggle |
| `r.TSR.WaveOps` / `r.TSR.WaveSize` | Wave ops in the shading rejection heuristics (speeds up convolutions; disabled on SPIR-V/Vulkan); WaveSize override |
| `r.TSR.AsyncCompute` | Asynchronous compute mode |
| `r.TSR.ForceSeparateTranslucency` | Force separate translucency pass |
| `r.TSR.16BitVALU` (+ `.AMD` / `.Intel` / `.Nvidia`) | 16-bit VALU paths per vendor |
| `r.TSR.AplhaChannel` | Alpha channel handling (Epic's spelling on the docs page) |

## Scalability Groups and BaseScalability.ini

### Shadows

The scalability page documents the mapping. In its words: "The Scalability Groups > Shadows option adjusts the quality of dynamic shadows in accordance with the settings found in the BaseScalability.ini file" -- that file sits in the engine install at [UE_InstallPath]/Engine/Config. Also on the page: "The Low setting equates to sg.ShadowQuality 0 and Epic to sg.ShadowQuality 3." The page's own example: "sg.ShadowQuality set from 0 on the left to 3 on the right."

Documented config snippet fragments for the shadow settings: `r.LightFunctionQuality=0`, `r.ShadowQuality=0`, `r.Shadow.CSM.MaxCascades=1`, and `r.Shadow.MaxResolution` appear in the Low-level listings.

### The other groups on the page

The page documents `sg.ShadowQuality`, `sg.EffectsQuality`, `sg.PostProcessQuality`, and `sg.TextureQuality` explicitly, plus resolution and distance behavior:

- **Resolution Scale**: "Unreal Engine can render a scene in lower resolution and scale the image up to the target resolution. As 2D User interfaces usually cost less performance and suffer more from lower resolution, Unreal Engine does not apply this technique to UI." It also notes: "Having a softer input image helps the up-sampling step. This means this scalability options benefits from another scalability option: the anti-aliasing quality." Access is via `r.ScreenPercentage`, "from 10-100 with -1 also equaling 100%."
- **View Distance**: "Objects can be culled based on their distance to the viewer. By default, all objects are not distance culled (desired max draw distance of 0)."
- **Material Quality Level**: "sets the global material quality setting. Materials can use the Quality Switch Material Expression node to disable some expensive Material parts that have a minor effect on the final look."
- Quality level names Low, Medium, High, and Epic appear across the page; the TSR page adds Cinematic as level 4.

The Post Processing group snippet on the page includes `r.MotionBlurQuality=4`, `r.BlurGBuffer=-1`, `r.AmbientOcclusionLevels=3`, `r.AmbientOcclusionRadiusScale=1.0`, and `r.DepthOfFieldQuality=2`. The foliage listings use sections like `[FoliageQuality@0]` with `foliage.DensityScale=0` and `grass.DensityScale=0`.

## Common Failure Modes

| Failure mode | Documented cause | Practical fix (convention) |
|---|---|---|
| VSM cache thrashing -- pages redraw every frame | Moving or rotating lights invalidate all cached pages for that light; moving or added/removed shadow casters invalidate overlapping pages | Keep directional lights static where possible; audit with the invalidation visualization before touching CVars |
| WPO foliage or animated meshes thrash the cache | "Geometry using materials that may modify mesh positions, such as World Position Offset (WPO) or Pixel Depth Offset (PDO)" triggers invalidation "even though it does not actually move" | Set the primitive's Shadow Cache Invalidation Behavior deliberately (Auto, Always, Rigid, or Static), disable mesh deformation at a distance per the VSM page, and reduce per-frame WPO amplitude on far foliage |
| TSR ghosting or shimmering on fine detail | The parallax heuristic depends on the depth and velocity buffer rather than scene color; low `r.ScreenPercentage` shrinks the working resolution | Verify velocity buffers render correctly first, then raise `r.ScreenPercentage` toward 100 if the frame budget allows |
| Flickering on high-complexity geometry | TSR reduces but does not eliminate it; `r.TSR.ShadingRejection.Flickering.*` controls the rejection tests | Tune `r.TSR.ShadingRejection.Flickering.Period`, `.FrameRateCap`, and `.MaxParallaxVelocity`; check `.AdjustToFrameRate` when frame rate swings |
| Disoccluded areas pop back late | History re-insertion is controlled by `r.TSR.Resurrection` and its frame count/interval CVars | Adjust `r.TSR.Resurrection.PersistentFrameCount` / `.PersistentFrameInterval` rather than raising history quality blindly |
| Scalability overrides fight project defaults | Per-level settings live in `BaseScalability.ini` under `[UE_InstallPath]/Engine/Config` (engine install) while project settings live in the project's own config | Decide which file owns each group, then edit only that one; the docs tie each quality level to specific `r.*` values inside those sections |

## Sources

- [Virtual Shadow Maps in Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/virtual-shadow-maps-in-unreal-engine) -- accessed 2026-12-17
- [Temporal Super Resolution in Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/temporal-super-resolution-in-unreal-engine) -- accessed 2026-12-17
- [Scalability Reference for Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/scalability-reference-for-unreal-engine) -- accessed 2026-12-17

*Published by AllieCat Productions (online digital publishing & tools).*
