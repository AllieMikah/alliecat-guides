---
title: "FFmpeg Two-Pass Audio Loudness Normalization (loudnorm): Exact LUFS, True Peak & Copy-Paste Linear Pipeline"
date: "2026-12-16"
lane: "03"
slug: "ffmpeg-loudnorm-two-pass-audio-guide"
author: "AllieCat Productions"
description: "Two-pass loudnorm in FFmpeg: measure LUFS, true peak and LRA in pass 1, then apply linear normalization with all five measured values in pass 2."
tags: ["ffmpeg", "audio", "loudness-normalization", "lufs", "podcast"]
draft: false
categories: ["Creator Workflows"]
review_passes: 3
---

# FFmpeg Two-Pass Audio Loudness Normalization (loudnorm): Exact LUFS, True Peak & Copy-Paste Linear Pipeline

This guide normalizes audio loudness in two passes with FFmpeg's `loudnorm` filter: pass 1 measures the source, pass 2 applies linear normalization using those measurements. Everything below comes from the official FFmpeg filters documentation (https://ffmpeg.org/ffmpeg-filters.html, section 8.97 `loudnorm`, HTTP 200 checked at access, accessed 2026-12-16), plus a local FFmpeg 9.1 run on a synthetic test signal (CPU-only, no real media files touched).

## Quick Copy-Paste Summary / Deliverable

**Pass 1 -- measure the source (prints JSON):**

```bash
ffmpeg -i input.mp4 -af "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json" -f null -
```

The JSON block at the end of the run reports `input_i`, `input_tp`, `input_lra`, `input_thresh`, and `target_offset` (plus `output_i`, `output_lra`, `output_thresh`, `output_tp`, and `normalization_type`). The first five map directly onto pass 2's `measured_I`, `measured_TP`, `measured_LRA`, `measured_thresh`, and `offset` options.

**Pass 2 -- apply linear normalization with the measured values:**

```bash
ffmpeg -i input.mp4 -c:v copy -af "loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=-21.75:measured_LRA=0.00:measured_TP=-18.06:measured_thresh=-31.75:offset=0.05:linear=true,aresample=48000" -c:a aac -b:a 192k output.mp4
```

`-c:v copy` passes the video stream through untouched (no re-encode); drop it for audio-only inputs like `.wav`/`.mp3`.

The five numbers baked into the command (-21.75 / 0.00 / -18.06 / -31.75 / 0.05) are the real pass-1 outputs from a local 2-second 440 Hz sine test on FFmpeg 9.1 -- replace them with your own pass-1 numbers. The explicit sample-rate pin matters: the official docs state that in dynamic mode the audio stream is upsampled to 192 kHz to accurately detect true peaks, and tell you to use the `-ar` option or the `aresample` filter to explicitly set an output sample rate. Without it, your output can land at 192 kHz. In the command above, `aresample=48000` at the end of the filter chain does that pinning; the equivalent CLI form is `-ar` set to 48000.

`I=-16`, `TP=-1.5`, and `LRA=11` above are practical creator targets, not FFmpeg defaults: -16 LUFS is a common podcast/spoken-word target (-14 LUFS is a common streaming-platform target), and -1.5 dBTP leaves true-peak headroom so inter-sample peaks stay below 0 dBTP after lossy encoding. FFmpeg's documented defaults are `I=-24.0`, `TP=-2.0`, `LRA=7.0`.

## Exact Configuration / Step-by-Step Walkthrough

**Step 1 -- run pass 1 and keep the JSON.** `print_format=json` makes `loudnorm` print measurement stats as JSON when the run finishes. The measured values describe the input file, so run pass 1 once per file; two episodes recorded at different levels need two pass-1 runs.

**Step 2 -- feed the measurements into pass 2.** With `linear=true` (the documented default), `loudnorm` normalizes by linearly scaling the source audio. Per the docs, `measured_I`, `measured_LRA`, `measured_TP`, and `measured_thresh` must all be specified. Two conditions decide whether linear mode sticks: the target LRA should not be lower than the source LRA, and the change in integrated loudness should not result in a true peak which exceeds the target TP. If either condition is not met, normalization mode reverts to dynamic.

**Step 3 -- pin the output sample rate.** Add `-ar` set to 48000 (or an `aresample=48000` filter) to the pass-2 command. The docs explain the 192 kHz internal upsampling in dynamic mode; setting the rate explicitly keeps your deliverable at a predictable rate.

**Step 4 -- handle mono sources when needed.** `dual_mono` treats mono input files as "dual-mono". The docs note that if a mono file is intended for playback on a stereo system, its EBU R128 measurement will be perceptually incorrect, and setting `dual_mono=true` compensates for this effect. Multi-channel input files are not affected by this option.

**Step 5 -- optional: persist stats.** `stats_file` writes the stats to a specified file (format controlled by `print_format`, which must be set); specify `-` to write to standard output. Default is unset.

### Parameter Reference (official docs, accessed 2026-12-16)

| Option | Short | Meaning | Range | Default |
|--------|-------|---------|-------|---------|
| `I` | `i` | Integrated loudness target (LUFS) | -70.0 to -5.0 | -24.0 |
| `LRA` | `lra` | Loudness range target (LU) | 1.0 to 50.0 | 7.0 |
| `TP` | `tp` | Maximum true peak (dBTP) | -9.0 to +0.0 | -2.0 |
| `measured_I` | `measured_i` | Measured integrated loudness of input file | -99.0 to +0.0 | (none) |
| `measured_LRA` | `measured_lra` | Measured loudness range of input file | 0.0 to 99.0 | (none) |
| `measured_TP` | `measured_tp` | Measured true peak of input file | -99.0 to +99.0 | (none) |
| `measured_thresh` | -- | Measured threshold of input file | -99.0 to +0.0 | (none) |
| `offset` | -- | Offset gain, applied before the true-peak limiter | -99.0 to +99.0 | +0.0 |
| `linear` | -- | Normalize by linearly scaling the source audio | true or false | true |
| `dual_mono` | -- | Treat mono input files as dual-mono | true or false | false |
| `print_format` | -- | Stats print format: summary, json, or none | -- | none |
| `stats_file` | -- | Write stats to a file; `-` means standard output | -- | unset |

### Documented Defaults vs Practical Creator Targets

| Setting | FFmpeg documented default | Practical creator target | Label |
|---------|---------------------------|--------------------------|-------|
| Integrated loudness `I` | -24.0 LUFS | -14 LUFS (streaming platforms) or -16 LUFS (podcast/spoken word) | practical creator target, not an FFmpeg default |
| True peak `TP` | -2.0 dBTP | -1.5 dBTP headroom | practical creator target, not an FFmpeg default |
| Loudness range `LRA` | 7.0 LU | 11 LU is a common spoken-word target | practical creator target, not an FFmpeg default |

### Local Empirical Check (FFmpeg 9.1, CPU-only, synthetic signal)

Pass 1 on a 2-second 440 Hz sine (`ffmpeg -f lavfi -i sine=frequency=440:duration=2 -af loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json -f null -`) emitted JSON with exactly these fields: `input_i`, `input_tp`, `input_lra`, `input_thresh`, `target_offset`, `normalization_type`, `output_i`, `output_lra`, `output_thresh`, `output_tp`. Sample values: `input_i=-21.75`, `input_tp=-18.06`, `input_lra=0.00`, `input_thresh=-31.75`, `target_offset=0.05`.

Pass 2 with those values plus `linear=true` and the `-ar` sample-rate pin completed with exit code 0 and printed `Normalization Type: Linear` in its summary stats -- the linear path executed end to end in a local test run on FFmpeg 9.1.

## Common Failure Modes & Practical Fixes

| Symptom | Cause | Fix | Source |
|---------|-------|-----|--------|
| Output audio lands at 192 kHz instead of 48 kHz | loudnorm upsamples to 192 kHz internally in dynamic mode for true-peak detection | Add `-ar` set to 48000 (or `aresample=48000`) to the pass-2 command | FFmpeg docs + This guide |
| Pass 2 says normalization reverted to dynamic | Target LRA lower than source LRA, or the loudness change pushes true peak past the target TP | Raise the `LRA` target to at least the measured source LRA, or relax the `TP` target | FFmpeg docs |
| Linear mode not applied in pass 2 | One or more of `measured_I`, `measured_LRA`, `measured_TP`, `measured_thresh` missing | Specify all four measured values from pass 1 | FFmpeg docs |
| No stats printed after the run | `print_format` defaults to `none` | Set `print_format=json` (pass 1) or `print_format=summary` (pass 2) | FFmpeg docs |
| Mono file measures perceptually wrong on stereo playback | EBU R128 measurement of mono intended for stereo systems is perceptually incorrect | Set `dual_mono=true` in both passes | FFmpeg docs |
| Each episode ends up at a different loudness | Measured values are per-file; reusing one file's measurements on another | Run pass 1 separately on every file | This guide |
| Offset gain seems to do nothing | `offset` is applied before the true-peak limiter, and its default is +0.0 | Set a non-zero `offset` only when you deliberately want gain applied ahead of limiting | FFmpeg docs |

## Sources

- FFmpeg filters documentation, loudnorm section: https://ffmpeg.org/ffmpeg-filters.html#loudnorm (accessed 2026-12-16)

*Published by AllieCat Productions (online digital publishing & tools).*
