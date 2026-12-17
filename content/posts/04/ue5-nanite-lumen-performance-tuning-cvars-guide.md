---
title: "Unreal Engine 5 Nanite & Lumen Performance Tuning Guide: Official Scalability Settings, Visualization Modes & Gotchas"
date: "2026-12-17"
lane: "04"
slug: "ue5-nanite-lumen-performance-tuning-cvars-guide"
author: "AllieCat Productions"
description: "Tune UE5 Nanite and Lumen with documented scalability levels, viewport view modes, ray tracing tradeoffs, and CVars for 30 or 60 fps targets."
tags: ["unreal-engine-5", "nanite", "lumen", "performance-tuning", "rendering", "gamedev"]
draft: false
categories: ["Game Optimization"]
review_passes: 3
---

# Unreal Engine 5 Nanite & Lumen Performance Tuning Guide: Official Scalability Settings, Visualization Modes & Gotchas

**Settings below are checked against the official Unreal Engine 5.9 documentation on dev.epicgames.com -- all five pages listed in Sources returned HTTP 200, accessed 2026-12-17 -- with practical tuning habits labeled as UE5 optimization conventions, not Epic requirements.**

Guessing which Nanite and Lumen knobs actually move frame time burns hours on the wrong fix. This guide separates what Epic's documentation literally documents from practical convention, and leads with one copy-paste pre-ship audit you can run before every milestone build.

## Quick Copy-Paste Summary / Deliverable

### Pre-Ship Nanite & Lumen Audit Checklist

Copy-paste this and work top to bottom before a milestone build:

1. [ ] Nanite enabled on Static Meshes and Geometry Collections wherever the target platforms support it.
2. [ ] Instance counts audited: Nanite hard-locks a scene to 16 million instances, and that total includes all instances streamed in, not just the ones enabled for Nanite.
3. [ ] Material Blend Modes checked: Nanite supports Opaque and Masked; an unsupported type like Translucent gets a default material assigned plus a warning when detected.
4. [ ] World Position Offset displacement clamped so per-cluster culling stays manageable.
5. [ ] Lumen scalability target picked: Epic targets the 30 fps console budget, High targets the 60 fps console budget, Medium targets 60 fps on Switch 2 and medium spec PC, and Low disables Lumen features.
6. [ ] Console Device Profiles configured: the viewport targets 30 fps on consoles by default; for 60 fps, set the Global Illumination and Reflections quality groups to High in the device profile (for example `Platforms\PS5\Config\PS5DeviceProfiles.ini`).
7. [ ] Ray tracing method chosen deliberately: Software Ray Tracing is the fastest method and traces a single merged Global Distance Field; Hardware Ray Tracing is the higher-quality option Epic recommends as the console default at both 30 and 60 fps, but costs more and is sensitive to large amounts of instancing.
8. [ ] Reflection defaults checked: default reflection bounces = 1, meaning a single reflection ray with no secondary reflections in mirror-like surfaces; surfaces with roughness in the 0.2 to 0.4 range can use `r.Lumen.Reflections.RadianceCache=1`.
9. [ ] Interior lighting sanity pass: Skylight Leaking tuned so indoor areas do not go fully black.
10. [ ] Visual pass run in-engine: Performance Overview and Dedicated Reflection Rays view modes from the Level Viewport's View Modes menu, plus the Nanite Triangles, Nanite Overdraw, and Nanite Cluster visualizations in the editor.

### Copy-paste CVar block

Every name below appears literally on the fetched Epic pages. The pages write them in three different syntaxes, so they are split into three labeled groups -- paste each group in the form shown:

**Group 1 -- console-variable form, space-separated value exactly as written on the Epic pages:**

```text
r.RayTracing.Nanite.Mode 1
r.Lumen.FinalGatherMethod 0
```

**Group 2 -- equals form exactly as written on the Epic pages; `r.GBufferDiffuseSampleOcclusion=1` is documented for the `[SystemSettings]` section of DefaultEngine.ini:**

```text
r.Lumen.Reflections.RadianceCache=1
r.GBufferDiffuseSampleOcclusion=1
```

**Group 3 -- bare CVar names; the pages document the names without a fixed value, so set a value that matches your scalability target:**

```text
r.Lumen.Reflections.MaxRoughnessToTraceClamp
r.Lumen.HardwareRayTracing.MaxIterations
r.LumenScene.DirectLighting.UpdateFactor
r.LumenScene.Radiosity.UpdateFactor
r.LumenScene.DirectLighting.MaxLightsPerTile
```

What each one does, per the documentation:

- `r.RayTracing.Nanite.Mode 1` -- experimental initial support for native ray-tracing of Nanite meshes; preserves all detail while using significantly less GPU memory than zero-error Fallback Meshes.
- `r.Lumen.FinalGatherMethod 0` -- selects the Irradiance Field Gather final gather, which places World Space Radiance Cache probes around pixels.
- `r.Lumen.Reflections.RadianceCache=1` -- enables reflection radiance caching for roughness in the 0.2 to 0.4 range.
- `r.Lumen.Reflections.MaxRoughnessToTraceClamp` -- clamps the roughness-to-trace threshold from scalability settings; pixels below the threshold trace dedicated reflection rays.
- `r.Lumen.HardwareRayTracing.MaxIterations` -- limits BVH traversal iterations; terminated rays are treated as fully occluded.
- `r.LumenScene.DirectLighting.UpdateFactor` and `r.LumenScene.Radiosity.UpdateFactor` -- set the fraction of the surface cache updated every frame, separately for direct and indirect lighting.
- `r.LumenScene.DirectLighting.MaxLightsPerTile` -- controls lights per surface cache tile; Lumen Scene Lighting selects a small subset of the most important lights per tile, so cost is less sensitive to the total number of lights in the scene.
- `r.GBufferDiffuseSampleOcclusion=1` -- set in the [SystemSettings] section of DefaultEngine.ini, then restart the editor, to use Material Bent Normal Maps with Lumen.

## Exact Configuration / Step-by-Step Walkthrough

### Feature/Scalability Reference Table

| Feature / Setting | Documented behavior |
|---|---|
| Nanite geometry model | Meshes are broken into hierarchical clusters of triangle groups at import; clusters are swapped on the fly at varying levels of detail based on the camera view and connect without cracks; data is streamed in on demand |
| Nanite component types | Static mesh, Skeletal mesh, Instanced static mesh, Spline mesh, Hierarchical instanced static mesh, Geometry collection, Foliage painter, Landscape grass |
| Nanite instance cap | Hard-locked to 16 million instances per scene; only instances streamed in are counted towards the total |
| Nanite good candidates | Many triangles (or triangles that will be very small on screen), many instances in the scene, major occluder of other Nanite geometry, casts shadows using Virtual Shadow Maps; a sky sphere is the typical exception |
| Nanite materials | Blend Mode Opaque and Masked supported; unsupported types get a default material plus a warning; Mesh Decals not supported (they require Translucent); Wireframe checkbox not supported |
| Nanite WPO | Supported but limited: WPO meshes split into smaller clusters with individual bounds, culled individually on the GPU; clamp the displacement amount to manage how many clusters are culled |
| Nanite rendering exclusions | View-specific filtering using Minimum Screen Radius Distance culling, Forward Rendering, Stereo rendering for Virtual Reality, MSAA, Lighting Channels, and ray-tracing against Nanite meshes (native ray tracing is experimental via `r.RayTracing.Nanite.Mode 1`) |
| Nanite Fallback Mesh | Used by default for Nanite-enabled meshes; lower the Fallback Relative Error parameter in the Static Mesh Editor to use more of the source mesh's triangles |
| Nanite visualization | The Nanite Triangles visualization is named on the page; the Nanite Overdraw visualization shows how stacked surfaces are being rendered, with brighter areas meaning more overdraw, and the docs call the Overdraw visualization the most effective way to find issues of overdraw; the Nanite Cluster visualization gives a clearer look at how the Preserve Area setting redistributes lost area; some visualization view modes do not yet support displaying Nanite meshes; viewing normals and UVs in the Static Mesh editor can cause problems with editor performance on highly detailed geometry |
| Lumen scalability levels | Epic targets the 30 fps console budget; High targets the 60 fps console budget; Medium targets 60 fps on Switch 2 and medium spec PC; Low disables Lumen features; Cinematic targets Movie Render Queue |
| Lumen viewport default | The viewport targets 30 fps on consoles by default; set the Global Illumination and Reflections quality groups to High in console Device Profiles to target 60 fps |
| Software Ray Tracing | The fastest tracing method in Lumen; traces a single merged Global Distance Field; recommended for games that cannot afford Hardware Ray Tracing or as a fallback for GPUs without it |
| Hardware Ray Tracing | Improved quality; recommended as the default option on consoles for both 30 and 60 fps; more expensive than Software Ray Tracing and sensitive to large amounts of instancing, so it needs careful scene optimization |
| Reflection lighting modes | Surface Cache is the default for best performance; Hit Lighting for Reflections is higher quality; with Hardware Ray Tracing, HW RT overrides the project's Ray Lighting Mode |
| Reflection bounces | Default is 1: a single reflection ray with no secondary reflections in mirror-like surfaces |
| Skylight Leaking | Controls what fraction of the Sky Light intensity is allowed to leak; useful as an art direction knob to keep indoor areas from going fully black; has Tint Color and Full Skylight Leaking Distance controls |
| Two-Sided Foliage | Shading model solved by gathering lighting from the backface and scattering it through the leaf, attenuated by the material's Subsurface Color; pixels using Two Sided Foliage or Subsurface shading are treated as foliage with an independent roughness threshold |
| Translucency | Mirror reflections on the frontmost layer of translucent surface materials; Single Layer Water materials supported with reflections forced to mirror; High Quality Translucency Reflections puts other layers on the Radiance Cache method; Ray Traced Translucent Refractions available with Hardware Ray Tracing |
| Lumen view modes | Performance Overview and Dedicated Reflection Rays (Level Viewport, View Modes menu); Buffer Visualization Ambient Occlusion (Material Ambient Occlusion is not visible when using this mode) |

### Step-by-step: retargeting a console build from 30 fps to 60 fps

1. Set the Global Illumination and Reflections quality groups to High in the console Device Profiles. Profiles live under the project's Platforms folder -- for example `[ProjectName]\Platforms\PS5\Config\PS5DeviceProfiles.ini`.
2. Keep the documented budget mapping in mind: Epic is the 30 fps console budget, High is the 60 fps console budget, and Medium targets 60 fps on Switch 2 and medium spec PC.
3. Verify in-engine with the Performance Overview view mode before trusting the numbers. Practical UE5 convention, not an Epic requirement: because the viewport defaults to 30 fps on consoles, a 60 fps project should be checked explicitly at the higher target rather than assumed.

### Step-by-step: choosing Software vs Hardware Ray Tracing

1. Pick Software Ray Tracing when the target hardware cannot afford Hardware Ray Tracing -- it is the fastest tracing method in Lumen and traces a single merged Global Distance Field.
2. Pick Hardware Ray Tracing for the quality gain; the docs recommend it as the default option on consoles for both 30 and 60 fps.
3. On heavily instanced scenes, expect Hardware RT cost to climb with instance counts and optimize the scene; on consoles you can cap BVH traversal with `r.Lumen.HardwareRayTracing.MaxIterations`.
4. For rough surfaces in the 0.2 to 0.4 range, enable `r.Lumen.Reflections.RadianceCache=1` so reflections are lit through the radiance cache instead of dedicated rays.

## Common Failure Modes & Practical Fixes

| Failure Mode | Practical Fix | Source |
|---|---|---|
| Translucent foliage or meshes silently lose their material on Nanite | Check Blend Mode before shipping: Opaque and Masked are supported, and unsupported types get a default material plus a warning -- audit the warning list, not just the viewport | This guide |
| Dense masked foliage overdraw tanks Nanite frame time | Budget foliage separately: Nanite Foliage systems exist for dense, highly detailed foliage at scale, pixels using Two Sided Foliage or Subsurface shading get an independent roughness threshold, and reflection rays on foliage are often hard to see -- inspect reflection rays with the Dedicated Reflection Rays view mode and stacked-surface overdraw with the Nanite Overdraw visualization, which the docs call the most effective way to find issues of overdraw | This guide |
| Lumen noise and light leaking around thin or single-sided walls | Tune Skylight Leaking (fraction, Tint Color, Full Skylight Leaking Distance) so interiors do not go fully black. Practical convention, not an Epic requirement: give thin divider walls real thickness or two-sided treatment instead of relying on one surface | This guide |
| Unexpected Hardware vs Software Ray Tracing cost | Hardware RT is the quality default on consoles but costs more and is sensitive to heavy instancing; Software RT is the fastest fallback. Cap BVH iterations with `r.Lumen.HardwareRayTracing.MaxIterations` when hardware rays run long | This guide |
| Nanite fallback mesh surprises | The Fallback Mesh is used by default; lower the Fallback Relative Error parameter in the Static Mesh Editor to pull more source triangles into the fallback. Experimental native ray tracing via `r.RayTracing.Nanite.Mode 1` uses significantly less GPU memory than zero-error fallback meshes | This guide |
| Mirror-like surfaces look flat or single-bounce | Default reflection bounces = 1: a single reflection ray with no secondary reflections in mirror-like surfaces. Raise bounces deliberately and watch the cost | This guide |
| Editor stutters on ultra-detailed static meshes | Some visualization view modes do not yet support displaying Nanite meshes, and viewing normals and UVs on highly detailed geometry can hurt editor performance -- use the editor view modes selectively | This guide |
| WPO displacement explodes cluster counts | Clamp the displacement amount: WPO meshes split into smaller clusters that cull individually on the GPU, so unclamped displacement multiplies culling work | This guide |

## Downloadable Kit / Next Steps

- Console device profiles: edit the ini under `[ProjectName]\Platforms\[Console]\Config\` (for example PS5DeviceProfiles.ini) to move quality groups between the documented 30 fps and 60 fps budgets.
- Bent normal maps with Lumen: set `r.GBufferDiffuseSampleOcclusion=1` under `[SystemSettings]` in DefaultEngine.ini and restart the editor. The docs' caveat: bent normal maps are significantly more expensive than Material Ambient Occlusion with little visual improvement.
- View modes menu: Level Viewport > View Modes. Performance Overview, Dedicated Reflection Rays, and Buffer Visualization Ambient Occlusion are the Lumen view modes named on the cited Lumen pages; the Nanite Triangles, Nanite Overdraw, and Nanite Cluster visualizations are named on the cited Nanite pages and the linked Working with Nanite-Enabled Content page.

## Sources (accessed 2026-12-17, all HTTP 200)

- https://dev.epicgames.com/documentation/en-us/unreal-engine/nanite-virtualized-geometry-in-unreal-engine -- Nanite clusters, 16-million instance cap, materials, WPO, Fallback Mesh, `r.RayTracing.Nanite.Mode 1`, Nanite Triangles visualization
- https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-performance-guide-for-unreal-engine -- scalability budgets, Software vs Hardware Ray Tracing, `r.Lumen.FinalGatherMethod 0`, `r.Lumen.Reflections.RadianceCache=1`, `r.Lumen.HardwareRayTracing.MaxIterations`, `r.LumenScene.DirectLighting.UpdateFactor`/`Radiosity.UpdateFactor`/`MaxLightsPerTile`, `r.Lumen.Reflections.MaxRoughnessToTraceClamp`, Performance Overview and Dedicated Reflection Rays view modes
- https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-global-illumination-and-reflections-in-unreal-engine -- Surface Cache vs Hit Lighting for Reflections, reflection bounces, Skylight Leaking, Two-Sided Foliage, `r.GBufferDiffuseSampleOcclusion=1`, Buffer Visualization Ambient Occlusion view mode
- https://dev.epicgames.com/documentation/unreal-engine/working-with-naniteenabled-content -- linked from the Nanite page; names the Nanite Overdraw and Nanite Cluster visualizations
- https://dev.epicgames.com/documentation/en-us/unreal-engine/viewport-modes-in-unreal-engine -- official View Modes reference (Lit, Unlit, Wireframe, Buffer Visualization buffers, Landscape Visualizers, Exposure)

*Published by AllieCat Productions (online digital publishing & tools).*
