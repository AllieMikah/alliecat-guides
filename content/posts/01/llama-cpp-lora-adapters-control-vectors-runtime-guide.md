---
title: "llama.cpp LoRA Adapters and Control Vectors: CLI Flags and Runtime Hot-Swapping"
date: "2026-12-18"
lane: "01"
slug: "llama-cpp-lora-adapters-control-vectors-runtime-guide"
author: "AllieCat Productions"
description: "Load, scale, and hot-swap llama.cpp LoRA adapters and control vectors with CLI flags and llama-server endpoints, grounded in the official READMEs."
tags: ["llama-cpp", "lora-adapters", "control-vectors", "llama-server", "local-llm", "gguf"]
draft: false
categories: ["Local AI Hardware"]
review_passes: 3
---

# llama.cpp LoRA Adapters and Control Vectors: CLI Flags and Runtime Hot-Swapping

Fine-tuned behavior and personality shifts usually come in two small-file flavors: LoRA adapters and control vectors. Both load from `.gguf` files next to your base model, and llama.cpp ships first-class support for both in the CLI and in llama-server. This guide covers every flag and endpoint from the official llama.cpp READMEs (accessed 2026-12-18): loading adapters at startup, hot-swapping and re-scaling them at runtime through the server, and generating control vectors with cvector-generator. It tracks the llama.cpp master READMEs as of 2026-12-18; doc-grounded, not runtime-tested.

## Loading LoRA adapters at startup

Two CLI flags handle adapters. `--lora FNAME` takes the path to a LoRA adapter, and you can load multiple adapters by passing comma-separated values. `--lora-scaled FNAME:SCALE,...` takes the path to a LoRA adapter with user defined scaling, using the format `FNAME:SCALE,...` with comma-separated values.

```bash
# Two adapters at once: adapter_a loads at the default scale 1.0, adapter_b at 0.7
./llama-server -m model.gguf \
  --lora adapter_a.gguf \
  --lora-scaled adapter_b.gguf:0.7
```

## Loading without applying

`--lora-init-without-apply` is a server-specific parameter: it loads LoRA adapters without applying them, so you apply them later via `POST /lora-adapters`. Default: disabled. Without it, all adapters load with scale set to 1.

```bash
# Load adapters cold (scale 0), then switch them on per request or per POST
./llama-server -m model.gguf --lora adapter_a.gguf --lora adapter_b.gguf --lora-init-without-apply
```

## Runtime hot-swapping with llama-server

Three mechanisms control adapters while the server is already running:

1. `GET /lora-adapters` returns the loaded adapters. Adapters are added with `--lora` when starting the server, for example: `--lora my_adapter_1.gguf --lora my_adapter_2.gguf ...`. By default all adapters load with scale set to 1; add `--lora-init-without-apply` to initialize all adapter scales to 0. If an adapter is disabled, its scale will be set to 0.

```json
[
    {
        "id": 0,
        "path": "my_adapter_1.gguf",
        "scale": 0.0
    },
    {
        "id": 1,
        "path": "my_adapter_2.gguf",
        "scale": 0.0
    }
]
```

2. `POST /lora-adapters` sets the global scale for LoRA adapters. To disable an adapter, either remove it from the list, or set its scale to 0. To know the `id` of an adapter, use `GET /lora-adapters` first.

```bash
curl -X POST http://localhost:8080/lora-adapters \
  -H "Content-Type: application/json" \
  -d '[{"id": 0, "scale": 0.2}, {"id": 1, "scale": 0.8}]'
```

3. A per-request `lora` field overrides the global setting. As documented for `POST /completion` in the server README, it is a list of LoRA adapters to be applied to that specific request; each object must contain `id` and `scale` fields. For example: `[{"id": 0, "scale": 0.5}, {"id": 1, "scale": 1.1}]`. If a LoRA adapter is not specified in the list, its scale defaults to `0.0`. Note that requests with different LoRA configurations will not be batched together, which may result in performance degradation.

```json
{
  "prompt": "Sing a song",
  "lora": [{"id": 0, "scale": 0.5}, {"id": 1, "scale": 1.1}]
}
```

Both the global value from `POST /lora-adapters` and the startup default are overwritten by the per-request `lora` field, so per-request scales always win.

## Control vectors

Control vectors steer tone and style the same way adapters do, with three flags: `--control-vector FNAME` adds a control vector (use comma-separated values to add multiple control vectors), `--control-vector-scaled FNAME:SCALE,...` adds a control vector with user defined scaling `SCALE` (comma-separated values, format `FNAME:SCALE,...`), and `--control-vector-layer-range START END` sets the layer range to apply the control vector(s) to, with start and end inclusive.

```bash
./llama-cli -m model.gguf -p "Hello" \
  --special --control-vector-scaled ./control_vector.gguf:0.8 \
  --control-vector-layer-range 10 31
```

Note: the cvector-generator README still shows the older space-separated form (`./control_vector.gguf 0.8`); the server and CLI flag tables document the colon format `FNAME:SCALE,...`.

## Generating control vectors with cvector-generator

cvector-generator produces a control vector from a GGUF model. The README shows four usage shapes:

```bash
# CPU only
./cvector-generator -m ./llama-3.Q4_K_M.gguf

# With GPU
./cvector-generator -m ./llama-3.Q4_K_M.gguf -ngl 99

# With advanced options
./cvector-generator -m ./llama-3.Q4_K_M.gguf -ngl 99 --pca-iter 2000 --pca-batch 100

# Using mean value instead of PCA
./cvector-generator -m ./llama-3.Q4_K_M.gguf --method mean
```

Two practical tips from the README: if a prompt has multiple lines, escape the newline character as `\n` (for example, `<|im_start|>system\nAct like a person who is extremely happy.<|im_end|>`), and the control vector works better when applied to layers higher than 10. Run `./cvector-generator -h` and look at the "cvector" section for the full option list.

## Common failure modes and fixes (practical troubleshooting guidance)

- Adapter silently ignored per request: any adapter not listed in the request's `lora` field defaults to scale `0.0`. List every adapter you want active in that request's lora array; any omitted adapter defaults to scale 0.0 (disabled for that request).
- Slower responses under mixed load: requests with different LoRA configurations are not batched together. Group requests that share an adapter configuration when throughput matters.
- Scale not sticking: the per-request `lora` field overwrites both the `POST /lora-adapters` global value and the startup default. If scales keep reverting, check that a request-level `lora` list is not overriding what you set globally.
- Control vector with weak effect: apply it to layers higher than 10 via `--control-vector-layer-range`. If the effect stays weak, check whether the vector was generated from the same base model family you are running -- practical troubleshooting rather than a documented requirement.

## Sources

- [llama.cpp server README](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md) (accessed 2026-12-18)
- [llama.cpp CLI README](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/cli/README.md) (accessed 2026-12-18)
- [cvector-generator README](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/cvector-generator/README.md) (accessed 2026-12-18)

*Published by AllieCat Productions (online digital publishing & tools).*
