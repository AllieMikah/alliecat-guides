---
title: "llama.cpp Speculative Decoding, Draft Models & Multi-GPU Splitting Guide"
date: "2026-12-18"
lane: "01"
slug: "llama-cpp-speculative-decoding-draft-models-multi-gpu-guide"
author: "AllieCat Productions"
description: "Speed up local LLM inference with llama.cpp: draft-model speculative decoding flags, n-gram methods, and multi-GPU layer/tensor split modes + recipes."
tags: ["llama.cpp", "speculative-decoding", "multi-gpu", "local-llm"]
draft: false
categories: ["Local AI Hardware"]
review_passes: 3
---

# llama.cpp Speculative Decoding, Draft Models & Multi-GPU Splitting Guide

llama.cpp supports speculative decoding, "a technique that can significantly accelerate token generation by predicting multiple tokens ahead of the main model" (docs/speculative.md, accessed 2026-12-18). It leverages the fact that computing n tokens in a batch is more efficient than computing n sequentially: draft tokens are generated quickly, then verified with the target model in a single batch, which produces substantial speedups when the draft predictions are frequently correct. The `llama-server` application supports several implementations, and a draft-model implementation can be mixed with an implementation without a draft model. This guide quotes the upstream docs directly, separates documented defaults from practical conventions, and ends with copy-paste blocks.

*Version note: this guide tracks `llama.cpp` `master` as of 2026-12-18. The `--spec-*` flags supersede the removed legacy `--draft-max`/`--draft-min` flags -- per the live `tools/server/README.md`: "the argument has been removed. use --spec-draft-n-max or --spec-ngram-mod-n-max".*

## Quick Copy-Paste Summary

Draft-model speculative decoding with an EAGLE-3 drafter (verbatim example from docs/speculative.md):

```bash
llama-server -m Qwen3-4B.gguf -md Qwen3-4B-eagle3.gguf --spec-type draft-eagle3
```

Draft-model speculative decoding with a plain smaller model (`-md` is the short form of `--model-draft`):

```bash
llama-server -m target.gguf -md draft.gguf --spec-type draft-simple
```

No draft model at all -- pure n-gram methods (example pattern from docs/speculative.md):

```bash
llama-server -m model.gguf --spec-type ngram-simple --spec-draft-n-max 64
llama-server -m model.gguf --spec-type ngram-mod --spec-ngram-mod-n-match 24 --spec-ngram-mod-n-min 48 --spec-ngram-mod-n-max 64
```

Multi-GPU layer split (the default mode) with a custom ratio, e.g. GPU 0 gets 75 % and GPU 1 gets 25 %:

```bash
llama-server -m model.gguf --split-mode layer --tensor-split 3,1 -c 8192
```

Confine everything to one specific GPU even though more are visible:

```bash
llama-server -m model.gguf --split-mode none --main-gpu 1
```

Experimental tensor parallelism across NVIDIA GPUs (docs say flash-attn is required in this mode):

```bash
llama-server -m model.gguf --split-mode tensor -fa on -c 8192
```

## Step-by-Step Walkthrough

### 1. Pick the speculative decoding type

`--spec-type` accepts a comma-separated list of types, default `none` (env: `LLAMA_ARG_SPEC_TYPE`). The documented value list is:

```text
none|draft-simple|draft-eagle3|draft-dflash|draft-dflash2|draft-dspark|draft-lilicorr|draft-mtp|ngram-cache|ngram-simple|ngram-map-k|ngram-map-k4v|ngram-mod
```

`--spec-default` means "use default speculative decoding config" and enables `ngram-mod`. Multiple types can be combined; with a draft model, "without `--spec-type`, the type is detected from the draft model."

### 2. The implementations, as documented

- **Draft Model (`draft`)**: "A much smaller model (called the draft model) generates drafts. A draft model is the most used approach in speculative decoding."
- **EAGLE-3 (`draft-eagle3`)**: trained for a specific target model; it shares the target model's tokenizer and optionally uses a reduced draft vocabulary with its own `lm_head`, mapped back using a `d2t` table. The docs show converting the EAGLE-3 checkpoint with `--target-model-dir` so it inherits the target's tokenizer and token embeddings.
- **DFlash / DFlash2 / DSpark**: newer drafter implementations. For DFlash and DSpark, `--spec-draft-n-max` "is clamped to the draft model's trained block size."
- **LiliCorr (`draft-lilicorr`)**: `--spec-draft-p-min P` truncates the draft at the first step whose scorer probability falls below `P`.
- **n-gram Cache (`ngram-cache`)**: maintains statistics about short n-gram sequences; "A draft is computed using probabilities derived from these statistics. External statistics can also be loaded from files for improved accuracy."
- **n-gram Map (`ngram-simple`, `ngram-map-*`)**: searches the token history for patterns and uses matching sequences as draft candidates. In `ngram-map-k`, the current n-gram (the key) is looked up in the token history; if it is followed by the same m tokens (the mgram) multiple times, a draft using those m tokens is created. A minimum number of occurrences (`--spec-ngram-map-k-min-hits`, default 1) is required before generating drafts. `ngram-map-k4v` adds `--spec-ngram-map-k4v-size-n`, `--spec-ngram-map-k4v-size-m`, and `--spec-ngram-map-k4v-min-hits`.
- **n-gram Mod (`ngram-mod`)**: documented notes: small `n` are not recommended; MoEs require long drafts; for dense models you can reduce `--spec-ngram-mod-n-min` and `--spec-ngram-mod-n-max`.

### 3. Draft-model parameters

From `tools/server/README.md` and docs/speculative.md (accessed 2026-12-18):

| Flag | What it does |
|---|---|
| `--spec-draft-model, -md, --model-draft FNAME` | Draft model for speculative decoding (default: unused; env: `LLAMA_ARG_SPEC_DRAFT_MODEL`) |
| `--spec-draft-hf, -hfd, -hfrd, --hf-repo-draft <user>/<model>[:quant]` | Same as `--hf-repo`, but for the draft model (default: unused) |
| `--spec-draft-threads, -td` | Number of threads to use during generation (default: same as `--threads`) |
| `--spec-draft-threads-batch, -tbd` | Threads for batch and prompt processing (default: same as `--threads-draft`) |
| `--spec-draft-cpu-mask, -Cd` / `--spec-draft-cpu-range, -Crd` / `--spec-draft-cpu-strict` | Draft model CPU affinity mask, CPU ranges, strict placement (defaults: same as the target flags) |
| `--spec-draft-prio` | Draft process/thread priority: 0-normal, 1-medium, 2-high, 3-realtime (default: 0) |
| `--spec-draft-poll` | Use polling to wait for draft model work (default: same as `--poll`) |
| `--spec-draft-type-k, -ctkd, --cache-type-k-draft` | KV cache data type for K for the draft model (default: f16) |
| `--spec-draft-type-v, -ctvd, --cache-type-v-draft` | KV cache data type for V for the draft model (default: f16) |
| `--spec-draft-override-tensor, -otd` | Override tensor buffer type for the draft model |
| `--spec-draft-device, -devd, --device-draft <dev1,dev2,..>` | Comma-separated list of devices to use for offloading the draft model (default: follows `--device`; `none` = don't offload) |
| `--spec-draft-ngl, -ngld, --gpu-layers-draft, --n-gpu-layers-draft N` | Max. number of draft model layers to store in VRAM: an exact number, `auto`, or `all` (default: `auto`) |

Draft-length and acceptance controls from docs/speculative.md: `--spec-draft-n-max` (maximum draft tokens), `--spec-draft-p-min P` (truncate the draft at the first step whose probability falls below `P`), `--spec-draft-p-split, --draft-p-split P`, `--spec-draft-sampling probabilistic` (the draft samples the path at the request's temperature), and backend sampling via `--backend-sampling` with `--spec-draft-backend-sampling` / `--no-spec-draft-backend-sampling`. Synthetic acceptance testing uses `--spec-synth-rates P0,P1,...` (unconditional per-position acceptance probabilities) and `--spec-synth-len L` (target mean acceptance length including the target token).

In a server config file, the draft model is set with a plain assignment:

```
model-draft = ./my-models/draft.gguf
```

### 4. Multi-GPU split modes

Set with `--split-mode` / `-sm` (docs/multi-gpu.md, accessed 2026-12-18):

| Mode | What it does | When to use |
|---|---|---|
| `none` | Use a single GPU only. Pick which one with `--main-gpu`. | You explicitly want to confine the model to one GPU even though more are visible. |
| `layer` (default) | Pipeline parallelism. Each GPU holds a contiguous slice of layers. The KV cache for layer l lives on the GPU that owns layer l. | Default and most compatible multi-GPU choice. More memory than a single GPU provides, priority on fast prefill. Can tolerate slow interconnect speeds between GPUs. |
| `row` | Deprecated. Older row-split tensor-parallel path with comparatively poor performance. Splits only dense weights across GPUs. Superseded by `tensor`. | Avoid in new deployments. |
| `tensor` | EXPERIMENTAL. Tensor parallelism that splits both weights and KV across the participating GPUs via a "meta device" abstraction. Performance should be good for multiple NVIDIA GPUs using the CUDA backend. | More memory than a single GPU provides, priority on fast token generation. Treat as experimental; the code is less mature than pipeline parallelism. |

Pipeline (`layer`) vs tensor (`tensor`), per the docs: pipeline parallelism runs different layers on different GPUs and processes tokens sequentially through the pipeline, which minimizes data transfers between GPUs but requires many tokens to scale well. Tensor parallelism splits each layer across GPUs and does multiple cross-GPU reductions per layer, which enables parallelizing any workload but is much more bottlenecked by the GPU interconnect speed. In one line: "Pipeline-parallel maximizes batch throughput; tensor-parallel minimizes latency."

### 5. Multi-GPU command-line reference

| Short | Flag | Values | Default | Meaning |
|---|---|---|---|---|
| `-sm` | `--split-mode` | `none` \| `layer` \| `row` (deprecated) \| `tensor` | `layer` | Split mode, see table above |
| `-ts` | `--tensor-split` | comma-separated proportions, e.g. `3,1` | mode-dependent | How much of the model goes to each GPU. If omitted, `layer`/`row` use automatic splitting proportional to memory, while `tensor` splits tensor segments evenly. With `3,1` on two GPUs, GPU 0 gets 75 %, GPU 1 gets 25 %. The values follow the order in `--device`. |
| `-mg` | `--main-gpu` | integer device index | `0` | The single GPU used in `--split-mode none` |
| `-fa` | `--flash-attn` | `on` \| `off` \| `auto` | `auto` | Required when using `--split-mode tensor` and/or quantized V cache |

The docs' recipe list covers: (1) default pipeline parallel across all visible GPUs, (2) pipeline parallel with a custom split ratio, (3) single-GPU mode picking a specific GPU, (4) tensor parallelism (experimental), (5) with NCCL, and (6) with CUDA peer-to-peer access (`GGML_CUDA_P2P`).

### 6. Practical conventions for a dual-GPU RTX rig

These are practical conventions, not documented rules:

- On two identical 24 GB cards, omit `--tensor-split` and let the documented memory-proportional auto-split do its job; force `-ts 1,1` only when you want strictly equal slices regardless of free memory.
- Run `-fa on` whenever `--split-mode tensor` is in play (documented requirement) and, outside `--split-mode tensor`, whenever the V cache is quantized -- tensor mode cannot combine with KV cache quantization, so keep `-ctk`/`-ctv` at `f16`, `bf16`, or `f32` there (see the failure modes below).
- Prefill-heavy single-user workloads map naturally to `layer` mode; latency-focused generation maps to `tensor` mode, following the docs' batch-throughput-vs-latency framing.
- Keep the draft model on the same GPU plan as the target model in multi-GPU setups, and pin it explicitly when you want to: `tools/server/README.md` documents per-model GPU pinning for drafts -- `--spec-draft-device, -devd, --device-draft <dev1,dev2,..>` (comma-separated devices for offloading the draft model; `none` = don't offload; default: follows `--device`) and `--spec-draft-ngl, -ngld, --gpu-layers-draft, --n-gpu-layers-draft N` (max draft-model layers to store in VRAM; exact number, `auto`, or `all`; default: `auto`).

## Common Failure Modes & Practical Fixes

- Startup error *"LLAMA_SPLIT_MODE_TENSOR not implemented for architecture 'X'"*: the architecture is not on the TENSOR allow-list. Use `--split-mode layer`.
- Startup error *"simultaneous use of SPLIT_MODE_TENSOR and KV cache quantization not implemented"*: use `-ctk f16 -ctv f16` (or `bf16`/`f32`) with `--split-mode tensor`.
- CUDA OOM at startup or during prefill in `--split-mode tensor`: auto-fit is disabled in this mode, so reduce memory pressure yourself. In order from least to most disruptive: lower `--ctx-size` (`-c`); for `llama-server`, lower `--parallel` (`-np`) since a slot KV cache is allocated per concurrent sequence; as a last resort, reduce `--n-gpu-layers` (`-ngl`), with the docs warning the remaining layers run on CPU and inference will be much slower.
- `ngram-mod` tuning: the docs note small `n` values are not recommended, and MoE models require long drafts; for dense models you can reduce `--spec-ngram-mod-n-min` and `--spec-ngram-mod-n-max`.
- Draft length: `--spec-draft-n-max` is clamped to the draft model's trained block size for DFlash/DSpark-style drafters, so raising it beyond that has no effect.

## Sources

- [llama.cpp docs/speculative.md](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/docs/speculative.md) (accessed 2026-12-18)
- [llama.cpp docs/multi-gpu.md](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/docs/multi-gpu.md) (accessed 2026-12-18)
- [llama.cpp tools/server/README.md](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md) (accessed 2026-12-18)

*Published by AllieCat Productions (online digital publishing & tools).*
