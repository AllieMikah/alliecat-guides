---
title: "FFmpeg Time Durations, Filter Expressions, Color Syntax and SwsScaler Flags: A Complete Reference Guide"
date: "2026-12-17"
lane: "03"
slug: "ffmpeg-durations-expressions-color-syntax-scaler-flags-guide"
author: "AllieCat Productions"
description: "Complete FFmpeg reference for time duration syntax, filter expressions, color and ratio syntax, video size abbreviations, and libswscale flags."
tags: ["ffmpeg", "video-processing", "syntax-reference", "swscale", "expressions", "cli-tools"]
draft: false
categories: ["Creator Workflows"]
review_passes: 3
---

# FFmpeg Time Durations, Filter Expressions, Color Syntax and SwsScaler Flags: A Complete Reference Guide

FFmpeg's generic syntax layer comes from libavutil, and once you know its exact rules, durations, expressions, colors, ratios, and scaler flags stop being guesswork. This guide walks through the documented syntax on the two official FFmpeg pages, with copy-paste snippets and a failure-modes table at the end.

## Quick Copy-Paste Cheat Sheet

```text
# time duration syntax (two accepted forms)
-t 12:03:45               # 12 hours, 03 minutes, 45 seconds
-t 23.189                 # 23.189 seconds
-t 200ms                  # 200 milliseconds
-t 200000us               # 200000 microseconds

# video size abbreviations
-s hd720                  # 1280x720
-s hd1080                 # 1920x1080
-s uhd2160                # 3840x2160
-s 4k                     # 4096x2160

# video rate abbreviations
-r ntsc                   # 30000/1001
-r pal                    # 25/1
-r film                   # 24/1
-r ntsc-film              # 24000/1001

# ratio and color
-vf "scale=iw*2:ih*2"
-vf "drawbox=x=0:y=0:w=100:h=50:color=0x00FF00@0.5"
-vf "drawtext=text='hi':fontcolor=red@0.8"

# quoting and escaping
-vf "drawtext=text='Crime d'\''Amour'"
-f vob -metadata title='c:\foo'

# expressions (binary ops + - * / ^ ; * works like AND, + works like OR)
-vf "scale=w='if(gt(iw,1920),1920,iw)':h=-2"

# sws_flags and range control
-vf "scale=1280:720:flags=neighbor"
-vf "scale=1280:720:flags=accurate_rnd+lanczos"
-vf "scale=1920:1080:flags=full_chroma_int"
```

## Step 1: Quoting and escaping

FFmpeg adopts a fixed quoting and escaping mechanism unless explicitly specified. The rules, verbatim from the docs: `'` and `\` are special characters, respectively used for quoting and escaping. A special character is escaped by prefixing it with a `\`. All characters enclosed between `'` are included literally in the parsed string. The quote character `'` itself cannot be quoted, so you may need to close the quote and escape it. Leading and trailing whitespaces, unless escaped or quoted, are removed from the parsed string.

Documented examples:

```text
Crime d\'Amour
'Crime d'\''Amour'
' this string starts and ends with whitespaces '
' The string '\'string\'' is a string '
'c:\foo' can be written as c:\\foo
```

Note the second-level escaping warning: when using the command line or a script, you may need to add a second level of escaping, which depends on the syntax of the adopted shell language.

## Step 2: Time duration syntax

There are two accepted syntaxes for expressing time duration.

The first is `[-][HH:]MM:SS[.m...]`. HH expresses the number of hours, MM the number of minutes for a maximum of 2 digits, and SS the number of seconds for a maximum of 2 digits. The m at the end expresses decimal value for SS.

The second is `[-]S+[.m...][s|ms|us]`. S expresses the number of seconds, with the optional decimal part m. The optional literal suffixes `s`, `ms` or `us` indicate to interpret the value as seconds, milliseconds or microseconds, respectively. In both expressions, the optional `-` indicates negative duration.

All of these are documented as valid: `55` (55 seconds), `0.2` (0.2 seconds), `200ms` (200 milliseconds, that's 0.2s), `200000us` (200000 microseconds, that's 0.2s), `12:03:45` (12 hours, 03 minutes and 45 seconds), and `23.189` (23.189 seconds).

## Step 3: Video size and video rate abbreviations

For video size: specify the size of the sourced video, it may be a string of the form widthxheight, or the name of a size abbreviation. Recognized abbreviations include:

| Abbreviation | Size | Abbreviation | Size |
|---|---|---|---|
| ntsc | 720x480 | pal | 720x576 |
| qntsc | 352x240 | qpal | 352x288 |
| sntsc | 640x480 | spal | 768x576 |
| film | 352x240 | ntsc-film | 352x240 |
| sqcif | 128x96 | qcif | 176x144 |
| cif | 352x288 | 4cif | 704x576 |
| 16cif | 1408x1152 | qqvga | 160x120 |
| qvga | 320x240 | vga | 640x480 |
| svga | 800x600 | xga | 1024x768 |
| uxga | 1600x1200 | qxga | 2048x1536 |
| sxga | 1280x1024 | qsxga | 2560x2048 |
| hsxga | 5120x4096 | wvga | 852x480 |
| wxga | 1366x768 | wsxga | 1600x1024 |
| wuxga | 1920x1200 | woxga | 2560x1600 |
| wqsxga | 3200x2048 | wquxga | 3840x2400 |
| whsxga | 6400x4096 | whuxga | 7680x4800 |
| cga | 320x200 | ega | 640x350 |
| hd480 | 852x480 | hd720 | 1280x720 |
| hd1080 | 1920x1080 | 2k | 2048x1080 |
| 2kflat | 1998x1080 | 2kscope | 2048x858 |
| 4k | 4096x2160 | 4kflat | 3996x2160 |
| 4kscope | 4096x1716 | nhd | 640x360 |
| hqvga | 240x160 | wqvga | 400x240 |
| fwqvga | 432x240 | hvga | 480x320 |
| qhd | 960x540 | 2kdci | 2048x1080 |
| 4kdci | 4096x2160 | uhd2160 | 3840x2160 |
| uhd4320 | 7680x4320 | | |

For video rate: specify the frame rate of a video, expressed as the number of frames generated per second. It has to be a string in the format frame_rate_num/frame_rate_den, an integer number, a float number or a valid video frame rate abbreviation. Recognized rate abbreviations:

| Abbreviation | Rate | Abbreviation | Rate |
|---|---|---|---|
| ntsc | 30000/1001 | pal | 25/1 |
| qntsc | 30000/1001 | qpal | 25/1 |
| sntsc | 30000/1001 | spal | 25/1 |
| film | 24/1 | ntsc-film | 24000/1001 |

## Step 4: Ratio and color syntax

### Ratio syntax

A ratio can be expressed as an expression, or in the form numerator:denominator. A ratio with infinite (1/0) or negative value is considered valid, so you should check on the returned value if you want to exclude those values. The undefined value can be expressed using the "0:0" string.

### Color syntax

For color: it can be the name of a color (case insensitive match) or a `[0x|#]RRGGBB[AA]` sequence, possibly followed by `@` and a string representing the alpha component. The alpha component may be a string composed by "0x" followed by an hexadecimal number or a decimal number between 0.0 and 1.0, which represents the opacity value (`0x00` or `0.0` means completely transparent, `0xff` or `1.0` completely opaque). If the alpha component is not specified then `0xff` is assumed. The string `random` will result in a random color.

All 140 named colors are documented (AliceBlue 0xF0F8FF, Black 0x000000, White 0xFFFFFF, and so on through YellowGreen 0x9ACD32), matched case-insensitively.

## Step 5: Expression evaluation

When evaluating an arithmetic expression, FFmpeg uses an internal formula evaluator, implemented through the libavutil/eval.h interface. An expression may contain unary, binary operators, constants, and functions.

Binary operators: `+`, `-`, `*`, `/`, `^`. Unary operators: `+`, `-`. Two expressions can be combined as "expr1;expr2" -- both are evaluated in turn, and the new expression evaluates to the value of expr2.

Internal variables 0 through 9 can be used to store and load intermediary results with the `ld` and `st` functions.

Key documented functions:

| Function | Documented behavior |
|---|---|
| abs(x) | Compute absolute value of x |
| between(x, min, max) | Return 1 if x is greater than or equal to min and lesser than or equal to max, 0 otherwise |
| clip(x, min, max) | Return the value of x clipped between min and max |
| min(x, y) / max(x, y) | Return the minimum / maximum between x and y |
| mod(x, y) | Compute the remainder of division of x by y |
| trunc(expr) | Round the value of expression expr towards zero to the nearest integer (trunc(-1.5) is -1.0) |
| floor(expr) | Round the value of expression expr downwards to the nearest integer (floor(-1.5) is -2.0) |
| ceil(expr) | Round the value of expression expr upwards to the nearest integer (ceil(1.5) is 2.0) |
| lt / gt / eq | Return 1 if x is lesser than / greater than / equivalent to y, 0 otherwise (gte and lte also exist) |
| if(x, y) / if(x, y, z) | Evaluate x, and if the result is non-zero return the result of y (or z otherwise), return 0 otherwise |
| ld(idx) / st(idx, expr) | Load / store the internal variable at index 0 to 9 |
| random(idx) / randomi(idx, min, max) | Pseudo random value between 0.0 and 1.0, or within min..max |

Constants: `PI` is the area of the unit disc, approximately 3.14; `E` is exp(1) (Euler's number), approximately 2.718; `PHI` is the golden ratio (1+sqrt(5))/2, approximately 1.618.

Two documented quirks worth internalizing: assuming that an expression is considered "true" if it has a non-zero value, `*` works like AND and `+` works like OR. So the construct "if (A AND B) then C" is equivalent to `if(A*B, C)`. The evaluator also recognizes the International System unit prefixes; if `i` is appended after the prefix, binary prefixes are used, based on powers of 1024 instead of powers of 1000. The `B` postfix multiplies the value by 8, so `KB`, `MiB`, `G` and `B` all work as number postfixes.

## Step 6: SwsScaler flags

The FFmpeg rescaler provides a high-level interface to the libswscale library image conversion utilities, allowing image rescaling and pixel format conversion. Options may be set by specifying -option value in the FFmpeg tools.

The `scaler` (or `scaler_sub`) option chooses the scaling algorithm. Default value is `auto` for both. Accepted values include `auto`, `bilinear` (bilinear filter, AKA triangle filter), `bicubic` (2-tap cubic BC-spline, AKA Mitchell-Netravali spline; the B and C parameters can be configured by setting param0 and param1, defaulting to 0.0 and 0.6 respectively), `point, neighbor` (point sampling, AKA nearest neighbor), `area` (area averaging; equivalent to `bilinear` for upscaling), `gaussian` (2-tap Gaussian filter approximation, sharpness parameter param0 defaulting to 3.0), `sinc` (unwindowed sinc filter), `lanczos` (Lanczos resampling, sinc windowed sinc; the number of filter taps can be configured by setting param0, defaulting to 3), and `spline` (unwindowed natural bicubic spline).

The `sws_flags` option sets the scaler flags. This is also used to set the scaling algorithm, though this usage is deprecated in favor of setting `scaler`. Only a single algorithm may be selected. Default value is `bicubic`. Its documented values:

| Flag | Documented meaning |
|---|---|
| fast_bilinear | Select fast bilinear scaling algorithm (deprecated) |
| bilinear | Select bilinear scaling algorithm (deprecated) |
| bicubic | Select bicubic scaling algorithm (deprecated) |
| experimental | Select experimental scaling algorithm (deprecated) |
| neighbor | Select nearest neighbor rescaling algorithm (deprecated) |
| area | Select averaging area rescaling algorithm (deprecated) |
| bicublin | Bicubic for the luma component, bilinear for chroma components (deprecated) |
| gauss | Select Gaussian rescaling algorithm (deprecated) |
| sinc | Select sinc rescaling algorithm (deprecated) |
| lanczos | Select Lanczos rescaling algorithm; default width (alpha) is 3 and can be changed by setting param0 (deprecated) |
| spline | Select natural bicubic spline rescaling algorithm (deprecated) |
| print_info | Enable printing/debug logging |
| accurate_rnd | Enable accurate rounding |
| full_chroma_int | Enable full chroma interpolation |
| full_chroma_inp | Select full chroma input |
| bitexact | Enable bitexact output |
| unstable | Allow the use of experimental new code; may subtly affect the output or even produce wrong results; for testing only |

Range and format controls: `srcw`, `srch`, `dstw`, `dsth`, `src_format`, and `dst_format` are API-only. `src_range` (boolean): if value is set to 1, indicates source is full range; default value is 0, which indicates source is limited range. `dst_range` (boolean): if value is set to 1, enable full range for destination; default value is 0, which enables limited range. `gamma` (boolean): if value is set to 1, enable gamma correct scaling; default value is 0. `param0` and `param1` set scaling algorithm parameters as floating point values, specific to some algorithms and ignored by others.

`sws_dither` sets the dithering algorithm, with default value `auto`. Accepted values: `auto` (automatic choice), `none` (no dithering), `bayer` (bayer dither), `ed` (error diffusion dither), `a_dither` (arithmetic dither, based using addition), and `x_dither` (arithmetic dither, based using xor -- more random/less apparent patterning than a_dither).

`alphablend` sets the alpha blending to use when the input has alpha but the output does not (default `none`); options are `uniform_color` (blend onto a uniform background color), `checkerboard` (blend onto a checkerboard), and `none` (no blending). `sws_backends` sets the allowed swscale backends as a combinable flags option: `auto` (default, equal to either `stable` or `all` depending on whether the `unstable` flag is set), `stable`, `unstable`, `all`, `legacy`, `c` (template-based reference code), `memcpy` (fast path using libc memcpy), `x86` (x86 SIMD kernels), `aarch64` (AArch64 NEON kernels), and `spirv` (Vulkan SPIR-V backend).

## Syntax and Scaler Flags Reference Table

| Element | Documented syntax | Notes |
|---|---|---|
| Quoting | `'...'` | All characters inside are included literally; the quote character itself cannot be quoted |
| Escaping | `\` prefix | Escapes any special character; second level needed in shells/scripts |
| Time duration (colon form) | `[-][HH:]MM:SS[.m...]` | MM and SS max 2 digits each (HH is hours); trailing m is decimal for SS |
| Time duration (suffix form) | `[-]S+[.m...][s\|ms\|us]` | Suffixes mean seconds, milliseconds, microseconds |
| Video size | `widthxheight` or abbreviation | hd720=1280x720, hd1080=1920x1080, uhd2160=3840x2160 |
| Video rate | num/den, integer, float, or abbreviation | ntsc=30000/1001, pal=25/1, film=24/1, ntsc-film=24000/1001 |
| Ratio | expression or numerator:denominator | 1/0 (infinite) and negative values are valid; "0:0" is undefined |
| Color | name, `[0x\|#]RRGGBB[AA]`, plus `@alpha` | Names are case-insensitive; alpha default is 0xff; `random` is supported |
| Expression combine | expr1;expr2 | Evaluates to the value of expr2 |
| Boolean trick in expressions | `*` like AND, `+` like OR | if(A*B, C) means if (A AND B) then C |
| Constants | PI, E, PHI | Approx 3.14, 2.718, 1.618 |
| Unit postfixes | SI prefixes, optional `i` for binary, `B` postfix | KB, MiB, G, B all usable as number postfixes |
| scaler option | auto, bilinear, bicubic, point/neighbor, area, gaussian, sinc, lanczos, spline | Default auto; param0/param1 tune per-algorithm parameters |
| sws_flags | single algorithm + flag modifiers | Default algorithm bicubic; algorithm usage deprecated in favor of scaler |
| src_range / dst_range | boolean | Default 0 (limited range); set to 1 for full range |
| gamma | boolean | Default 0; set to 1 for gamma correct scaling |
| sws_dither | auto, none, bayer, ed, a_dither, x_dither | Default auto |
| alphablend | uniform_color, checkerboard, none | Used when input has alpha but output does not |
| sws_backends | auto, stable, unstable, all, legacy, c, memcpy, x86, aarch64, spirv | Flags option; multiple backends may be combined |

## Common Failure Modes

| Failure | Cause | Fix |
|---|---|---|
| Filter expression breaks in the shell | Commas, colons, or quotes inside the expression are unescaped or unquoted | Quote the whole filter with `'...'` and escape inner special characters with `\`; remember second-level escaping for shells |
| Duration is 1000x too long | Bare number without suffix is seconds, not milliseconds | Use `200ms` or `200000us` explicitly; bare `200` means 200 seconds |
| Pixel art looks blurry after scaling | Default algorithm is bicubic, which smooths hard edges | Use `flags=neighbor` for point sampling (nearest neighbor) |
| Washed-out or crushed blacks after range conversion | src_range/dst_range default to 0 (limited range) | Set `src_range=1` when the source is full range and `dst_range=1` when the destination should be full range |
| Unexpected expression result with AND logic | `*` works like AND and `+` works like OR, which surprises C programmers | Write `if(A*B, C)` for "if A and B then C" |
| Rounding artifacts on chroma | Accurate rounding and full chroma interpolation are off by default | Add `accurate_rnd` and/or `full_chroma_int` to the flags |
| Ratio check accepts nonsense values | Infinite (1/0) and negative ratios are considered valid | Check the returned value explicitly if you want to exclude them |
| Alpha silently ignored | Omitted alpha component defaults to 0xff (fully opaque) | Specify `@0.0`-`@1.0` or `@0x00`-`@0xff` explicitly when transparency is intended |

## Sources

- [FFmpeg Utilities Documentation](https://ffmpeg.org/ffmpeg-utils.html) -- accessed 2026-12-17
- [FFmpeg Scaler Documentation](https://ffmpeg.org/ffmpeg-scaler.html) -- accessed 2026-12-17

*Published by AllieCat Productions (online digital publishing & tools).*
