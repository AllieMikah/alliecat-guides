---
title: "llama.cpp Multimodal Vision and Audio Guide: mmproj Setup and llama-server Endpoints"
date: "2026-12-17"
lane: "01"
slug: "llama-cpp-multimodal-vision-audio-mtmd-cli-server-guide"
author: "AllieCat Productions"
description: "Run vision and audio models locally with llama.cpp: mmproj setup, llama-server multimodal flags, OpenAI-compatible payloads, and common failure modes."
tags: ["llama-cpp", "multimodal-ai", "local-llm", "vision-models", "llama-server", "gguf"]
draft: false
categories: ["Local AI Hardware"]
review_passes: 3
---

# llama.cpp Multimodal Vision and Audio Guide: mmproj Setup and llama-server Endpoints

Multimodal support lets a local llama.cpp model look at images and listen to
audio. It works by encoding images into embeddings with a separate model
component, then feeding those embeddings into the language model:

> Multimodal support in `llama.cpp` works by encoding images into embeddings using a separate model component, and then feeding these embeddings into the language model.

One warning up front, straight from the upstream docs:

> It is under **very heavy development**, and **breaking changes are expected**.

## Quick Copy-Paste Summary / Deliverable

```bash
# 1) Convert an HF vision checkpoint to GGUF; --mmproj also emits the projector file
python convert_hf_to_gguf.py Qwen/Qwen2.5-VL-7B-Instruct --outfile qwen25vl.gguf --mmproj

# 2) Start the server with model + projector
llama-server -m qwen25vl.gguf --mmproj qwen25vl-mmproj.gguf --host 127.0.0.1 --port 8080

# 3) Ask about an image on the OpenAI-compatible chat endpoint
curl http://127.0.0.1:8080/v1/chat/completions -H 'Content-Type: application/json' -d '{"model": "vision", "messages": [{"role": "user", "content": [{"type": "text", "text": "What is in this image?"}, {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64,/9j/4AAQSkZJRg..."}}]}]}'

# 4) Audio input (mp3, wav, or flac)
curl http://127.0.0.1:8080/v1/chat/completions -H 'Content-Type: application/json' -d '{"model": "audio", "messages": [{"role": "user", "content": [{"type": "text", "text": "What is said in this clip?"}, {"type": "input_audio", "input_audio": {"data": "base64-of-mp3"}}]}]}'
```

The exact command-line shape of `convert_hf_to_gguf.py` is not spelled out in
the two documents below; the invocation above is a practical convention built
from the documented `--mmproj` flag.

## Exact Configuration / Step-by-Step Walkthrough

### Step 1 - The two-file requirement

Multimodal runs need two GGUF files working together:

> Consequently, running a multimodal model typically requires two GGUF files:
> 1. The standard language model file.
> 2. A corresponding **multimodal projector (`mmproj`)** file, which handles the image encoding and projection.

### Step 2 - Obtain the model and the projector

Projectors are not interchangeable:

> Multimodal projector (`mmproj`) files are specific to each model architecture.

> For the following models, you can use `convert_hf_to_gguf.py` with `--mmproj` flag to get the `mmproj` file:

- Gemma 3 (note: the 1B variant does not have vision support)
- SmolVLM and SmolVLM2 (from HuggingFaceTB)
- Pixtral 12B (only works with a `transformers`-compatible checkpoint)
- Qwen 2 VL and Qwen 2.5 VL
- Mistral Small 3.1 24B
- InternVL 2.5 and InternVL 3 (note: conversion of the `InternVL3-*-hf` model is not supported, only the non-HF version is; the `InternLM2Model` text model is not supported)
- MiniCPM-V 4.6 (requires the standard `transformers` v5.7.0+ checkpoint)

Older models have per-model guides instead (conversion scripts live under
`tools/mtmd/legacy-models`): LLaVA, MobileVLM, GLM-Edge, MiniCPM-V 2.5 and
2.6, MiniCPM-o 2.6, MiniCPM-V 4.0, MiniCPM-o 4.0, MiniCPM-V 4.5, and IBM
Granite Vision. A pre-quantized model list is maintained upstream in
`docs/multimodal.md`.

Upstream's history note, verbatim from `tools/mtmd/README.md`:

> `mtmd-cli` was added, consolidating the various model-specific CLIs into a single tool powered by `libmtmd`.

That file documents no CLI flags for `mtmd-cli`, so this guide keeps
`llama-server` as the documented primary path and invents no flags.

### Step 3 - Start llama-server with multimodal enabled

> Multimodal support was added in [#12898](https://github.com/ggml-org/llama.cpp/pull/12898) and is currently an experimental feature.
> It is currently available in the following endpoints:
> - The OAI-compatible chat endpoint.
> - The non-OAI-compatible completions endpoint.
> - The non-OAI-compatible embeddings endpoint.

| Flag | Meaning | Default / env |
| --- | --- | --- |
| `-m, --model FNAME` | model path to load | (env: LLAMA_ARG_MODEL) |
| `-mm, --mmproj FILE` | path to a multimodal projector file; note: if -hf is used, this argument can be omitted | (env: LLAMA_ARG_MMPROJ) |
| `-mmu, --mmproj-url URL` | URL to a multimodal projector file | (env: LLAMA_ARG_MMPROJ_URL) |
| `--mmproj-auto, --no-mmproj, --no-mmproj-auto` | whether to use multimodal projector file (if available), useful when using -hf | default: enabled (env: LLAMA_ARG_MMPROJ_AUTO) |
| `--mmproj-offload, --no-mmproj-offload` | whether to enable GPU offloading for multimodal projector | default: enabled (env: LLAMA_ARG_MMPROJ_OFFLOAD) |
| `-mmdev, --mmproj-device DEVICE` | device to use for multimodal projector (none = do not offload); use --list-devices to see available devices | default: follows --device (env: MTMD_BACKEND_DEVICE) |
| `--image-min-tokens N` | minimum number of tokens each image can take, only used by vision models with dynamic resolution | default: read from model (env: LLAMA_ARG_IMAGE_MIN_TOKENS) |
| `--image-max-tokens N` | maximum number of tokens each image can take, only used by vision models with dynamic resolution | default: read from model (env: LLAMA_ARG_IMAGE_MAX_TOKENS) |
| `--media-path PATH` | directory for loading local media files; files can be accessed via file:// URLs using relative paths | default: disabled |
| `--media-allow-private-urls` | allow http(s) media URLs (e.g. image_url) that point to local or private addresses | default: disabled, only public addresses (env: LLAMA_ARG_MEDIA_ALLOW_PRIVATE_URLS) |

### Step 4 - Image payloads on /v1/chat/completions

> For multimodal input (typed content, `messages[i].content[j]`):
> - If `type == "image_url"`:
>     - `image_url.url` can be a remote URL, base64 (raw or URI-encoded via `data:image/...;base64`) or path to local file
>     - Accepts jpeg, png, gif, bmp, tga and pnm (decoded by `Wuffs`); webp needs ffmpeg in PATH

Local files need two things:

> Note: for local file, make sure to set `--media-path`. File path must be prefixed by `file://`

### Step 5 - Audio (and video) payloads

> - If `type == "input_audio"`:
>     - Either `input_audio.data` or `input_audio.url` can be specified, can be a remote URL, raw base64 or path to local file
>     - Accepts formats supported by `miniaudio` (mp3, wav, flac)
>     - `input_audio.format` will be ignored, the file format will be determined automatically

> - If `type == "input_video"`:
>     - Either `input_video.data` or `input_video.url` can be specified, can be a remote URL, raw base64 or path to local file
>     - Accepts formats supported by `ffmpeg`
>     - Models that hear their video (LFM3-Omni) also get its soundtrack, the audio of each group of frames follows them

### Step 6 - The non-OAI endpoints: multimodal_data

On the non-OAI-compatible completions endpoint, a prompt can be a JSON object:

> A JSON object which optionally contains multimodal data: `{ "prompt_string": "string", "multimodal_data": ["base64"] }`

> Note for `multimodal_data` in JSON object prompts. This should be an array of strings, containing base64 encoded multimodal data such as images and audio. There must be an identical number of MTMD media markers in the string prompt element which act as placeholders for the data provided to this parameter. The multimodal data files will be substituted in order.

Example request body (marker string per the docs, e.g. `<__media__>`):

```json
{
  "prompt": {
    "prompt_string": "<__media__> Describe this image in detail.",
    "multimodal_data": ["<base64-encoded-jpeg>"]
  }
}
```

A client should check `/models` or `/v1/models` for the `multimodal`
capability before sending a multimodal request; clients must not specify
`multimodal_data` unless the server reports it.

## Flags and Payload Reference

Payload parts accepted in `messages[i].content[j]`:

| Part | Fields | Accepted inputs | Format notes |
| --- | --- | --- | --- |
| `image_url` | `image_url.url` | remote URL, raw base64, `data:image/...;base64` URI, local file path | jpeg, png, gif, bmp, tga, pnm via Wuffs; webp needs ffmpeg in PATH |
| `input_audio` | `input_audio.data` or `input_audio.url` | remote URL, raw base64, local file path | mp3, wav, flac via miniaudio; `input_audio.format` ignored, detected automatically |
| `input_video` | `input_video.data` or `input_video.url` | remote URL, raw base64, local file path | formats supported by ffmpeg; audio-capable models (LFM3-Omni) also get the soundtrack |

The embeddings endpoint supports multimodal embeddings too: each element of
`input` can be an object with a `content` array using the same parts as
`/v1/chat/completions`.

## Common Failure Modes & Practical Fixes

| Symptom | Cause | Fix |
| --- | --- | --- |
| Image parts ignored or rejected | `--mmproj` not supplied on llama-server | Pass `-mm/--mmproj FILE`, or use `-hf` (projector auto-resolution is enabled by default) |
| Projector rejected or garbage output | projector does not match the base GGUF | Keep them paired: projector files are specific to each model architecture |
| Local file not loaded | missing `file://` prefix or no `--media-path` | Set `--media-path PATH` and prefix the path with `file://` |
| webp image fails | ffmpeg not in PATH | Install ffmpeg, or re-encode to png/jpeg |
| http(s) image URL on a LAN address refused | `--media-allow-private-urls` is disabled by default | Pass `--media-allow-private-urls`, or serve media from a public address |
| High-res image eats the context window | images consume tokens; dynamic-resolution models scale with pixel count | Practical convention: downscale before sending, or bound cost with `--image-min-tokens` / `--image-max-tokens` on dynamic-resolution models |
| multimodal_data substitution fails | marker count does not match the base64 array length | Keep an identical number of MTMD media markers and data entries; check the `multimodal` capability on `/models` first |
| `input_audio.format` seems ignored | documented behavior | Format is determined automatically; send mp3, wav, or flac and let miniaudio decode |

## Sources

- https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/mtmd/README.md (accessed 2026-12-17)
- https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
