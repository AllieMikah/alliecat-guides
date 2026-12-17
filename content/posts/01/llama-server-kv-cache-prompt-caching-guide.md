---
title: "llama-server KV Cache, Slots & Prompt Caching Guide: Exact CLI Flags, Flash Attention & Memory Sizing"
date: "2026-12-17"
lane: "01"
slug: "llama-server-kv-cache-prompt-caching-guide"
author: "AllieCat Productions"
description: "Exact llama-server CLI flags for KV cache, slots, and prompt caching: ctx-size, parallel, flash-attn, cache types, slot save paths, and memory sizing."
tags: ["llama.cpp", "llama-server", "kv-cache", "prompt-caching", "local-llm"]
draft: false
categories: ["Local AI Hardware"]
review_passes: 3
---

# llama-server KV Cache, Slots & Prompt Caching Guide: Exact CLI Flags, Flash Attention & Memory Sizing

`llama-server` (the HTTP server built into llama.cpp) turns one model file into a multi-slot inference service. This guide walks the KV cache, slot, and prompt-caching machinery using the official `tools/server/README.md` for flag defaults and `src/llama-context.cpp` for the quantized-V Flash Attention check, with every flag default quoted from the page as it stood on 2026-12-17. Where a tip goes beyond what the README states, it is labeled a practical serving convention, not a llama.cpp requirement.

## Quick Copy-Paste Summary / Deliverable

Single-user, high-context server (one slot, big window, flash attention on):

```bash
llama-server -m model.gguf -c 32768 -fa on --host 127.0.0.1 --port 8080
```

Multi-slot concurrent server (four slots sharing one model, slot caches persisted to disk):

```bash
llama-server -m model.gguf -c 65536 -np 4 --slot-save-path /var/cache/llama-slots --host 127.0.0.1 --port 8080
```

The slot math matters: the README's realtime section states that each slot's context is `-c` divided by `-np`. So `-c 65536 -np 4` gives each of the four slots a 16384-token window, while `-c 32768` with the default `-np` behavior (auto) lets a single slot use the full window. Port note: both examples above pass `--port 8080` explicitly; the README documents `--port` with default `9931`.

## CLI Flag Reference Table

Every flag below is documented in the official server README; defaults are quoted from that page (accessed 2026-12-17).

| Flag | Documented meaning | Documented default |
| --- | --- | --- |
| `-c, --ctx-size N` | size of the prompt context | `0` (0 = loaded from model) |
| `-np, --parallel N` | number of server slots | `-1` (-1 = auto) |
| `-fa, --flash-attn [on\|off\|auto]` | set Flash Attention use | `auto` |
| `-ctk, --cache-type-k TYPE` | KV cache data type for K (allowed: f32, f16, bf16, f8_e4m3, q8_0, q4_0, q4_1, iq4_nl, q5_0, q5_1) | `f16` |
| `-ctv, --cache-type-v TYPE` | KV cache data type for V (allowed: f32, f16, bf16, f8_e4m3, q8_0, q4_0, q4_1, iq4_nl, q5_0, q5_1) | `f16` |
| `--cache-prompt, --no-cache-prompt` | whether to enable prompt caching | enabled |
| `--cache-reuse N` | min chunk size to attempt reusing from the cache via KV shifting; requires prompt caching to be enabled | `0` |
| `-cram, --cache-ram N` | set the maximum cache size in MiB | `8192` (0 for decision models, -1 - no limit, 0 - disable) |
| `-cdisk, --cache-disk PATH` | experimental: directory of the disk prompt cache | disabled (requires cache-ram) |
| `-kvu, --kv-unified` | use single unified KV buffer shared across all sequences | enabled if number of slots is auto |
| `--kv-unified-per-slot N` | context limit per parallel slot; when set without `-c`, the shared KV pool is sized to n_parallel*N | unset |
| `-ctxcp, --ctx-checkpoints N` | max number of context checkpoints to create per slot | `32` |
| `-cms, --checkpoint-min-step N` | minimum spacing between context checkpoints in tokens | `8192` (0 = no minimum) |
| `--slots, --no-slots` | expose slots monitoring endpoint | enabled |
| `--slot-save-path PATH` | path to save slot kv cache | disabled |
| `--host HOST` | IP addresses to listen on, comma-separated, or UNIX socket paths ending in .sock | `127.0.0.1` |
| `--port PORT` | port to listen | `9931` |
| `--api-key KEY` | API key to use for authentication, multiple keys can be provided as a comma-separated list | none |

## Exact Configuration / Step-by-Step Walkthrough

### Step 1: Pick the context size (`-c, --ctx-size`)

The README documents `-c, --ctx-size N` as the "size of the prompt context (default: 0, 0 = loaded from model)". A default of `0` means the server falls back to whatever context the model file declares. Set it explicitly when you want a window larger (or smaller) than the model default.

### Step 2: Decide how many slots you need (`-np, --parallel`)

`-np, --parallel N` sets the "number of server slots (default: -1, -1 = auto)". Auto sizing pairs with `-kvu, --kv-unified`, which the README documents as "use single unified KV buffer shared across all sequences (default: enabled if number of slots is auto)". If you pin an explicit slot count and want per-slot context limits, `--kv-unified-per-slot N` is documented as the "context limit per parallel slot (default: unset, behavior unchanged)"; when set without `-c/--ctx-size`, "the shared KV pool is sized to n_parallel*N".

### Step 3: Choose KV cache data types (`-ctk`, `-ctv`)

Both cache-type flags default to `f16` and accept the same allowed values: `f32, f16, bf16, f8_e4m3, q8_0, q4_0, q4_1, iq4_nl, q5_0, q5_1`. Quantizing the K and V caches trades a little fidelity for a much smaller KV footprint, which is the cheapest lever when you are context-bound rather than model-bound.

### Step 4: Turn on Flash Attention when quantizing V (`-fa`)

`-fa, --flash-attn [on|off|auto]` is documented as "set Flash Attention use ('on', 'off', or 'auto', default: 'auto')". In `src/llama-context.cpp` at pinned commit `b8d32bd4fb5af838843a6616776b9a44dc3ac0b3`, a quantized V cache (any `-ctv` value below `f16`) requires Flash Attention: when Flash Attention is off and the V cache type is quantized, the context constructor throws exactly "quantized V cache was requested, but this requires Flash Attention". With `-fa auto`, the Flash Attention probe enables it automatically when supported, unless a backend probe disables it (for example, when layers and the shared KV cache sit on different devices, in which case a quantized V cache still throws). Passing `-fa on` explicitly removes the ambiguity.

### Step 5: Keep prompt caching enabled and tune reuse (`--cache-prompt`, `--cache-reuse`)

Prompt caching is on by default: `--cache-prompt, --no-cache-prompt` is documented as "whether to enable prompt caching (default: enabled)". The per-request `cache_prompt` parameter "re-use[s] KV cache from a previous request if possible. This way the common prefix does not have to be re-processed, only the suffix that differs between the requests", and its default is `true`.

`--cache-reuse N` is documented as the "min chunk size to attempt reusing from the cache via KV shifting, requires prompt caching to be enabled (default: 0)". The matching per-request `n_cache_reuse` parameter defaults to `0`, which is disabled. Raising `--cache-reuse` lets the server shift KV blocks to reuse cache chunks that do not line up perfectly with the previous prompt.

### Step 6: Persist and restore slot caches (`--slot-save-path`, `/slots`)

`--slot-save-path PATH` is documented as the "path to save slot kv cache (default: disabled)". With it set, three endpoints operate on a slot's prompt cache:

- `POST /slots/{id_slot}?action=save` saves the slot's prompt cache to a file inside the `--slot-save-path` directory (the response reports `n_saved` tokens and `n_written` bytes).
- `POST /slots/{id_slot}?action=restore` restores a slot's prompt cache from a file in the same directory (the response reports `n_restored` tokens and `n_read` bytes).
- `POST /slots/{id_slot}?action=erase` erases the slot's prompt cache.

The `GET /slots` endpoint "returns the current slots processing state" and is enabled by default (disable with `--no-slots`); it reports per-slot metrics such as speed and processed tokens, and responds 503 when `?fail_on_no_slot=1` is set and no slot is available.

### Step 7: Optional disk prompt cache (`--cache-disk`)

The README marks the disk prompt cache experimental: "its behavior, options and file format can change". With `--cache-disk PATH`, "the prompts that no longer fit in the RAM cache (`--cache-ram`) are kept in a directory, and they are still there after a restart". The directory must exist and the RAM cache must be enabled (`-cram, --cache-ram N` defaults to `8192` MiB). Two practical notes from the same section: cache files hold prompt tokens in the clear, so anyone who can read the directory can read the prompts; and a file is only reused with the same model, mmproj, draft model, LoRA adapters, control vectors, KV cache types, `--swa-full` and RoPE/YaRN options.

### Step 8: Bind the right interface (`--host`, `--port`)

`--host HOST` defaults to `127.0.0.1` and `--port PORT` defaults to `9931`. The README's quick-start notes that the default command "will start a server that by default listens on `127.0.0.1:9931`". Binding `0.0.0.0` is how you expose the server beyond loopback; the README's Docker example uses `--host 0.0.0.0 --port 8080` for exactly that reason.

### Memory sizing (practical serving convention, not a llama.cpp requirement)

The README documents the flags but not a sizing formula, so treat this as a practical convention: KV cache memory scales roughly with `n_ctx x n_layers x (K bytes + V bytes) per token`, so halving the cache type (for example `f16` to `q8_0`) roughly halves the KV footprint at the same context size. When running multiple slots, remember each slot's window is `-c` divided by `-np`, and the unified KV buffer (`-kvu`, enabled by default when slots are auto) is shared across sequences. Start with the model's default context (`-c 0`), watch the `n_ctx` values in `GET /slots`, and only raise `-c` once you know your headroom. One caveat on the halving figure: per-type quant block-size layout quirks make `f16 -> q8_0` a rough approximation rather than an exact 50% ratio.

## Common Failure Modes & Practical Fixes

| Failure mode | Practical fix | Source |
| --- | --- | --- |
| `-np` silently divides `-c` per slot: `-c 32768 -np 4` leaves each slot with an 8192-token window, so long prompts truncate earlier than expected | Size `-c` for the total window you need and compute per-slot context as `-c / -np`; check the per-slot `n_ctx` in `GET /slots` | This guide (README documents `-c` divided by `-np`) |
| Quantized `-ctv` (V cache) without Flash Attention: llama.cpp throws "quantized V cache was requested, but this requires Flash Attention" when `-fa off` (or when `-fa auto` probes off) | Pass `-fa on` alongside a quantized `-ctv` (with default `-fa auto`, the probe enables Flash Attention when supported, unless a backend probe disables it on cross-device KV layouts) | `src/llama-context.cpp` at commit `b8d32bd4fb5af838843a6616776b9a44dc3ac0b3` |
| Prompt-prefix drift busts KV cache reuse: editing the system prompt or reordering messages forces re-processing of the whole prompt | Keep the shared prefix byte-identical across requests so `cache_prompt` can reuse the common prefix; raise `--cache-reuse` when prompts only partially overlap | This guide (README documents `cache_prompt` prefix re-use and `--cache-reuse` KV shifting) |
| Binding `0.0.0.0` unintentionally exposes the server to the network | The default `--host 127.0.0.1` is loopback-only; only switch to `0.0.0.0` when you need LAN access, and add `--api-key KEY` when exposed | This guide (README documents `--host` default and `--api-key`) |

## Sources

All flag names, defaults, and endpoint behavior above come from the official llama.cpp server README and `src/llama-context.cpp`, accessed 2026-12-17:

- Pinned (immutable) copy, commit `b8d32bd4fb5af838843a6616776b9a44dc3ac0b3`: https://raw.githubusercontent.com/ggml-org/llama.cpp/b8d32bd4fb5af838843a6616776b9a44dc3ac0b3/tools/server/README.md
- Pinned source file for the quantized-V Flash Attention check, commit `b8d32bd4fb5af838843a6616776b9a44dc3ac0b3`: https://raw.githubusercontent.com/ggml-org/llama.cpp/b8d32bd4fb5af838843a6616776b9a44dc3ac0b3/src/llama-context.cpp
- Moving master copy: https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md

*Published by AllieCat Productions (online digital publishing & tools).*
