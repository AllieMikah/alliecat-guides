---
title: "FFmpeg Deinterlacing, Frame Rate & Speed Control: bwdif, yadif, fps, minterpolate, setpts"
date: "2026-12-18"
lane: "03"
slug: "ffmpeg-deinterlacing-frame-rate-bwdif-yadif-fps-setpts-guide"
author: "AllieCat Productions"
description: "Deinterlace with bwdif and yadif, convert to constant frame rates with fps, interpolate motion with minterpolate, and change playback speed with setpts."
tags: ["ffmpeg", "deinterlacing", "frame-rate", "motion-interpolation", "playback-speed", "video-filters"]
draft: false
categories: ["Creator Workflows"]
review_passes: 3
---

# FFmpeg Deinterlacing, Frame Rate & Speed Control: bwdif, yadif, fps, minterpolate, setpts

Interlaced footage, mismatched frame rates, and awkward playback speeds are three of the most common video chores, and FFmpeg handles all of them with filters documented on the official [FFmpeg Filters](https://ffmpeg.org/ffmpeg-filters.html) page (accessed 2026-12-18). This guide walks through bwdif and yadif for deinterlacing, fps for constant frame rate conversion, minterpolate for motion-compensated interpolation, and setpts with atempo for playback speed changes. Every option and default below is taken verbatim from that page; the bash commands are constructed combinations of those documented filters rather than verbatim page examples.

## Deinterlacing with bwdif

The `bwdif` filter deinterlaces the input video ("bwdif" stands for "Bob Weaver Deinterlacing Filter"). It is motion adaptive deinterlacing based on yadif with the use of w3fdif and cubic interpolation algorithms. It accepts three parameters:

- `mode`: the interlacing mode to adopt. `0, send_frame` outputs one frame for each frame; `1, send_field` outputs one frame for each field. The default value is `send_field`.
- `parity`: the picture field parity assumed for the input interlaced video. `0, tff` assumes the top field is first; `1, bff` assumes the bottom field is first; `-1, auto` enables automatic detection of field parity. The default value is `auto`. If the interlacing is unknown or the decoder does not export this information, top field first will be assumed.
- `deint`: specifies which frames to deinterlace. `0, all` deinterlaces all frames; `1, interlaced` only deinterlaces frames marked as interlaced. The default value is `all`.

```bash
# Deinterlace an MPEG-2 capture with automatic parity detection
ffmpeg -i capture.mpg -vf bwdif -c:v libx264 -crf 18 out.mp4

# Only touch frames the decoder actually marks as interlaced
ffmpeg -i capture.mpg -vf bwdif=deint=interlaced out.mp4
```

## Deinterlacing with yadif

The `yadif` filter means "yet another deinterlacing filter". It accepts the same three parameter families, with slightly different mode names and a different default:

- `mode`: `0, send_frame` outputs one frame for each frame; `1, send_field` outputs one frame for each field; `2, send_frame_nospatial` is like `send_frame` but skips the spatial interlacing check; `3, send_field_nospatial` is like `send_field` but skips the spatial interlacing check. The default value is `send_frame`.
- `parity`: `0, tff` assumes the top field is first; `1, bff` assumes the bottom field is first; `-1, auto` enables automatic detection of field parity. The default value is `auto`. If the interlacing is unknown or the decoder does not export this information, top field first will be assumed.
- `deint`: `0, all` deinterlaces all frames; `1, interlaced` only deinterlaces frames marked as interlaced. The default value is `all`.

```bash
# yadif with bottom-field-first source, sending one frame per field
ffmpeg -i capture.mpg -vf "yadif=mode=send_field:parity=bff" out.mp4
```

The practical difference: bwdif defaults to field output (`send_field`) and is motion adaptive on top of w3fdif and cubic interpolation, while yadif defaults to frame output (`send_frame`) and offers the two `_nospatial` modes that skip the spatial interlacing check.

## Constant frame rate with fps

The `fps` filter converts the video to a specified constant frame rate by duplicating or dropping frames as necessary. Its options:

- `fps`: the desired output frame rate. It accepts expressions containing the constants `source_fps` (the input's frame rate), `ntsc` (NTSC frame rate of 30000/1001), `pal` (PAL frame rate of 25.0), `film` (Film frame rate of 24.0), and `ntsc_film` (NTSC-film frame rate of 24000/1001). The default is 25.
- `start_time`: assume the first PTS should be the given value, in seconds. This allows for padding/trimming at the start of stream. By default, no assumption is made about the first frame's expected PTS, so no padding or trimming is done.
- `round`: timestamp (PTS) rounding method. Possible values: `zero` (round towards 0), `inf` (round away from 0), `down` (round towards -infinity), `up` (round towards +infinity), `near` (round to nearest). The default is `near`.
- `eof_action`: action performed when reading the last frame. Possible values: `round` (use same timestamp rounding method as used for other frames) and `pass` (pass through last frame if input duration has not been reached yet). The default is `round`. If timestamp rounding would otherwise discard every frame, one frame is retained when its rounded timestamp equals both the first output timestamp and the rounded end of input. This exception extends the output beyond the rounded end of input by one output frame period. Frames whose entire interval is trimmed by `start_time` remain discarded.

Alternatively, the options can be specified as a flat string: `fps[:start_time[:round]]`. The page also points at the setpts filter as a related tool.

```bash
# Force 25 fps output
ffmpeg -i input.mkv -vf fps=fps=25 -c:v libx264 out.mp4

# Convert to film rate with nearest rounding
ffmpeg -i input.mkv -vf "fps=fps=film:round=near" out.mp4
```

## Motion-compensated interpolation with minterpolate

The `minterpolate` filter converts the video to a specified frame rate using motion interpolation. Its options:

- `fps`: the output frame rate, which can be rational, e.g. `60000/1001`. Frames are dropped if fps is lower than source fps. Default 60.
- `mi_mode`: motion interpolation mode. `dup` duplicates previous or next frame for interpolating new ones; `blend` blends source frames (interpolated frame is mean of previous and next frames); `mci` is motion compensated interpolation. The default mode is `mci`.
- `mc_mode` (effective when `mci` is selected): motion compensation mode. `obmc` is overlapped block motion compensation; `aobmc` is adaptive overlapped block motion compensation, where window weighting coefficients are controlled adaptively according to the reliabilities of the neighboring motion vectors to reduce oversmoothing. Default mode is `obmc`.
- `me_mode`: motion estimation mode. `bidir` estimates motion vectors for each source frame in both forward and backward directions; `bilat` estimates motion vectors directly for the interpolated frame. Default mode is `bilat`.
- `me`: the algorithm used for motion estimation. Accepted values: `esa` (exhaustive search), `tss` (three step search), `tdls` (two dimensional logarithmic search), `ntss` (new three step search), `fss` (four step search), `ds` (diamond search), `hexbs` (hexagon-based search), `epzs` (enhanced predictive zonal search), `umh` (uneven multi-hexagon search). Default algorithm is `epzs`.
- `mb_size`: macroblock size. Default 16.
- `search_param`: motion estimation search parameter. Default 32.
- `vsbmc`: enable variable-size block motion compensation. Motion estimation is applied with smaller block sizes at object boundaries in order to make them less blurry. Default is 0 (disabled).
- `scd`: scene change detection method. Scene change leads motion vectors to be in random direction, so scene change detection replaces interpolated frames by duplicate ones. Accepted values: `none` (disable) and `fdiff` (frame difference; corresponding pixel values are compared and if it satisfies `scd_threshold` scene change is detected). Default method is `fdiff`.
- `scd_threshold`: scene change detection threshold. Default is 10.

```bash
# Smooth a 24 fps film up to 60 fps with motion compensation
ffmpeg -i film.mkv -vf "minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir" -c:v libx264 -crf 18 out.mp4
```

## Playback speed with setpts and atempo

The `setpts` filter changes the PTS (presentation timestamp) of the input frames; `setpts` works on video frames and `asetpts` on audio frames. It accepts one option, `expr`: the expression evaluated for each frame to construct its timestamp. There is also a video-only boolean `strip_fps` which determines if the original framerate and frame duration metadata is unset; if set to true, a sane frame rate should be explicitly specified if output is sent to a constant frame rate muxer. Default is `false`.

The expression is evaluated through the eval API and can contain constants including: `FRAME_RATE` (or `FR`, frame rate, only defined for constant frame-rate video), `PTS` (the presentation timestamp in input), `N` (the count of the input frame for video, starting from 0), `STARTPTS` (the PTS of the first frame), `STARTT` (the time in seconds of the first frame), `INTERLACED` (state whether the current frame is interlaced), `T` (the time in seconds of the current frame), `PREV_INPTS` and `PREV_OUTPTS` (previous input/output PTS), `TB` (the timebase of the input timestamps), and `RTCTIME`/`RTCSTART` (wallclock time values in microseconds).

The documented examples:

- Start counting PTS from zero: `setpts=PTS-STARTPTS`
- Fast motion effect: `setpts=0.5*PTS`
- Slow motion effect: `setpts=2.0*PTS`
- Fixed rate of 25 frames per second: `setpts=N/(25*TB)`
- Apply an offset of 10 seconds to the input PTS: `setpts=PTS+10/TB`

The companion audio filter `atempo` adjusts audio tempo. It accepts exactly one parameter, the audio tempo; if not specified the filter assumes nominal 1.0 tempo. Tempo must be in the [0.5, 100.0] range. Note that tempo greater than 2 will skip some samples rather than blend them in; if that is a concern it is always possible to daisy-chain several instances of atempo to achieve the desired product tempo. Documented examples: slow down audio to 80% tempo with `atempo=0.8`; speed up audio to 300% tempo with `atempo=3`; speed up to 300% by daisy-chaining with `atempo=sqrt(3),atempo=sqrt(3)`.

The two commands below are constructed combinations of the documented filters: the page gives the individual expressions (`setpts=0.5*PTS` for fast motion, `atempo=0.8` for 80% tempo), and the `-vf`/`-af` pairings with the encode flags are this guide's construction, not verbatim page examples.

```bash
# 2x speed: halve video timestamps and double audio tempo
ffmpeg -i input.mp4 -vf "setpts=0.5*PTS" -af "atempo=2.0" -c:v libx264 -c:a aac out.mp4

# 0.8x slow playback, audio slowed to match
ffmpeg -i input.mp4 -vf "setpts=1.25*PTS" -af "atempo=0.8" -c:v libx264 -c:a aac out.mp4
```

One caution from the docs: atempo above 2 skips samples rather than blending them, so for extreme speeds daisy-chain instances (`atempo=sqrt(3),atempo=sqrt(3)` reaches 3x) instead of pushing a single instance past the point where the docs say sample skipping kicks in. The same daisy-chaining applies below the range floor: atempo's documented range is [0.5, 100.0], so slowing to 0.25x needs two chained instances (`atempo=0.5,atempo=0.5`) rather than a single `atempo=0.25`.

## Sources

- [FFmpeg Filters documentation](https://ffmpeg.org/ffmpeg-filters.html) (accessed 2026-12-18)
- [FFmpeg minterpolate filter source (vf_minterpolate.c)](https://raw.githubusercontent.com/FFmpeg/FFmpeg/master/libavfilter/vf_minterpolate.c) (accessed 2026-12-18)

*Published by AllieCat Productions (online digital publishing & tools).*
