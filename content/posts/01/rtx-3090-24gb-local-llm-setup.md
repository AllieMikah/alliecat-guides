---
title: "RTX 3090 24 GB Local LLM Setup Guide: Exact Context, KV-Cache, and Quantization Math"
date: "2026-12-16"
lane: "01"
slug: "rtx-3090-24gb-local-llm-setup"
author: "AllieCat Productions"
description: "Exact KV-cache and quantization math for a 24 GB RTX 3090: copy-paste formulas, per-model config integers, fit tables, and measured VRAM receipts."
tags: ["local-llm", "rtx-3090", "kv-cache", "quantization", "llama-cpp"]
draft: false
categories: ["Local AI Hardware"]
review_passes: 3
---

# RTX 3090 24 GB Local LLM Setup Guide: Exact Context, KV-Cache, and Quantization Math

*AllieCat Productions (online business) -- December 2026.*

A 24 GB RTX 3090 is still the cheapest way to run serious local models, but "it fits" is not a plan until you can compute exactly why. This guide gives you the formulas, the tables, and the copy-paste configs -- every number below is either computed from the published formula or measured on a real 24 GB box (receipts in section 0 and section 6).

---

## 0. The machine: measured receipts

Measured 2026-12-16 on the reference box (nvidia-smi + engine logs):

| Component | Value | Source |
|---|---|---|
| GPU | NVIDIA GeForce RTX 3090, 24576 MiB GDDR6X | spec + nvidia-smi |
| Driver | 617.14 | measured |
| Power limit | 420.00 W set on this board (stock TGP is 350 W) | measured |
| Idle draw | 135 W at 39 C while idle | measured |
| Inference stack | llama.cpp-family server, 35B-total / 3B-active MoE (qwen4exp hybrid architecture) at GSQ-RCO-IQ3_XXS, trunk40 variant -- a 14.0 GB single-file repack | measured |
| VRAM during inference | 18514 MiB used mid-run (engine steady-state, trunk40 stack) | measured |
| Ollama | 0.33.3 | measured |

Note the Ampere caveat up front: the 3090 has no native FP8 tensor-core path, so FP8 KV-cache means llama.cpp/Ollama quantized cache types (`q8_0`, `q4_0`), which Ampere supports fine.

---

## 1. The 24 GB budget

Everything that consumes VRAM during inference is:

```
VRAM_total = model_weights + KV_cache + compute_overhead
```

- **Model weights:** params x bytes-per-weight (section 3).
- **KV cache:** grows linearly with context length (section 2). At 32K+ this is the silent killer.
- **Compute overhead:** ~1-2 GB depending on batch size and context; the 1.5 GB used throughout this guide is an assumption, not a measurement -- treat every total that includes it as +/- 0.5 GB.

So the usable budget for weights + KV on a 24 GB card is roughly **22-23 GB**.

---

## 2. KV-cache math (exact, copy-paste)

Per token, K and V each store one value per layer per KV head:

```
elements_per_token = 2 x n_layers x n_kv_heads x head_dim
bytes_per_token   = elements_per_token x bytes_per_element
                    (fp16 = 2 B; q8_0 ~ 8.5 bits incl. scale)
bytes_total       = bytes_per_token x context_length
```

Three reference models, with the source config integers printed for each (all read from the models' published `config.json`):

| Model | Source config integers (layers / KV heads / head_dim) | fp16 KiB/token | 8K ctx | 32K ctx | 64K ctx |
|---|---|---|---|---|---|
| Llama 3 8B | 32 / 8 / 128 | 128 KiB | 1.0 GiB | 4.0 GiB | 8.0 GiB |
| Qwen2.5 14B | 48 / 8 / 128 | 192 KiB | 1.5 GiB | 6.0 GiB | 12.0 GiB |
| Qwen3-30B-A3B (MoE) | 48 / 4 / 128 | 96 KiB | 0.75 GiB | 3.0 GiB | 6.0 GiB |

Worked example (Qwen2.5 14B at 32K, fp16 KV):
2 x 48 x 8 x 128 = 98,304 elements/token -> x 2 B = 196,608 B = 192 KiB/token -> x 32,768 tokens = 6,442,450,944 B = **6.0 GiB**.

With `q8_0` KV (8.5 bits/element) the numbers drop to roughly 0.53x of the fp16 column -- e.g. Qwen2.5 14B at 32K goes from 6.0 GiB to about 3.2 GiB.

Why MoE wins here: Qwen3-30B-A3B has only 4 KV heads, so its KV cache is *half* of the 14B dense model's at the same context. The expert count changes weight size, not KV size.

### 2.1 Hybrid-attention KV: the heretic-v2 qwen4exp row

The live engine on this box runs a `qwen4exp` hybrid (SSM + full-attention) repack, heretic-v2 GSQ-RCO-IQ3_XXS. Its GGUF header carries: block_count 41 (primary split) / 40 (trunk40 variant), attention.head_count_kv = 2, key_length = value_length = 256 (head_dim 256), full_attention_interval = 4, and a DSA-style indexer with key_length = 128. The recurrent pattern is [T,T,T,F] repeating: primary = 30 SSM + 11 full-attention layers; trunk40 = 30 SSM + 10 full-attention layers.

For hybrid models the all-layers formula above over-counts: only full-attention layers carry a growing K/V cache, and the indexer adds one key term per full-attention layer. SSM state is per-sequence constant (state_size 128, group_count 16, conv_kernel 4, inner_size 4096) and does not grow with tokens. The hybrid correction:

```
elements_per_token = 2 x n_full_attn_layers x n_kv_heads x head_dim
                     + n_full_attn_layers x indexer_key_length
```

| Variant | Full-attn layers | fp16 B/token | fp16 KiB/token | 8K ctx | 32K ctx | 128K ctx |
|---|---|---|---|---|---|---|
| heretic-v2 trunk40 | 10 | 23,040 B | 22.5 KiB | 180 MiB | 720 MiB | 2.81 GiB (3.02 GB) |
| heretic-v2 primary (41L) | 11 | 25,344 B | 24.75 KiB | 198 MiB | 792 MiB | 3.09 GiB |

Hand-check: 2 x 11 x 2 x 256 + 11 x 128 = 12,672 elements/token (primary) -> x 2 B = 25,344 B/token. With `q8_0` KV (1.0625 B/element) the primary drops to 13,464 B/token -- 128K context costs 1.64 GiB instead of 3.09 GiB.

Three caveats on this hybrid row:

- **[a]** The hybrid cache layout and the 3090 fit story below are metadata-inferred until our scheduled multi-context runtime VRAM sweep measures the live delta directly (target update by Jan 15, 2027). If the engine caches recurrent-layer state inside the same KV buffer, the per-token figures shift by up to ~3.7x.
- **[b]** The indexer term is a 128-element reading; a DSA-style engine could instead cache per-head keys (4 heads x 128 = 512 elements), making the indexer term 4x larger.
- **[c]** The primary split's ~34.8 GB weight total is part-1 measured (15.54 GB on disk) + part-2 stated (20.3 GB); part 2 was not byte-inspected.

3090 fit story (trunk40): 14.0 GB weights + fp16 KV at 128K (2.81 GiB) + 1.5 GB overhead (assumption) = ~18.3 GB -- fits with headroom past ~300K tokens. The primary split (~34.8 GB) cannot fit VRAM alone and needs CPU offload; at 1M context its fp16 KV alone (24.75 GiB) eats the whole card.

---

## 3. Quantization math

```
weights_GB ~= params x effective_bits_per_weight / 8
```

Approximate effective bits-per-weight (bpw) and what that gives for the reference sizes. The bpw column and every GB total below are **estimates** -- real GGUF files vary by a few percent with vocab/embedding handling, and mixed repacks (like the GSQ files above) can shift the effective average further.

| Format | bpw (estimate) | 8B model | 14B model | 30B-A3B (MoE) |
|---|---|---|---|---|
| fp16 | 16 | 16.1 GB | 28.0 GB | 61 GB |
| Q8_0 | 8.5 | 8.5 GB | 14.9 GB | 32.4 GB |
| Q4_K_M | 4.85 | 4.9 GB | 9.0 GB | 18.5 GB |
| IQ3_XXS | ~2.9 | 2.9 GB | 5.1 GB | 11.0 GB |

Rule of thumb: Q4_K_M is the quality/size sweet spot for most 24 GB setups; IQ3_XXS buys you headroom for longer context at some quality cost.

---

## 4. The fit table

Weights + fp16 KV + 1.5 GB overhead (assumption, section 1), computed from sections 2-3:

| Setup | Weights | KV | Overhead | Total | Fits 24 GB? |
|---|---|---|---|---|---|
| Llama 3 8B Q4_K_M + 32K | 4.9 | 4.0 | 1.5 | 10.4 GB | Yes, huge headroom |
| Llama 3 8B fp16 + 32K | 16.1 | 4.0 | 1.5 | 21.6 GB | Yes, tight |
| Qwen2.5 14B Q4_K_M + 32K | 9.0 | 6.0 | 1.5 | 16.5 GB | Yes |
| Qwen2.5 14B fp16 + 8K | 28.0 | 1.5 | 1.5 | 31.0 GB | No -- weights alone bust the budget |
| Qwen3-30B-A3B Q4_K_M + 32K | 18.5 | 3.0 | 1.5 | 23.0 GB | Yes, barely |
| Qwen3-30B-A3B IQ3_XXS + 64K | 11.0 | 6.0 | 1.5 | 18.5 GB | Yes |
| heretic-v2 trunk40 GSQ-RCO-IQ3_XXS + 128K | 14.0 | 2.81 | 1.5 | ~18.3 GB | Yes, headroom past ~300K tokens (metadata-inferred, caveat [a]) |

Read it this way: on 24 GB, **context length is the binding constraint before weights are**, for anything above ~8B. The 30B-A3B MoE at Q4_K_M with 32K context is the maximum-effort fit; switching KV to q8_0 hands back ~1.6 GiB of margin. The hybrid trunk40 row shows the other lever: with KV only on 10 full-attention layers, 128K context costs under 3 GiB instead of the 12 GiB a same-size dense model would pay.

---

## 5. Copy-paste configs

**llama.cpp server (30B-A3B MoE, Q4_K_M, 32K, q8_0 KV):**

```bash
llama-server -m Qwen3-30B-A3B-Q4_K_M.gguf \
  --n-gpu-layers 99 \
  --ctx-size 32768 \
  --batch-size 512 \
  --cache-type-k q8_0 \
  --cache-type-v q8_0 \
  --host 127.0.0.1 --port 8080
```

**Ollama (any GGUF, 32K context, q8_0 KV via env):**

```dockerfile
FROM ./your-model-Q4_K_M.gguf
PARAMETER num_ctx 32768
PARAMETER num_gpu 99
```

```bash
set OLLAMA_KV_CACHE_TYPE=q8_0   # Windows; export on Linux/macOS
ollama create mymodel -f Modelfile
ollama run mymodel "hello"
```

For MoE models, `--n-gpu-layers 99` puts every expert on the GPU; that is what the fit table assumes. Partial offload trades VRAM for latency, not the other way around.

---

## 6. What actually breaks (from running this exact card)

- **Forgetting the 2x.** K and V are separate caches. Halve your KV estimate and everything downstream is wrong.
- **Assuming MHA.** KV heads != attention heads on GQA models. Llama 3 uses 8 KV heads against 32 query heads; use the config's `num_key_value_heads`, not the head count.
- **MoE memory is not active params.** A 3B-active model still holds every expert in VRAM when fully offloaded. The 35B-total/3B-active trunk40 stack measured on this box used 18.5 GiB of the 24 GiB mid-inference.
- **Context is the silent eater.** Doubling ctx doubles the KV column. If you are chasing long context, quantize the KV cache first (q8_0), then the weights.
- **Power limits are real levers.** This board runs at a measured 420 W limit against a 350 W stock TGP; sustained inference pegs the power limit and the card settles at whatever clock the limit allows.

---

## 7. Reproduce any number

Every row above recomputes from two formulas and three config integers per model:

```
KV_bytes = 2 * n_layers * n_kv_heads * head_dim * bytes_per_element * ctx_len
weights  = params * bpw / 8
```

Pull `n_layers`, `num_key_value_heads`, and `head_dim` from the model's `config.json`, plug them in, done. No trust required.

---

*AllieCat Productions -- online business. Numbers measured 2026-12-16 on a 24 GB RTX 3090 box (driver 617.14, 420 W limit, llama.cpp-family engine). Formulas are standard; per-model integers come from the models' published configs.*
