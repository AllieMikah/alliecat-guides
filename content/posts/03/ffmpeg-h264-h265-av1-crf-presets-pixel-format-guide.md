---
title: "FFmpeg H.264, H.265 & AV1 Encoding Guide: CRF Scales, Presets, yuv420p Compatibility & +faststart"
date: "2026-12-17"
lane: "03"
slug: "ffmpeg-h264-h265-av1-crf-presets-pixel-format-guide"
author: "AllieCat Productions"
description: "Copy-paste FFmpeg guide for H.264, H.265 and AV1: CRF scales and defaults, preset tradeoffs, yuv420p compatibility, +faststart and hvc1 tagging."
tags: ["ffmpeg", "h264", "h265", "av1", "video-encoding", "crf"]
draft: false
categories: ["Creator Workflows"]
review_passes: 3
---

# FFmpeg H.264, H.265 & AV1 Encoding Guide: CRF Scales, Presets, yuv420p Compatibility & +faststart

Three codecs, one decision tree: pick the encoder, pick a CRF value, pick a
preset, then add the compatibility flags that make the file actually play
everywhere. Everything below is quoted from the FFmpeg Trac wiki encode pages
(accessed 2026-12-17); anything marked as convention is a practical habit, not
a documented behavior.

## Quick Copy-Paste Summary

```bash
# H.264: maximum player and browser compatibility
ffmpeg -i ./project/input.mov -c:v libx264 -crf 23 -preset medium -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart ./project/output-h264.mp4

# H.265: smaller files, Apple-compatible tag
ffmpeg -i ./project/input.mov -c:v libx265 -crf 28 -preset medium -pix_fmt yuv420p -tag:v hvc1 -c:a aac -b:a 128k -movflags +faststart ./project/output-h265.mp4

# AV1 with SVT-AV1: strong compression per bit, slower encode (convention)
ffmpeg -i ./project/input.mov -c:v libsvtav1 -crf 35 -preset 8 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart ./project/output-av1.mp4
```

Convention: the three commands above are a starting point, not a rule. Tune
CRF up or down per source; the documented scales are below. They pin audio to
AAC at 128k (`-c:a aac -b:a 128k`); omitting `-c:a` lets FFmpeg choose the
container's default audio encoder.

## Step-by-Step Walkthrough

### Step 1: Pick your encoder

From the AV1 page: "There are currently three AV1 encoders supported by
FFmpeg: libaom (invoked with libaom-av1 in FFmpeg), SVT-AV1 (libsvtav1), and
rav1e (librav1e)". For most AV1 jobs, libsvtav1 is the practical pick
(convention); libaom-av1 is the slowest and most stubborn.

### Step 2: Choose your CRF value

H.264 (libx264): "The range of the CRF scale is 0-51, where 0 is lossless
(for 8 bit only, for 10 bit use -qp 0), 23 is the default". The page also
notes: "The range is exponential, so increasing the CRF value +6 results in
roughly half the bitrate / file size, while -6 leads to roughly twice the
bitrate", and warns: "The 0-51 CRF quantizer scale mentioned on this page
only applies to 8-bit x264".

H.265 (libx265): "The default is 28, and it should visually correspond to
libx264 video at CRF 23, but result in about half the file size". The page
does not print a CRF range for libx265; it says the mode "works exactly the
same as in x264, except that maximum value is always 51, even with 10-bit
support", and CRF "works just like in x264, so choose the highest value that
provides an acceptable quality".

AV1 (libsvtav1): "The valid CRF value range is 0-63, with the default being
35". One build caveat, quoted: "Note that the -crf option is only supported
in FFmpeg git builds since 2022-02-24. In versions prior to this, the CRF
value is set with -qp". Its lossless wording differs from libaom's: "Lossless
encoding is supported since v3.0.0. It can be enabled using the
-svtav1-params lossless=1 option".

AV1 (libaom-av1): constant quality mode is triggered "simply use the -crf
switch along with the desired numerical value", and "The CRF value can be
from 1-63". Its lossless wording is: "Use -crf 0 for lossless encoding". A
useful anchor from the page: "A CRF value of 23 yields a quality level
corresponding to CRF 19 for x264". Older FFmpeg gotcha: "Note that in FFmpeg
versions prior to 4.3, triggering the CRF mode also requires setting the
bitrate to 0 with -b:v 0". The page documents no CRF default for libaom-av1;
its only documented libaom defaults are a 256kbps bitrate for constrained
quality mode and a 9999-frame maximum keyframe interval.

### Step 3: Pick your preset

H.264/H.265 share the same preset ladder. From the H.264 page: "A preset is
a collection of options that will provide a certain encoding speed to
compression ratio", "A slower preset will provide better compression
(compression is quality per filesize)", and "Use the slowest preset that you
have patience for". "The available presets in descending order of speed are:
ultrafast superfast veryfast faster fast medium - default preset slow slower
veryslow placebo". The H.265 page confirms "The default is medium" for
libx265 and lists the same ladder: "Valid presets are ultrafast, superfast,
veryfast, faster, fast, medium, slow, slower, veryslow, and placebo".

SVT-AV1 uses numbers instead of names: "Since SVT-AV1 0.9.0, supported
presets range from 0 to 13, with higher numbers providing a higher encoding
speed" and "Note that preset 13 is only meant for debugging and running fast
convex-hull encoding". On older builds: "In versions prior to 0.9.0, valid
presets are 0 to 8". Tune defaults to quality-first: "The default value is 1,
which tunes the encoder for PSNR".

### Step 4: Force yuv420p for maximum compatibility

From the H.264 page: "You may need to use -vf format=yuv420p (or the alias
-pix_fmt yuv420p) for your output to work in QuickTime and most other
players". The same page notes you can check what your source uses "by
referring to the ffmpeg console output during encoding (yuv420p or similar
for 8-bit, and yuv420p10le or similar for 10-bit)". Convention: always add
-pix_fmt yuv420p unless you control every playback device.

### Step 5: Add +faststart for web streaming

From the H.264 page: "You can add -movflags +faststart as an output option if
your videos are going to be viewed in a browser". The page also notes that
"YouTube recommends using faststart, so they can begin re-encoding before
uploads complete". Practically, +faststart moves the moov atom to the front of
the file (explanation, convention), so playback can start before the whole
file downloads. One container caveat: `-movflags +faststart` applies to
MP4/MOV containers, not MKV -- that is why the AV1 command above outputs
`.mp4`.

### Step 6: Tag H.265 as hvc1 for Apple devices

From the H.265 page: "To make your file compatible with Apple "industry
standard" H.265 you have to add the following argument -tag:v hvc1". Without
it, H.265 in MP4 can be rejected by Apple tooling (convention: this is the
single most common H.265 playback complaint).

## Codec and CRF Comparison Table

| Codec | Encoder | CRF range | CRF default | Preset scale | Notes |
|---|---|---|---|---|---|
| H.264 | libx264 | 0-51 | 23 | ultrafast to placebo, medium default | 0 is lossless for 8-bit only |
| H.265 | libx265 | not stated on page; max 51 | 28 | ultrafast to placebo, medium default | CRF 28 visually matches libx264 CRF 23 at about half the file size |
| AV1 | libaom-av1 | 1-63 | no CRF default documented; constrained quality defaults to 256kbps bitrate | -cpu-used 0-8 (default 1) | -crf triggers constant quality; pre-4.3 FFmpeg also needs -b:v 0 |
| AV1 | libsvtav1 | 0-63 | 35 | 0 to 13, higher is faster | -crf needs FFmpeg git builds since 2022-02-24, older builds use -qp |

## Common Playback and Encoding Failure Modes

| Symptom | Cause | Fix |
|---|---|---|
| File will not open in QuickTime or most players | Pixel format is not yuv420p | Add -pix_fmt yuv420p (or -vf format=yuv420p) |
| Browser playback waits for the full download | moov atom at end of file | Add -movflags +faststart |
| H.265 file rejected by Apple devices or Final Cut | Default tag hev1 not recognized as Apple standard | Add -tag:v hvc1 |
| libsvtav1 errors on -crf with old FFmpeg | -crf only supported in git builds since 2022-02-24 | Update FFmpeg or set quality with -qp instead |
| libaom-av1 silently caps bitrate | Pre-4.3 FFmpeg falls back to constrained quality mode (default bitrate 256kbps) | Add -b:v 0 to force constant quality mode |
| 10-bit source fails on 8-bit-only paths | Lossless 0 only valid for 8-bit x264 | Use -qp 0 for 10-bit lossless |
| Encode takes hours for little gain | Preset too slow for the job | Drop one or two presets; slower is better compression but never free |

## Sources

- https://trac.ffmpeg.org/wiki/Encode/H.264 (accessed 2026-12-17)
- https://trac.ffmpeg.org/wiki/Encode/H.265 (accessed 2026-12-17)
- https://trac.ffmpeg.org/wiki/Encode/AV1 (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
