---
title: "FFmpeg Audio Extraction, Channel Downmixing & Resampling Guide: Lossless Demux, Stereo/Mono & Pan Filter"
date: "2026-12-17"
lane: "03"
slug: "ffmpeg-audio-extraction-channel-mixing-resampling-guide"
author: "AllieCat Productions"
description: "Copy-paste FFmpeg commands for lossless audio extraction, stereo and mono downmixing, and sample-rate resampling with the pan, amerge, and amix filters."
tags: ["ffmpeg", "audio", "command-line"]
draft: false
categories: ["Creator Workflows"]
review_passes: 3
---

# FFmpeg Audio Extraction, Channel Downmixing & Resampling Guide: Lossless Demux, Stereo/Mono & Pan Filter

Audio work in FFmpeg comes down to four moves: strip the video, copy or re-encode the audio stream, decide how many channels go into the output, and pin the sample rate. The commands below were tested locally on FFmpeg 9.0, and every quoted definition comes straight from the official ffmpeg.org manual pages.

## Quick Copy-Paste Summary / Deliverable

```bash
# 1. Lossless audio extraction: drop video, copy the audio stream untouched
ffmpeg -i input.mkv -vn -c:a copy audio.m4a

# 2. Stereo WAV export: encode to PCM, force two channels
ffmpeg -i input.mkv -vn -ac 2 -c:a pcm_s16le stereo.wav

# 3. Mono downmix: one channel out
ffmpeg -i input.mkv -vn -ac 1 -c:a pcm_s16le mono.wav

# 4. Pin the sample rate with the aresample filter
ffmpeg -i input.mkv -vn -c:a pcm_s16le -af aresample=44100 resampled.wav

# 5. Channel isolation: keep only the left channel of a stereo stream
ffmpeg -i stereo.wav -af "pan=1|c0=c0" left_only.wav
```

Command 1 is the lossless demux: `-vn` drops the video, and `-c:a copy` carries the original audio bytes straight through with no re-encode. Commands 2 and 3 re-encode into PCM while `-ac` sets the channel count. Command 4 uses the `aresample` filter for explicit filtergraph resampling; the `-ar` option sets the output sample rate directly. Command 5 uses `pan` to isolate one channel.

## Exact Configuration / Step-by-Step Walkthrough

**Step 1 -- Strip the video and copy the audio.** The manual documents `-vn` this way: "The -vn / -an / -sn / -dn options can be used to skip inclusion of video, audio, subtitle and data streams respectively, whether manually mapped or automatically selected, except for those streams which are outputs of complex filtergraphs." For the codec side, "codec is the name of a decoder/encoder or a special value copy (output only) to indicate that the stream is not to be re-encoded. For example ffmpeg -i INPUT -map 0 -c:v libx264 -c:a copy OUTPUT encodes all video streams with libx264 and copies all audio streams." So `ffmpeg -i input.mkv -vn -c:a copy audio.m4a` gives you the untouched audio track in one line.

**Step 2 -- Pick the exact stream you want.** Without `-map`, FFmpeg performs automatic stream selection, and the documented criteria are: "for video, it is the stream with the highest resolution, for audio, it is the stream with the most channels, for subtitles, it is the first subtitle stream found". The manual also documents the mapping forms: "In the first form, an output stream is created for every stream from the input file with the index input_file_id. If stream_specifier is given, only those streams that match the specifier are used". The specifier letters are documented as: "stream_type is one of following: 'v' or 'V' for video, 'a' for audio, 's' for subtitle, 'd' for data, and 't' for attachments." So `-map 0:a:0` selects the first audio stream of input 0, and `-map 0:a` maps every audio stream of input 0.

**Step 3 -- Set the channel count.** `-ac` is documented as: "Set the number of audio channels. For output streams it is set by default to the number of input audio channels." Use `-ac 1` for a mono downmix and `-ac 2` for stereo output.

**Step 4 -- Pin the sample rate.** Two documented routes exist. The option is documented as: "Set the audio sampling frequency. For output streams it is set by default to the frequency of the corresponding input stream." The filter route uses `aresample`: "Resample the input audio to the specified parameters, using the libswresample library. If none are specified then the filter will automatically convert between its input and output." A local test of `-af aresample=44100` produced a 44100 Hz output exactly as documented.

**Step 5 -- Remap channels with pan.** The `pan` filter is documented as: "Mix channels with specific gain levels. The filter accepts the output channel layout followed by a set of channels definitions. This filter is also designed to efficiently remap the channels of an audio stream." Its parameters take the form `l|outdef|outdef|...`, where `l` is the output channel layout or number of channels, and each `outdef` is `out_name=[gain*]in_name[(+-)[gain*]in_name...]`. So `pan=1|c0=c0` keeps input channel 0 only, and `pan=1|c0=c0+c1` sums both channels into one mono output. The manual also documents the `<` form: if the `=` in a channel specification is replaced by `<`, the gains for that specification are renormalized so that the total is 1, thus avoiding clipping noise -- for example `pan=mono|c0<c0+c1`.

**Step 6 -- Merge or mix multiple streams.** `amerge` is documented as: "Merge two or more audio streams into a single multi-channel stream. All inputs must have the same sample rate, and format. If inputs do not have the same duration, the output will stop with the shortest." `amix` is documented as: "Mixes multiple audio inputs into a single output. Note that this filter only supports float samples (the amerge and pan audio filters support many formats). If the amix input has integer samples then aresample will be automatically inserted to perform the conversion to float samples." Its `inputs` parameter is "The number of inputs. If unspecified, it defaults to 2", and `duration` defaults to the longest input. Use `amerge` when you want separate channels side by side, and `amix` when you want them blended into one stream.

A worked differing-duration example shows both behaviors. Given a 10 s `short.wav` and a 30 s `long.wav`:

```bash
# amerge: the output stops with the shortest input, so merged.wav is 10 s
ffmpeg -i short.wav -i long.wav -filter_complex "[0:a][1:a]amerge=inputs=2[a]" -map "[a]" merged.wav

# amix: duration defaults to the longest input, so mixed.wav runs 30 s
ffmpeg -i short.wav -i long.wav -filter_complex "[0:a][1:a]amix=inputs=2[a]" -map "[a]" mixed.wav
```

With `-filter_complex`, each input gets its own labeled pad (`[0:a]`, `[1:a]`), which is what multi-input filters like `amerge` and `amix` require -- the simple `-af` form only carries one input stream.

## Audio Options & Filter Reference

| Option / Filter | Documented behavior | Example |
| --- | --- | --- |
| `-vn` | Skip inclusion of video in the output | `ffmpeg -i input.mkv -vn -c:a copy audio.m4a` |
| `-c:a copy` | Stream is not re-encoded (output only) | `ffmpeg -i input.mkv -vn -c:a copy audio.m4a` |
| `-map` | Create output streams for matching stream specifiers only | `-map 0:a:0` picks the first audio stream of input 0 |
| `-ac` | Set the number of audio channels | `-ac 1` for mono, `-ac 2` for stereo |
| `-ar` | Set the audio sampling frequency | Set `-ar` to 44100 to pin the rate, or use `aresample=44100` |
| `aresample` | Resample the input audio using the libswresample library | `-af aresample=44100` |
| `pan` | Mix channels with specific gain levels; remap channels | `-af "pan=1\|c0=c0"` keeps the left channel only |
| `amerge` | Merge two or more audio streams into a single multi-channel stream | `-filter_complex "[0:a][1:a]amerge=inputs=2[a]" -map "[a]"` |
| `amix` | Mixes multiple audio inputs into a single output | `-filter_complex "[0:a][1:a]amix=inputs=2[a]" -map "[a]"` |

## Common Failure Modes & Practical Fixes

| Symptom | Why it happens | Fix |
| --- | --- | --- |
| `-c:a copy` together with `-af` filters fails | Tested locally on FFmpeg 9.0 (single-build behavior, not a universal ffmpeg.org docs quote): FFmpeg rejects filtergraphs on copied streams with "Filtergraph 'volume=2' was specified, but codec copy was selected. Filtering and streamcopy cannot be used together." | Drop either the copy or the filter; use `-c:a pcm_s16le` when you want filters |
| Stream-copying into an incompatible container errors out | Tested locally on FFmpeg 9.0 (muxer-dependent): copying an AAC track into `.mp3` with `-c:a copy` exited with "Invalid data found when processing input" and code 22 | Re-encode for the target container, e.g. `-c:a libmp3lame` for `.mp3` |
| Only one audio track appears when the input had several | Automatic stream selection picks a single stream per type, preferring the audio stream with the most channels | Use `-map 0:a` for all audio tracks, or `-map 0:a:0` for the first one |
| Summed channels hit full scale after a `pan` sum | Summing two full-scale channels at gain 1.0 each (`c0=c0+c1`) already reaches +6 dBFS and clips | Keep the sum of gains at or below 1.0, e.g. `pan=mono\|c0=0.5*c0+0.5*c1`, or use the documented `<` form `pan=mono\|c0<c0+c1`, which renormalizes the gains so the total is 1; check levels with the `volumedetect` filter |

## Sources

- https://ffmpeg.org/ffmpeg.html (accessed 2026-12-17)
- https://ffmpeg.org/ffmpeg-filters.html (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
