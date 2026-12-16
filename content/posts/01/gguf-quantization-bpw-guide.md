---
title: "GGUF Quantization Guide for llama.cpp: Exact Quant Types, CLI Flags & VRAM Tradeoffs"
date: "2026-12-16"
lane: "01"
slug: "gguf-quantization-bpw-guide"
author: "AllieCat Productions"
description: "Exact llama.cpp quant types, llama-quantize CLI syntax, and llama-server KV-cache flags with size and speed tradeoffs, from the official repo docs."
tags: ["gguf", "llama-cpp", "quantization", "local-llm", "vram"]
draft: false
categories: ["Local AI Hardware"]
review_passes: 3
---

# GGUF Quantization Guide for llama.cpp: Exact Quant Types, CLI Flags & VRAM Tradeoffs

In llama.cpp, quantization takes a GGUF model file, typically in a high-precision format like F32 or BF16, and converts it to a quantized format. Quantization reduces the precision of model weights (for example, from 32-bit floats to 4-bit integers), which shrinks the model's size and can speed up inference. The process may introduce some accuracy loss, usually measured in Perplexity (ppl) and/or Kullback-Leibler Divergence (kld), and that loss can be minimized by using a suitable imatrix file. Everything below comes from the official `ggml-org/llama.cpp` repository on the `master` branch, accessed 2026-12-16.

## Quick Copy-Paste Summary / Deliverable

Three commands cover the whole pipeline: convert, quantize, serve.

```bash
# 1) Convert a Hugging Face model to GGUF (bf16 high-precision intermediate)
python convert_hf_to_gguf.py --outfile model-bf16.gguf --outtype bf16 --remote <user>/<model>

# 2) Quantize it to Q4_K_M
./build/bin/llama-quantize model-bf16.gguf model-Q4_K_M.gguf Q4_K_M

# 3) Serve it with the KV cache quantized to q8_0 and Flash Attention on
./build/bin/llama-server -m model-Q4_K_M.gguf -c 8192 -fa on -ctk q8_0 -ctv q8_0
```

Notes from the official docs:

- `--outtype auto` (or omitting `--outtype` entirely) also works well when the model is distributed in 16-bit format.
- Quantization runs in two phases: convert the original model to GGUF format, then quantize the converted GGUF file.
- Python requirements must be installed first (`python3 -m pip install -r requirements.txt`, or the `uv` equivalent).
- If the model supports multimodal inputs, the multimodal encoders and projectors need to be converted and quantized too, usually kept in a high-quality format such as bf16 or q8.

## Quant Type Comparison Table

Official benchmark table from the quantize README, measured on meta-llama/Llama-3.1-8B, accessed 2026-12-16. Scope notice, attached to the table itself: this is a single-model benchmark (Llama-3.1-8B) on llama.cpp master @ 2026-12-16; throughput order can flip across different GPUs/CPUs:

| Quant Type | bits/weight | size (GiB) | prompt processing t/s @ 512 | text generation t/s @ 128 |
|:----------:|------------:|-----------:|----------------------------:|--------------------------:|
|   IQ1_S    |      2.0042 |       1.87 |                858.88 ±1.22 |               79.73 ±0.79 |
|   IQ1_M    |      2.1460 |       2.01 |                847.99 ±0.47 |               72.92 ±0.14 |
|  IQ2_XXS   |      2.3824 |       2.23 |                852.39 ±0.85 |               79.86 ±0.22 |
|   IQ2_XS   |      2.5882 |       2.42 |                826.99 ±12.51 |               78.04 ±0.46 |
|   IQ2_S    |      2.7403 |       2.56 |                783.68 ±13.73 |               77.30 ±2.47 |
|   IQ2_M    |      2.9294 |       2.74 |                787.68 ±7.00 |               74.44 ±0.15 |
|  IQ3_XXS   |      3.2548 |       3.04 |                813.88 ±6.53 |               73.95 ±0.20 |
|   IQ3_XS   |      3.4977 |       3.27 |                708.71 ±1.26 |               71.67 ±0.54 |
|   IQ3_S    |      3.6606 |       3.42 |                798.78 ±8.82 |               69.31 ±0.63 |
|   IQ3_M    |      3.7628 |       3.52 |                768.70 ±13.73 |               70.15 ±0.33 |
|  IQ4_XS    |      4.4597 |       4.17 |                771.80 ±11.38 |               77.51 ±0.20 |
|   IQ4_NL   |      4.6818 |       4.38 |                806.03 ±7.07 |               76.63 ±0.28 |
|  Q2_K_S    |      2.9697 |       2.78 |                798.91 ±6.40 |               90.01 ±0.12 |
|    Q2_K    |      3.1593 |       2.95 |                784.45 ±7.85 |               79.85 ±0.20 |
|   Q3_K_S   |      3.6429 |       3.41 |                752.17 ±7.94 |               69.84 ±0.18 |
|   Q3_K_M   |      3.9960 |       3.74 |                783.44 ±9.92 |               71.68 ±0.22 |
|   Q3_K_L   |      4.2979 |       4.02 |                761.17 ±7.55 |               69.38 ±0.49 |
|   Q4_K_S   |      4.6672 |       4.36 |                818.55 ±9.58 |               76.71 ±0.20 |
|   Q4_K_M   |      4.8944 |       4.58 |                821.81 ±21.44 |               71.93 ±1.52 |
|   Q5_K_S   |      5.5704 |       5.21 |                752.52 ±0.99 |               69.53 ±0.18 |
|   Q5_K_M   |      5.7036 |       5.33 |                758.69 ±7.43 |               67.23 ±1.08 |
|    Q6_K    |      6.5633 |       6.14 |                812.01 ±10.82 |               58.67 ±3.13 |
|    Q8_0    |      8.5008 |       7.95 |                865.09 ±8.30 |               50.93 ±0.08 |
|    F16     |     16.0005 |      14.96 |                923.49 ±0.53 |               29.17 ±0.04 |

Reading the table: within a family, the S/M/L suffixes trade size against quality — Q4_K_S is 4.36 GiB, Q4_K_M is 4.58 GiB, and the source's own notes put Q4_K_S at +0.2689 ppl and Q4_K_M at +0.1754 ppl on Llama-3-8B. Higher-bit types (Q6_K, Q8_0, F16) cost more memory and, on this benchmark, lower text-generation throughput than the mid-range K-quants.

Aliases and extras documented in the quantize source (`tools/quantize/quantize.cpp`, accessed 2026-12-16):

- `Q3_K` is an alias for `Q3_K_M`; `Q4_K` is an alias for `Q4_K_M`; `Q5_K` is an alias for `Q5_K_M`.
- Type names are case-insensitive: `q4_k_m` and `Q4_K_M` parse to the same type.
- Extra options with their own source notes: `Q1_0` (1.125 bpw), `Q2_0` (2.25 bpw, group 64), `TQ1_0` (1.69 bpw ternarization), `TQ2_0` (2.06 bpw ternarization), `PTQ1_0` (1.75 bpw ternarization, group 128), `IQ4_NL` (4.50 bpw non-linear), `IQ4_XS` (4.25 bpw non-linear), `MXFP4_MOE`, `BF16` (14.00G, -0.0050 ppl @ Mistral-7B), `F32` (26.00G @ 7B), and `COPY` (only copy tensors, no quantizing).

Disk-size context from the quantize README:

| Model | Original size | Quantized size (Q4_K_M) |
|------:|--------------:|------------------------:|
|    8B |       32.1 GB |                  4.9 GB |
|   70B |      280.9 GB |                 43.1 GB |
|  405B |    1,625.1 GB |                249.1 GB |

## Exact Configuration / Step-by-Step Walkthrough

### llama-quantize: exact syntax

From the quantize tool source (`tools/quantize/quantize.cpp`, accessed 2026-12-16):

```
usage: llama-quantize [--help] [--allow-requantize] [--leave-output-tensor] [--pure] [--imatrix] [--include-weights]
       [--exclude-weights] [--output-tensor-type] [--token-embedding-type] [--tensor-type] [--tensor-type-file] [--prune-layers]
       [--keep-split] [--override-kv] [--dry-run] [--max-buffer-size] [--target-bpw] [--target-size] [--target-exclude] [--state-file]
       model-f32.gguf [model-quant.gguf] type [nthreads]
```

The output file is an optional positional argument; the type name is case-insensitive; `nthreads` is optional. Key options documented in the README:

- `--allow-requantize` — allow requantizing tensors that have already been quantized. Warning: this can severely reduce quality compared to quantizing from 16bit or 32bit.
- `--leave-output-tensor` — leave output.weight un(re)quantized; increases model size but may also increase quality, especially when requantizing.
- `--pure` — disable k-quant mixtures and quantize all tensors to the same type.
- `--imatrix file_name` — use data in the file as importance matrix for quant optimizations.
- `--include-weights tensor_name` — use importance matrix for this tensor (can be specified multiple times).
- `--exclude-weights tensor_name` — use importance matrix for the tensors not specified (include/exclude cannot be mixed).
- `--output-tensor-type` — use a specific quant type for the output.weight tensor.

Worked examples from the README:

```bash
# naive Q4_K_M quantization using default settings and 8 CPU threads
./llama-quantize input-model-f32.gguf q4_k_m 8

# simulate the quantization process; no model is generated
./llama-quantize --dry-run input-model-f32.gguf q4_k_m 8

# requantize, leave the output tensor unquantized, all others at the same type
./llama-quantize --allow-requantize --leave-output-tensor --pure input-model-f32.gguf q4_k_m 8

# importance matrix for specified tensors only
./llama-quantize --imatrix imatrix.gguf --include-weights attn_v --include-weights ffn_down input-model-f32.gguf q4_k_m 8

# override metadata values while quantizing
./llama-quantize --override-kv general.name=str:"New model name" --override-kv model.rope.freq_base=float:1.234e+08 input-model-f32.gguf q4_k_m 8
```

### llama-server: exact KV-cache and Flash Attention flags

From the server README (`tools/server/README.md`, accessed 2026-12-16):

| Flag | Meaning |
| --- | --- |
| `-fa, --flash-attn [on\|off\|auto]` | set Flash Attention use; default: `auto` (env: `LLAMA_ARG_FLASH_ATTN`) |
| `-ctk, --cache-type-k TYPE` | KV cache data type for K; allowed values: f32, f16, bf16, f8_e4m3, q8_0, q4_0, q4_1, iq4_nl, q5_0, q5_1; default: f16 |
| `-ctv, --cache-type-v TYPE` | KV cache data type for V; allowed values: f32, f16, bf16, f8_e4m3, q8_0, q4_0, q4_1, iq4_nl, q5_0, q5_1; default: f16 |
| `-kvo, --kv-offload` / `-nkvo, --no-kv-offload` | KV cache offloading; default: enabled |
| `-hf, -hfr, --hf-repo <user>/<model>[:quant]` | Hugging Face model repository; quant is optional, case-insensitive, default Q4_K_M |
| `--spec-draft-type-k, -ctkd` / `--spec-draft-type-v, -ctvd` | KV cache data types for the speculative draft model |

Quantized V-cache dependency (from `src/llama-context.cpp`, master @ 2026-12-16): `-ctv` with any quantized type (q8_0, q4_0, q4_1, iq4_nl, q5_0, q5_1) requires Flash Attention to be enabled. With the default `-fa auto`, llama.cpp force-enables FA when a quantized V cache is requested; with `-fa off`, context initialization fails with "quantized V cache requires flash_attn to be enabled".

Example serving a quantized model with a quantized KV cache:

```bash
./build/bin/llama-server -m model-Q4_K_M.gguf -c 16384 -fa on -ctk q8_0 -ctv q8_0 --port 8080
```

Slot KV-cache persistence (`--slot-save-path PATH`, flag documented in `tools/server/README.md`): saving a slot's KV cache writes the prompt cache under that path, and restoring reads it back via `POST /slots/{id}?action=restore`. Current `master` source behavior (observed in `tools/server/server-context.cpp` and `tools/server/server-common.cpp` on 2026-12-16, not a documented README stability promise): the restored state is checked against the running context -- the restored prompt must fit the slot's context, its tokens are validated against the target model's vocabulary and media-chunk layout, and with a unified KV cache a restore can fail while idle slots hold needed cells (the server retries after clearing them).

### Practical VRAM sizing (practical sizing heuristic, not a llama.cpp specification)

The numbers below are arithmetic on the official type table plus rule-of-thumb guidance, labeled as such:

- Weights: use the size column of the comparison table as your weights budget. Q4_K_M at 4.58 GiB for an 8B model is the official anchor point.
- KV cache: f16 is 16 bits per value, q8_0 is 8, q4_0 is 4. Moving the cache from f16 to q8_0 halves its bytes; q4_0 quarters them. That is plain arithmetic on the allowed values above, not a benchmark -- and it is idealized raw-value arithmetic: quantized KV blocks also store per-group scales (plus zero points for the types that use them), so real KV-cache savings land slightly under the clean 1/2 and 1/4 fractions.
- Headroom: budget roughly 10-20% extra for activations, compute buffers, and CUDA overhead. This is a practical sizing heuristic, not a llama.cpp specification.
- Long contexts hit the KV cache first. If 16k+ context is the goal, dropping `-ctk`/`-ctv` to q8_0 before touching the weight quant type is the cheapest lever in the table above. A quantized `-ctv` needs Flash Attention; the default `-fa auto` enables it for you automatically.

## Common Failure Modes & Practical Fixes

| Failure Mode | Practical Fix | Source |
| --- | --- | --- |
| Quantizing an already-quantized GGUF fails or silently degrades | Pass `--allow-requantize`; expect a quality hit versus quantizing from 16/32-bit | llama.cpp quantize README |
| Quantizing repeatedly compounds quality loss | Quantize once from the high-precision GGUF; keep the bf16/F32 original around | This guide |
| Quantization accuracy loss is larger than expected | Build an imatrix file and pass `--imatrix`; the docs state loss can be minimized this way | llama.cpp quantize README |
| 2-bit K-quants show a big perplexity jump on Llama-3-8B | Source table: Q2_K is +3.5199 ppl vs Q3_K_M +0.6569 ppl; step up to IQ3_XXS/IQ3_XS/Q3_K_M territory if quality matters | llama.cpp quantize source + This guide |
| Output model is larger than the headline size | k-quant mixtures keep some tensors at higher precision; `--pure` forces all tensors to one type (may cost quality) | llama.cpp quantize README |
| KV cache eats VRAM on long contexts | Lower `-ctk`/`-ctv` from the f16 default to q8_0 (about half the raw bytes) or q4_0 (about a quarter, slightly less after per-group scale overhead) | llama.cpp server README + arithmetic (This guide) |
| Quantized V cache with `-fa off` fails at startup | Quantized `-ctv` requires Flash Attention: use `-fa on`, or leave `-fa auto`, which force-enables FA for quantized V caches; with `-fa off` context init fails with "quantized V cache requires flash_attn to be enabled" | llama.cpp src/llama-context.cpp + server README |
| Type name rejected for case | Not a real failure: type names are case-insensitive (`q4_k_m` parses like `Q4_K_M`) | llama.cpp quantize source |
| Confusion about argument order | Positional order is `model-f32.gguf [model-quant.gguf] type [nthreads]`; output file optional | llama.cpp quantize source |

## Sources

- Repo: `https://github.com/ggml-org/llama.cpp` (`master` branch, accessed 2026-12-16)
- Quantize README: `https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/quantize/README.md`
- Quantize tool source: `https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/quantize/quantize.cpp`
- Quant library source: `https://raw.githubusercontent.com/ggml-org/llama.cpp/master/src/llama-quant.cpp`
- Context / KV-cache source: `https://raw.githubusercontent.com/ggml-org/llama.cpp/master/src/llama-context.cpp`
- Server README: `https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md`
- Server slot restore source: `https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/server-context.cpp`

*Published by AllieCat Productions (online digital publishing & tools).*
