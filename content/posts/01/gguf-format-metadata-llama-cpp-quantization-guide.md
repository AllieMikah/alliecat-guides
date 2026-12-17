---
title: "GGUF File Format & llama.cpp Quantization Guide: Metadata Keys, Naming Rules & llama-quantize Flags"
date: "2026-12-17"
lane: "01"
slug: "gguf-format-metadata-llama-cpp-quantization-guide"
author: "AllieCat Productions"
description: "GGUF file layout, naming convention, metadata keys, and llama-quantize flags, explained with copy-paste commands from the official ggml and llama.cpp docs"
tags: ["gguf", "llama-cpp", "quantization", "local-llm", "ggml"]
draft: false
categories: ["Local AI Hardware"]
review_passes: 3
---

# GGUF File Format & llama.cpp Quantization Guide: Metadata Keys, Naming Rules & llama-quantize Flags

GGUF is the file format llama.cpp and the ggml library use to store models for inference. Per the official ggml documentation (accessed 2026-12-17): "GGUF is a binary format that is designed for fast loading and saving of models, and for ease of reading" and "is designed to be unambiguous by containing all the information needed to load a model."

This guide separates what the official documentation states from practical local-LLM conventions. Everything below labeled "documented" comes from the SHA-pinned sources listed at the end; everything labeled "practical convention" is field usage, not a specification requirement.

## Quick Copy-Paste Summary / Deliverable

The documented `llama-quantize` workflow, copied straight from `tools/quantize/README.md`:

```bash
# naive Q4_K_M quantization using default settings and 8 CPU threads
./llama-quantize input-model-f32.gguf q4_k_m 8

# simulate the quantization process first, without generating a model
./llama-quantize --dry-run input-model-f32.gguf q4_k_m 8

# quantize with an importance matrix and per-tensor type overrides
./llama-quantize --imatrix imatrix.gguf --output-tensor-type q5_k --token-embedding-type q3_k --keep-split input-model-f32.gguf q4_k_m 8

# override metadata keys during quantization
./llama-quantize --override-kv general.name=str:"New model name" --override-kv model.rope.freq_base=float:1.234e+08 input-model-f32.gguf q4_k_m 8
```

The positional arguments are the input model, an optional output file, the quantization type, and the thread count. When the output file is omitted on that first example, the README example comment notes the output will be `ggml-model-Q4_K_M.gguf` (pass an explicit output filename whenever you want a predictable destination path).

## GGUF File Layout & Naming Reference Table

**Documented file structure** (ggml `docs/gguf.md`, accessed 2026-12-17): GGUF files use a global alignment specified in the `general.alignment` metadata field, and "Where required, the file is padded with `0x00` bytes to the next multiple of `general.alignment`." The C-level layout is:

| Component | What it is | Status |
|---|---|---|
| `gguf_header_t header` | The header of the file: magic number, format version, tensor count, and the key-value metadata pairs (general + architecture-specific keys), which are stored inside the header itself | Documented |
| `gguf_tensor_info_t tensor_infos[...]` | Tensor infos, "which can be used to locate the tensor data" | Documented |
| Alignment padding | Padding to the nearest multiple of `ALIGNMENT`, added when `sizeof(header) + sizeof(tensor_infos)` is not a multiple of the alignment | Documented |
| `tensor_data[]` | "arbitrary binary data corresponding to the weights of the model," aligned per `general.alignment` | Documented |

**Documented naming convention** (ggml `docs/gguf.md`): "GGUF follow a naming convention of `[<Sidecar>]<BaseName><SizeLabel><FineTune><Version><Encoding><Type><Shard>.gguf` where each component is delimitated by a `-` if present."

| Component | Required? | Meaning (per gguf.md) |
|---|---|---|
| Sidecar | Optional | Auxiliary module loaded alongside a base model; examples: `mmproj` (multimodal projector), `mtp` (multi-token prediction heads) |
| BaseName | Minimum requirement | Base model name |
| SizeLabel | Minimum requirement | Model size label (e.g. parameter count) |
| FineTune | Optional | What the base model has been optimized toward |
| Version | Minimum requirement | Version, e.g. `v2` |
| Encoding | Optional | Quantization encoding (excluding `LoRA` and `vocab`) |
| Type | Optional | `LoRA` or `vocab` |
| Shard | Optional | Shard index pattern `\d{5}-of-\d{5}`, e.g. `-00001-of-00003` |

The doc states that at a minimum all model files should have at least BaseName, SizeLabel, and Version "in order to be easily validated as a file that is keeping with the GGUF Naming Convention," and warns "it is easy for Encoding to be mistaken as a FineTune if Version is omitted." The doc also carries its own caveat: the convention "is not intended to be perfectly parsable in the field due to the diversity of existing gguf filenames" -- its goal is to let humans get the most important details of a model at a glance.

## Metadata Keys (Documented)

From ggml `docs/gguf.md` (accessed 2026-12-17):

- `general.architecture` (required, string): "describes what architecture this model implements. All lowercase ASCII, with only `[a-z0-9]+` characters allowed." Known values include `llama` and `mpt`.
- `general.name`: "The name of the model... It should be unique within the community that the model is defined in."
- `general.author`, `general.version`, `general.organization`, `general.basename`, `general.finetune`: author, version, organization, base model name/architecture, and optimization target.
- `[llm].tensor_data_layout` (optional): when a model is converted, tensors may be rearranged to improve performance; if absent, "it is assumed to be `reference`."
- `[llm].expert_count` and `[llm].expert_used_count` (optional for non-MoE architectures): MoE expert bookkeeping.

**Practical local-LLM convention, not a GGUF specification requirement:** keeping `general.name` and `general.architecture` consistent with the filename helps tooling and humans match files to models, but the spec only mandates the keys above for the architectures that define them.

## llama-quantize Flags (Documented)

From llama.cpp `tools/quantize/README.md` (accessed 2026-12-17):

- `--imatrix file_name`: "use data in file_name as importance matrix for quant optimizations." The doc notes quality loss "can be minimized by using a suitable imatrix file."
- `--output-tensor-type`: "use a specific quant type for the output.weight tensor."
- `--token-embedding-type`: "use a specific quant type for the token embeddings tensor."
- `--tensor-type`: per-pattern tensor type overrides, e.g. `--tensor-type attn_v=q5_k`.
- `--override-kv`: override metadata keys during quantization, e.g. `general.name=str:"New model name"`.
- `--dry-run`: "simulate the quantization process" without generating an output model file.
- `--allow-requantize`, `--leave-output-tensor`, `--pure`: re-quantization controls; `--pure` plus `--leave-output-tensor` leaves the output tensor unquantized while others take the same level.
- `--target-bpw` / `--target-size` with `--state-file`: size-targeted quantization. The doc states that tensors set by `--tensor-type`, `--token-embedding-type`, or `--output-tensor-type` "retain their defined types, with their total size counted toward the overall target," and that quantization fails if the remaining budget is insufficient.
- `--prune-layers` and `--include-weights`: layer pruning and selective weight inclusion.

Every quantization type name in this section is attributed to llama.cpp `tools/quantize/README.md` (not the main llama.cpp `README.md`): the names used there include `Q4_K_M`, `q4_k_m`, `Q8_0`, `PTQ1_0`, `q5_k`, `q3_k`, and IQ-series names such as `IQ2_XXS` and `IQ2_XS`.

**Practical local-LLM convention, not a GGUF specification requirement:** `Q4_K_M` as a default middle-ground choice, and building an imatrix before quantizing, are community practices the docs illustrate but do not mandate.

## Common Failure Modes & Practical Fixes

| Failure Mode | Practical Fix | Source |
|---|---|---|
| Loader rejects the model because architecture metadata is missing or mismatched | Confirm `general.architecture` is present and is a known lowercase value (e.g. `llama`) for the loader in use | This guide (from gguf.md) |
| Confusing sharded filenames like `-00001-of-00003.gguf` | Keep the documented `\d{5}-of-\d{5}` shard pattern and load the first shard; do not rename shards inconsistently | This guide (from gguf.md) |
| Quant type name rejected because it is not a supported type | Use type names shown in the docs (`Q4_K_M`, `Q8_0`, `PTQ1_0`, ...) and run `--dry-run` first to confirm the name resolves | This guide (from quantize README) |
| Running out of RAM or disk while writing an unsharded quantized copy | Estimate with `--dry-run` before committing, ensure free disk for the full output file, and shard very large outputs | This guide (practical convention, not a GGUF spec requirement) |
| Encoding misread as FineTune in a filename | Include the Version component (`v2`, etc.) so the naming convention parses unambiguously | This guide (from gguf.md) |

## Sources

All accessed 2026-12-17:

1. ggml `docs/gguf.md` at commit `1b7fc2e968acd728a254926a97e673ce375e0942` -- https://raw.githubusercontent.com/ggml-org/ggml/1b7fc2e968acd728a254926a97e673ce375e0942/docs/gguf.md
2. llama.cpp `tools/quantize/README.md` at commit `e2dd959dea2a65f86019e6e99ad0c593d58eded1` -- https://raw.githubusercontent.com/ggml-org/llama.cpp/e2dd959dea2a65f86019e6e99ad0c593d58eded1/tools/quantize/README.md
3. llama.cpp `README.md` at commit `e2dd959dea2a65f86019e6e99ad0c593d58eded1` -- https://raw.githubusercontent.com/ggml-org/llama.cpp/e2dd959dea2a65f86019e6e99ad0c593d58eded1/README.md

*Published by AllieCat Productions (online digital publishing & tools).*
