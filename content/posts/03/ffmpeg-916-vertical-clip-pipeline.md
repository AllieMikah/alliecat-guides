---
title: 'FFmpeg Vertical 9:16 Gaming Clip Pipeline: Crop, Loudness Normalization &
  6-Up Contact Sheets'
date: '2026-12-16'
lane: '03'
slug: ffmpeg-916-vertical-clip-pipeline
author: AllieCat Productions
description: 'Build a vertical 9:16 gaming clip pipeline with FFmpeg: crop and scale
  to 1080x1920, two-pass loudnorm to -14 LUFS, and 6-up QC contact sheets.'
tags:
- ffmpeg
- video-editing
- streaming
- loudness-normalization
- h264
draft: false
categories:
- Creator Workflows
review_passes: 3
permalink: bella-brain/blog-publish-repo/content/posts/03/ffmpeg-916-vertical-clip-pipeline
---

# FFmpeg Vertical 9:16 Gaming Clip Pipeline: Crop, Loudness Normalization & 6-Up Contact Sheets

This guide turns a 16:9 recording into a vertical 9:16 clip in three commands: crop and scale to 1080x1920 with square pixels, normalize loudness to a -14 LUFS integrated target with -1.5 dBTP true-peak headroom using two-pass `loudnorm`, and render a 6-up contact sheet for quick quality control. Everything below comes from the official FFmpeg filter and encoding documentation (accessed 2026-12-16).

## Quick Copy-Paste Summary / Deliverable

**Command 1 — crop, scale, square pixels, web-ready encode:**

```bash
ffmpeg -i input.mp4 -vf "crop=trunc(ih*9/16/2)*2:ih,scale=1080:1920,setsar=1" -c:v libx264 -crf 20 -pix_fmt yuv420p -movflags +faststart vertical.mp4
```

- `crop=trunc(ih*9/16/2)*2:ih` keeps the full input height and trims the width to a 9:16 ratio; the `trunc(ih*9/16/2)*2` form evaluates to an even pixel count (on a 1080-tall source: trunc(303.75)*2 = 606), which keeps yuv420p chroma alignment clean. Unset `x`/`y` default to centering the crop window.
- `scale=1080:1920` resizes via libswscale; the scale filter forces the output display aspect ratio to match the input by adjusting the output sample aspect ratio, which is why `setsar=1` follows it.
- `setsar=1` sets the sample aspect ratio to 1:1 (square pixels) so players show the intended geometry.
- `-pix_fmt yuv420p` forces the widely compatible 8-bit pixel format, and `-movflags +faststart` moves the MP4 index to the front of the file so playback can begin before the full download finishes.

**Command 2 — two-pass loudness normalization to -14 LUFS / -1.5 dBTP:**

Pass 1 (measure):

```bash
ffmpeg -i vertical.mp4 -af "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json" -f null -
```

The JSON block prints `input_i`, `input_tp`, `input_lra`, and `input_thresh`; these map to the `measured_I`, `measured_TP`, `measured_LRA`, and `measured_thresh` options in pass 2. Read them from the pass-1 output, then feed them back:

```bash
ffmpeg -i vertical.mp4 -c:v copy -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=-23.4:measured_TP=-3.1:measured_LRA=6.2:measured_thresh=-33.5:offset=0.00:linear=true,aresample=48000" -c:a aac -b:a 192k -movflags +faststart loud.mp4
```

The four values baked into the command above (-23.4 / -3.1 / 6.2 / -33.5) are illustrative placeholders — replace them with your own pass-1 numbers. `-c:v copy` streams the video through untouched so Command 1's encode is not repeated, and `-movflags +faststart` keeps the MP4 index at the front of the file. `I` sets the integrated loudness target (range -70.0 to -5.0), `TP` the maximum true peak (range -9.0 to +0.0), and `LRA` the loudness range target (range 1.0 to 50.0). With `linear=true`, loudnorm scales the source audio linearly instead of dynamically; all four `measured_*` values must be specified, the target LRA must not be lower than the source LRA, and the loudness change must not push the true peak past the target TP.

**Command 3 — 6-up QC contact sheet:**

```bash
ffmpeg -i loud.mp4 -vf "fps=1/10,tile=3x2" -frames:v 1 sheet.png
```

`fps=1/10` converts to a constant frame rate of one sampled frame per 10 seconds (duplicating or dropping frames as needed), so a ~60-second clip yields exactly the six frames that fill the 3x2 grid; `tile=3x2` lays frames out in a grid of 3 columns by 2 rows — six cells; `-frames:v 1` keeps only the first sheet. Shorter clips need a tighter interval: a 20-second Short sampled at `fps=1/10` yields only 2 frames (4 empty cells), so use `fps=1/3` or `fps=6/<seconds>` instead. Tune the `fps` interval to cover the clip you care about.

## Exact Configuration / Step-by-Step Walkthrough

1. Confirm the source geometry, then crop to 9:16. The crop filter accepts `w`/`out_w` (defaults to input width `iw`), `h`/`out_h` (defaults to `ih`), and the `x`/`y` offsets of the crop window's edges. `crop=trunc(ih*9/16/2)*2:ih` derives the width from the input height, so a 1920x1080 source crops to a centered 606-pixel-wide strip (trunc(303.75)*2) that `scale=1080:1920` then upscales to full vertical HD. The width is even by construction, which keeps yuv420p chroma alignment clean on both 16:9 and non-16:9 sources.
2. Force square pixels with `setsar=1`. The setdar/setsar filter sets the sample aspect ratio directly (for example `setsar=sar=10/11`); setting it to 1 removes any anamorphic scaling so 1080x1920 displays as intended.
3. Encode video with `-c:v libx264 -crf 20 -pix_fmt yuv420p -movflags +faststart`. The x264 wrapper reports the active pixel format in the ffmpeg console output (yuv420p for 8-bit); 8-bit is more common among distributors. Faststart moves file information to the beginning so browser playback starts before the full download; video services like YouTube recommend it because it lets them begin re-encoding before uploads complete.
4. Measure loudness with pass 1 of `loudnorm` (`-f null -` discards the video and prints the measured values). EBU R128 normalization supports both single-pass and double-pass modes and can target integrated loudness, LRA, and maximum true peak; in dynamic mode the audio stream is upsampled to 192 kHz to detect true peaks accurately, so set the output rate explicitly with `-ar` or an `aresample` filter stage (the pass-2 command above uses `aresample=48000`).
5. Re-run with `linear=true` and the measured values for a linear, dynamics-preserving normalization; add `offset` gain if you need to shift the result before the true-peak limiter.
6. Render the contact sheet with `fps` plus `tile`. `tile` composites successive frames into a grid (default layout 6x5, cells up to UINT_MAX), with `margin` and `padding` options for borders between tiles.

## Common Failure Modes & Practical Fixes

| Problem | Fix | Source |
|---|---|---|
| Clip looks stretched or squashed after scaling | Append `setsar=1` so the sample aspect ratio is 1:1 | ffmpeg.org/ffmpeg-filters.html, setdar/setsar (accessed 2026-12-16) |
| Two-pass loudnorm falls back to dynamic mode | Specify all four `measured_*` values, keep target LRA at or above source LRA, and keep the loudness change from exceeding target TP | ffmpeg.org/ffmpeg-filters.html, loudnorm (accessed 2026-12-16) |
| Output sample rate surprises after loudnorm | Set `-ar` explicitly; dynamic mode upsamples to 192 kHz internally | ffmpeg.org/ffmpeg-filters.html, loudnorm (accessed 2026-12-16) |
| MP4 stalls before playback starts in a browser | Add `-movflags +faststart` to move the index to the front of the file | trac.ffmpeg.org/wiki/Encode/H.264 (accessed 2026-12-16) |
| Player rejects the pixel format | Force `-pix_fmt yuv420p`; check the console output to see which format x264 actually used | trac.ffmpeg.org/wiki/Encode/H.264 (accessed 2026-12-16) |
| Contact sheet samples the wrong moments | Adjust the `fps` interval (frames are duplicated or dropped to hit it); remember tile layout is COLUMNSxROWS | ffmpeg.org/ffmpeg-filters.html, fps and tile (accessed 2026-12-16) |
| Pass-1 loudnorm prints no measurements | `print_format` defaults to `none`; set `print_format=json` (or `summary`) so the measured values actually print | ffmpeg.org/ffmpeg-filters.html, loudnorm (accessed 2026-12-16) |
| Loudness pass re-encodes video or loses faststart | Add `-c:v copy` to stream video through untouched and `-movflags +faststart` to keep the MP4 index at the front | ffmpeg.org/ffmpeg-filters.html, loudnorm + trac.ffmpeg.org/wiki/Encode/H.264 (accessed 2026-12-16) |

## Sources

- FFmpeg Filters Documentation: https://ffmpeg.org/ffmpeg-filters.html (accessed 2026-12-16) — crop (11.47), scale (11.224), setdar/setsar (11.231), loudnorm (8.97), fps (11.99), tile (11.260).
- FFmpeg H.264 encoding guide: https://trac.ffmpeg.org/wiki/Encode/H.264 (accessed 2026-12-16) — pixel format guidance and `-movflags +faststart`.

*Published by AllieCat Productions (online digital publishing & tools).*
