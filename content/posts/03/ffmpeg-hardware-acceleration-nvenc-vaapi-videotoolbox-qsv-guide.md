---
title: "FFmpeg Hardware Acceleration: NVENC, VAAPI, VideoToolbox & QSV Guide"
date: "2026-12-18"
lane: "03"
slug: "ffmpeg-hardware-acceleration-nvenc-vaapi-videotoolbox-qsv-guide"
author: "AllieCat Productions"
description: "Move FFmpeg decoding and encoding onto the GPU: the five -hwaccel flags, NVENC, QSV, VAAPI and VideoToolbox options, plus hwupload and scaling filters."
tags: ["ffmpeg", "hardware-acceleration", "nvenc", "qsv", "vaapi"]
draft: false
categories: ["Creator Workflows"]
review_passes: 3
---

# FFmpeg Hardware Acceleration: NVENC, VAAPI, VideoToolbox & QSV Guide

FFmpeg moves decoding and encoding onto the GPU through a small set of documented options. The official documentation defines `-hwaccel`, `-hwaccel_device`, `-hwaccel_output_format`, `-init_hw_device`, and `-filter_hw_device` (ffmpeg.html, accessed 2026-12-18), documents the NVENC, QSV, and VAAPI encoder families (ffmpeg-codecs.html, accessed 2026-12-18), and documents the hardware filter plumbing -- `hwupload`, `hwdownload`, `scale_cuda`, and the VAAPI/VideoToolbox filter sections (ffmpeg-filters.html, accessed 2026-12-18). Every quote below comes from those three live pages; observations from the local binary are labeled separately.

## Quick Copy-Paste Summary

```bash
# CUDA: decode on the GPU, keep decoded frames on the GPU, encode with NVENC
ffmpeg -hwaccel cuda -hwaccel_output_format cuda -i input.mp4 -c:v h264_nvenc -preset p5 output.mp4

# Intel QSV: quality-based rate control via global_quality
ffmpeg -hwaccel qsv -i input.mp4 -c:v h264_qsv -global_quality 26 output.mp4

# VAAPI: encoders only accept VAAPI surfaces, so bind the device explicitly
ffmpeg -init_hw_device vaapi=hw -hwaccel vaapi -hwaccel_device hw -hwaccel_output_format vaapi -i input.mp4 -c:v h264_vaapi output.mp4

# Software input -> VAAPI encode: upload frames with the hwupload filter
# (format=nv12 is the practical convention for 8-bit VAAPI input; use format=p010 for 10-bit)
ffmpeg -init_hw_device vaapi=hw -filter_hw_device hw -i input.mp4 -vf 'format=nv12,hwupload' -c:v h264_vaapi output.mp4
```

The CUDA line is the documentation's own example shape: "-hwaccel cuda -hwaccel_output_format cuda -i input.mp4 keeps the decoded frames on the CUDA device for filters or encoders that accept CUDA frames" (ffmpeg.html).

## The Five Hardware Options, Quoted From ffmpeg.html

**`-hwaccel[:stream_specifier] hwaccel`** (input, per-stream): "Use hardware acceleration to decode the matching stream(s)." The allowed values are: `none` -- "Do not use any hardware acceleration (the default)."; `auto` -- "Automatically select the hardware acceleration method."; `vdpau`, `dxva2`, and `d3d11va` for the corresponding DirectX/VDPAU APIs; `vaapi` -- "Use VAAPI (Video Acceleration API) hardware acceleration."; `qsv` -- "Use the Intel QuickSync Video acceleration for video transcoding."; and `videotoolbox` -- "Use Video Toolbox hardware acceleration."

Two documented caveats matter in practice. For QSV: "Unlike most other values, this option does not enable accelerated decoding (that is used automatically whenever a qsv decoder is selected), but accelerated transcoding, without copying the frames into the system memory. For it to work, both the decoder and the encoder must support QSV acceleration and no filters must be used." And for VideoToolbox: "Use Video Toolbox hardware acceleration. This option has no effect if the selected hwaccel is not available or not supported by the chosen decoder. Note that most acceleration methods are intended for playback and will not be faster than software decoding on modern CPUs."

One documentation quirk worth knowing: `cuda` is not listed among the allowed `-hwaccel` values in the value list, yet the documentation's own `-hwaccel_output_format` example uses `-hwaccel cuda`, and the local ffmpeg 9.0-full Windows build accepted `-hwaccel cuda` at parse time without complaint (observed via local ffmpeg CLI). Treat `cuda` as valid; the value list is simply incomplete.

**`-hwaccel_device[: stream_specifier] hwaccel_device`** (input, per-stream): "Select a device to use for hardware acceleration. This option only makes sense when the -hwaccel option is also specified. It can either refer to an existing device created with -init_hw_device by name, or it can create a new device as if -init_hw_device type: hwaccel_device were called immediately before."

**`-hwaccel_output_format[: stream_specifier] format`** (input, per-stream): "Request a pixel format for frames produced by hardware-accelerated decoding. Specify this option before the corresponding -i." So the flag must come before the input file. "Specifying a software pixel format requests a download to system memory in that format."

**`-init_hw_device type [= name][: device[, key=value ...]]`**: "Initialise a new hardware device of type type called name, using the given device parameters. If no name is specified it will receive a default name of the form "type%d"." Device meaning depends on type: for CUDA, "device is the number of the CUDA device", and options such as `primary_ctx` are recognized. This is how you name a device so `-hwaccel_device` and `-filter_hw_device` can refer to it.

**`-filter_hw_device name`**: "Pass the hardware device called name to all filters in any filter graph. This can be used to set the device to upload to with the hwupload filter, or the device to map to with the hwmap filter. Other filters may also make use of this parameter when they require a hardware device. Note that this is typically only required when the input is not already in hardware frames."

## Hardware Encoder Families, Quoted From ffmpeg-codecs.html

**NVENC**: "The h264_nvenc, hevc_nvenc and av1_nvenc encoders use NVIDIA NVENC hardware to encode H.264, HEVC and AV1 video, respectively. Building them requires the ffnvcodec headers provided by nv-codec-headers. They are autodetected by configure; they can also be enabled explicitly with --enable-ffnvcodec and --enable-nvenc."

Generic options map onto NVENC settings: "The bitrate options b, maxrate and bufsize set the average bitrate, the maximum bitrate and the VBV buffer size; the NVENC default for b is '2M'. g sets the GOP length, with 0 requesting intra-only encoding. bf sets the number of B-frames between non-B-frames. refs sets the number of reference frames in each reference list."

Presets: "preset integer Select the encoding preset using a named value from the table (recommended) or its integer. The range is 0 to 9; the default is 'p4' (6)." The named values: `slow` -- "Deprecated alias for high quality with two passes (0)."; `medium` -- "Deprecated alias for high quality with one pass (1)."; `fast` -- "Deprecated alias for high performance with one pass (2)."; `p1` -- "Fastest, lowest quality (3)."; `p2` -- "Faster, lower quality (4)."; `p3` -- "Fast, low quality (5)."; `p4` -- "Medium (6); the default."; `p5` -- "Slow, good quality (7)."; `p6` -- "Slower, better quality (8)."; `p7` -- "Slowest, best quality (9)." The docs recommend using "p1" through "p7" with `tune` and `multipass` instead of the deprecated aliases.

**QSV**: "The family of Intel QuickSync Video encoders (MPEG-2, H.264, HEVC, JPEG/MJPEG, VP9, AV1)." Rate control is selected automatically from what you pass: "The ratecontrol method is selected as follows: When global_quality is specified, a quality-based mode is used. Specifically this means either CQP - constant quantizer scale, when the qscale codec flag is also set (the -qscale ffmpeg option). LA_ICQ - intelligent constant quality with lookahead, when the look_ahead option is also set. ICQ - intelligent constant quality otherwise. For the ICQ modes, global quality range is 1 to 51, with 1 being the best quality. Otherwise when the desired average bitrate is specified with the b option, a bitrate-based mode is used. LA - VBR with lookahead, when the look_ahead option is specified. VCM - video conferencing mode, when the vcm option is set. CBR - constant bitrate, when maxrate is specified and equal to the average bitrate. VBR - variable bitrate, when maxrate is specified, but is higher than the average bitrate. AVBR - average VBR mode, when maxrate is not specified, both avbr_accuracy and avbr_convergence are set to non-zero. This mode is available for H264 and HEVC on Windows."

**VAAPI**: "Wrappers for hardware encoders accessible via VAAPI. These encoders only accept input in VAAPI hardware surfaces. If you have input in software frames, use the hwupload filter to upload them to the GPU. The following standard libavcodec options are used: g / gop_size bf / max_b_frames profile."

**VideoToolbox scope note**: the codecs page contains zero mentions of VideoToolbox (checked against the live page). VideoToolbox appears in ffmpeg.html as an allowed `-hwaccel` value ("Use Video Toolbox hardware acceleration") and in ffmpeg-filters.html as its own filter section. On the local ffmpeg 9.0-full Windows build, `ffmpeg -h encoder=h264_videotoolbox` reports "Codec 'h264_videotoolbox' is not recognized by FFmpeg" (observed via local ffmpeg CLI) -- the encoder ships with Apple-platform builds, consistent with the filters documentation saying VideoToolbox "is auto detected when building ffmpeg for an Apple platform such as macOS." On a local macOS build (ffmpeg 9.1, observed via local ffmpeg CLI), the same command lists "Encoder h264_videotoolbox [VideoToolbox H.264 Encoder]" -- present exactly where the docs say it should be.

## Hardware Filters, Quoted From ffmpeg-filters.html

**`hwupload`**: "Upload system memory frames to hardware surfaces. The device to upload to must be supplied when the filter is initialised. If using ffmpeg, select the appropriate device with the -filter_hw_device option or with the derive_device option. The input and output devices must be of different types and compatible - the exact meaning of this is system-dependent, but typically it means that they must refer to the same underlying hardware context (for example, refer to the same graphics card)." It also accepts `derive_device type`, which derives a new device from the device the input frames came from.

**`hwdownload`**: "Download hardware frames to system memory. The input must be in hardware frames, and the output a non-hardware format. Not all formats will be supported on the output - it may be necessary to insert an additional format filter immediately following in the graph to get the output in a supported format."

**`scale_cuda`**: "Scale (resize) and convert (pixel format) the input video, using accelerated CUDA kernels. Setting the output width and height works in the same way as for the scale filter." Options: `w`/`h` -- "Set the output video dimension expression. Default value is the input dimension. Allows for the same expressions as the scale filter." And `interp_algo`: `nearest` ("Nearest neighbour Used by default if input parameters match the desired output."), `bilinear`, `bicubic` ("Bicubic This is the default."), and `lanczos` ("High-quality separable Lanczos (windowed sinc). The filter radius can be set with param; the default is 3.").

**`scale_vt`** (VideoToolbox): "Scale and convert the color parameters using VTPixelTransferSession." Options include `w`/`h` ("Set the output video dimension expression. Default value is the input dimension."), plus `color_matrix` and `color_primaries`.

**VAAPI filter section**: "VAAPI Video filters are usually used with VAAPI decoder and VAAPI encoder... To enable compilation of these filters you need to configure FFmpeg with --enable-vaapi. To use vaapi filters, you need to setup the vaapi device correctly." The documented VAAPI filter family includes `overlay_vaapi`, `tonemap_vaapi`, `hstack_vaapi`, `vstack_vaapi`, `xstack_vaapi`, `pad_vaapi`, and `drawbox_vaapi`.

**Scope note on `scale_vaapi`**: the filters documentation page does not mention `scale_vaapi` (checked against the live page). The local ffmpeg 9.0-full Windows build does list it: "scale_vaapi V->V Scale to/from VAAPI surfaces." (observed via local ffmpeg CLI). Use it; the docs page simply omits it from the VAAPI section.

## Common Failure Modes & Practical Fixes

- **`-hwaccel_output_format` placed after `-i`**: the docs say to specify it before the corresponding input; after `-i` it will not apply to that stream's decoding.
- **QSV pipeline breaks when a filter is inserted**: QSV acceleration requires "both the decoder and the encoder must support QSV acceleration and no filters must be used." Put scaling/processing elsewhere or accept software frames between stages.
- **VAAPI encoder rejects software input**: VAAPI encoders "only accept input in VAAPI hardware surfaces" -- insert `hwupload` (with `-filter_hw_device` or `derive_device`) before the encoder.
- **hwupload device mismatch**: input and output devices "must be of different types and compatible - ... typically it means that they must refer to the same underlying hardware context (for example, refer to the same graphics card)." On multi-GPU boxes, name devices with `-init_hw_device` and reference them by name.
- **VideoToolbox missing on non-Apple builds**: the encoder is auto-detected only on Apple platforms; on other builds the codec is not recognized (confirmed on the local Windows 9.0-full binary).
- **Expecting decoding speedups**: the docs warn "most acceleration methods are intended for playback and will not be faster than software decoding on modern CPUs." Hardware decoding shines when frames stay on the GPU for encoding.

## Related FFmpeg Guides

Keep this guide beside the other FFmpeg guides in the AllieCat library: scaling/crop/pad with `sws` flags, stream mapping and `movflags`, durations and expressions, and CRF/preset/pixel-format guides. The pattern across all of them is the same: fix the option order, keep frames on the GPU as long as possible, and download to system memory only where a software stage or output container demands it.

## Sources

- [FFmpeg documentation (ffmpeg.html)](https://ffmpeg.org/ffmpeg.html) (accessed 2026-12-18)
- [FFmpeg codecs documentation (ffmpeg-codecs.html)](https://ffmpeg.org/ffmpeg-codecs.html) (accessed 2026-12-18)
- [FFmpeg filters documentation (ffmpeg-filters.html)](https://ffmpeg.org/ffmpeg-filters.html) (accessed 2026-12-18)

*Published by AllieCat Productions (online digital publishing & tools).*
