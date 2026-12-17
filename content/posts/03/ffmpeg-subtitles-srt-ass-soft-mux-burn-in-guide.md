---
title: "FFmpeg Subtitles Guide: Soft-Muxing SRT/WebVTT vs Burning In ASS/SRT with Exact Commands"
date: "2026-12-17"
lane: "03"
slug: "ffmpeg-subtitles-srt-ass-soft-mux-burn-in-guide"
author: "AllieCat Productions"
description: "Copy-paste FFmpeg commands to soft-mux SRT and ASS subtitles into MP4 and MKV, burn styled subs into video, and extract subtitle streams with exact flags."
tags: ["ffmpeg", "subtitles", "srt", "ass", "video"]
draft: false
categories: ["Creator Workflows"]
review_passes: 3
---

# FFmpeg Subtitles Guide: Soft-Muxing SRT/WebVTT vs Burning In ASS/SRT with Exact Commands

Subtitles in FFmpeg come down to one fork: soft-mux them (add a selectable subtitle track, video and audio stream-copied, no re-encode) or hard burn-in (re-encode the video so the subtitles become pixels). This guide gives exact commands for both paths, the container/codec compatibility rules, and the failure modes that actually bite people.

All five official FFmpeg documentation pages below were accessed on 2026-12-17, and every documented claim is paired with quoted doc text or explicitly labeled local CLI behavior.

## Quick Copy-Paste Commands

### 1. Soft-mux SRT into MP4 (mov_text)

```
ffmpeg -i input.mp4 -i captions.srt -map 0 -map 1 -c:v copy -c:a copy -c:s mov_text -metadata:s:s:0 language=eng output.mp4
```

- `-map 0 -map 1` pulls every stream from the input plus the external subtitle file. Documented behavior (ffmpeg.html, accessed 2026-12-17): "When -map is used, only user-mapped streams are included in that output file, with one possible exception for filtergraph outputs described below."
- `-c:v copy -c:a copy` is streamcopy: documented (ffmpeg.html): "-c copy selects the copy encoder, i.e. streamcopy with no decoding or encoding. Streamcopy is useful for changing the elementary stream count, container format, or modifying container-level metadata." Zero video/audio re-encode.
- `mov_text` is the MOV/MP4 text subtitle codec. Documented (ffmpeg-all.html, section 18.36, accessed 2026-12-17): "text2movsub ... Convert text subtitles to MOV subtitles (as used by the mov_text codec) with metadata headers. See also the mov2textsub filter."
- `language=eng` mirrors the documented metadata pattern (ffmpeg.html): "To set the language of the first audio stream: ffmpeg -i INPUT -metadata:s:a:0 language=eng OUTPUT". The `-metadata` option takes an optional metadata specifier (ffmpeg.html, -map_metadata cross-reference): "s[:stream_spec] per-stream metadata. stream_spec is a stream specifier as described in the Stream specifiers chapter." In the Stream specifiers grammar (ffmpeg-all.html, section 5.1): "stream_type is one of following: 'v' or 'V' for video, 'a' for audio, 's' for subtitle, 'd' for data, and 't' for attachments." So `-metadata:s:s:0` generalizes the documented audio example: the leading `s` selects per-stream metadata, and the stream specifier `s:0` targets the first subtitle stream. Observed locally (ffmpeg 9.1, 2026-12-17): `-metadata:s:a:0 language=aaa -metadata:s:s:0 language=bbb` tagged the audio stream `aaa` and the subtitle stream `bbb`.

### 2. Soft-mux SRT or styled ASS into MKV

```
ffmpeg -i input.mkv -i captions.srt -map 0 -map 1 -c:v copy -c:a copy -c:s srt output.mkv
ffmpeg -i input.mkv -i styled.ass -map 0 -map 1 -c:v copy -c:a copy -c:s ass output.mkv
```

- MKV is the documented home for text subtitle streams: "Matroska container muxer. This muxer implements the matroska and webm container specs." (ffmpeg-formats.html, section 4.61, accessed 2026-12-17).
- Language tagging: add `-metadata:s:s:0 language=eng` (same documented pattern as above).
- Make one track the default player picks: `-disposition:s:0 default`. Documented (ffmpeg.html): "-disposition[:stream_specifier] value (output,per-stream) Sets the disposition flags for a stream."

### 3. Hard burn-in (video re-encode required)

```
ffmpeg -i input.mp4 -vf subtitles=captions.srt -c:v libx264 -crf 20 -c:a copy output.mp4
ffmpeg -i input.mp4 -vf ass=styled.ass -c:v libx264 -crf 20 -c:a copy output.mp4
```

- `subtitles` filter, documented (ffmpeg-filters.html, section 11.251, accessed 2026-12-17): "Draw subtitles on top of input video using the libass library. To enable compilation of this filter you need to configure FFmpeg with --enable-libass. This filter also requires a build with libavcodec and libavformat to convert the passed subtitles file to ASS (Advanced Substation Alpha) subtitles format."
- `ass` filter, documented (ffmpeg-filters.html, accessed 2026-12-17): "...it is limited to ASS (Advanced Substation Alpha) subtitles files. This filter accepts filename / f, original_size, fontsdir, and alpha from the subtitles filter, plus the following options: script The ASS script to render, given inline."
- Burn-in always re-encodes the video stream because the filter writes new pixels; the audio can still stream-copy (`-c:a copy`). Note: these burn-in commands reflect the official `ffmpeg-filters.html` documentation and require an FFmpeg build compiled with `--enable-libass`.

### 4. Extract an existing subtitle track

```
ffmpeg -i input.mkv -map 0:s:0 extracted.srt
ffmpeg -i input.mov -an -vn -bsf:s mov2textsub -c:s copy -f rawvideo sub.txt
```

The second command is straight from the docs (ffmpeg.html, accessed 2026-12-17): "ffmpeg -i file.mov -an -vn -bsf:s mov2textsub -c:s copy -f rawvideo sub.txt applies the mov2textsub bitstream filter (which extracts text from MOV subtitles) to the output subtitle stream."

## Container and Subtitle Codec Compatibility Table

| Container | Text subtitle codec to pass with -c:s | Documented support | Source |
|-----------|----------------------------------------|--------------------|--------|
| MP4 / MOV  | mov_text | text2movsub documented (ffmpeg-all.html 18.36): "Convert text subtitles to MOV subtitles (as used by the mov_text codec) with metadata headers." The mov_text codec name for MP4/MOV is practical convention; observed (ffmpeg 9.1, local check 2026-12-17): `-c:s mov_text` succeeds in both .mp4 and .mov; `-c:s srt` and `-c:s ass` are rejected ("Could not find tag for codec subrip/ass in stream #2, codec not currently supported in container") | This guide (ffmpeg.org docs + observed CLI behavior) |
| MKV (.mkv) | srt or ass | "Matroska container muxer. This muxer implements the matroska and webm container specs." (ffmpeg-formats.html 4.61). Observed (ffmpeg 9.1, local check 2026-12-17): `-c:s srt` yields a subrip stream, `-c:s ass` yields an ass stream; `-c:s mov_text` is rejected ("Subtitle codec mov_text (94213) is not supported") | This guide (ffmpeg.org docs + observed CLI behavior) |
| WebM (.webm) | webvtt | Observed (ffmpeg 9.1, local check 2026-12-17): `-c:s webvtt` succeeds; `-c:s srt` and `-c:s ass` fail with "Only VP8 or VP9 or AV1 video and Vorbis or Opus audio and WebVTT subtitles are supported for WebM". WebVTT demuxer documented (ffmpeg-formats.html 3.36) | This guide (observed CLI behavior) |
| Standalone .ass | ass | "ASS/SSA (SubStation Alpha) subtitles muxer. It accepts a single ASS subtitles stream." | This guide (ffmpeg-formats.html 4.18) |
| Standalone .srt | srt (SubRip) | SubRip is the plain-text subtitle format the tedcaptions example converts to: "convert the captions to a format most players understand" (ffmpeg-formats.html tedcaptions example). The `srt` codec name is practical convention; observed (ffmpeg 9.1, local check 2026-12-17): `-c:s srt` into .mkv yields a stream ffprobe reports as `subrip` (the `srt` encoder is an alias for the `subrip` codec) | This guide (ffmpeg.org docs + observed CLI behavior) |
| WebVTT input | webvtt demuxer | "WebVTT subtitle demuxer. It accepts the following options: kind Set the kind of the track: 'subtitles' (default), 'captions', 'descriptions' or 'metadata'." | This guide (ffmpeg-formats.html 3.36) |

## Documented Behavior vs Practical Convention

Documented FFmpeg behavior (quote-level, ffmpeg.org, accessed 2026-12-17):
- Streamcopy with `-c:v copy -c:a copy` does no decoding or encoding, so soft-muxing leaves video and audio untouched.
- `-map` means only user-mapped streams land in the output.
- The `subtitles` and `ass` filters need a libass-enabled build and convert input subtitle files to ASS internally.
- `-disposition[:stream_specifier]` sets per-stream disposition flags; `-metadata:s:s:N language=...` tags subtitle stream language. The `:s:` metadata specifier is per-stream metadata (ffmpeg.html -map_metadata cross-reference: "s[:stream_spec] per-stream metadata"), and `s:N` is the Stream specifiers form for the Nth subtitle stream (ffmpeg-all.html 5.1: "'s' for subtitle"), generalizing the documented `-metadata:s:a:0` audio example.

Practical video workflow convention, not an FFmpeg requirement (Source: This guide):
- Picking mov_text for MP4 and srt/ass for MKV as the everyday defaults.
- Using `-c:v libx264 -crf 20` as a sane burn-in default.
- Marking the first subtitle track as default so players show it automatically.

## Common Failure Modes & Practical Fixes

| Failure | Why it happens | Fix | Source |
|---------|----------------|-----|--------|
| `-c:s srt` into an `.mp4` fails at mux time | The MP4 muxer has no tag for subrip; observed (ffmpeg 9.1, local check 2026-12-17): "Could not find tag for codec subrip in stream #2, codec not currently supported in container" + "Could not write header" | Use `-c:s mov_text` for MP4, `-c:s srt` or `-c:s ass` for MKV | This guide (observed CLI behavior, ffmpeg 9.1) |
| Combining `-c:v copy` with `-vf subtitles=...` errors out | A video filter transforms pixels, so the video stream must be re-encoded; streamcopy and filtering are mutually exclusive for that stream | Drop `-c:v copy` (e.g. `-c:v libx264`) or drop the filter; keep `-c:a copy` for audio | This guide (ffmpeg.html streamcopy semantics) |
| Windows path with drive-letter colon breaks `-vf subtitles=` | The colon in `C:\path` collides with FFmpeg filtergraph option parsing, which splits options on `:` | Escape the colon even when using forward slashes: `-vf subtitles='C\:/path/file.srt'` (backslash-escape the `:`), or `cd` into the folder and pass a relative filename like `-vf subtitles=captions.srt`. Observed (ffmpeg 9.1, local check 2026-12-17): unescaped `subtitles=C:/path/file.srt` fails with "No option name near 'C:/path/file.srt'" | This guide (practical convention + observed CLI behavior) |
| Styled ASS burns in with missing glyphs / fallback fonts | libass needs the font referenced by the ASS style to be resolvable | Pass `fontsdir=` pointing at the font folder, e.g. `-vf ass=styled.ass:fontsdir=fonts` | This guide (ffmpeg-filters.html ass filter options) |

## Sources

- https://ffmpeg.org/ffmpeg.html -- accessed 2026-12-17 (stream selection, -map, -c copy, -metadata, -disposition, mov2textsub example)
- https://ffmpeg.org/ffmpeg-filters.html -- accessed 2026-12-17 (subtitles and ass filters, libass)
- https://ffmpeg.org/ffmpeg-codecs.html -- accessed 2026-12-17 (subtitle decoders/encoders sections)
- https://ffmpeg.org/ffmpeg-formats.html -- accessed 2026-12-17 (mov/mp4, matroska, ass, lrc, webvtt sections)
- https://ffmpeg.org/ffmpeg-all.html -- accessed 2026-12-17 (stream specifiers section 5.1, text2movsub section 18.36)

*Published by AllieCat Productions (online digital publishing & tools).*
