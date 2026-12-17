---
title: "llama-server Structured Outputs Guide: JSON Schema, response_format & GBNF Grammars"
date: "2026-12-17"
lane: "01"
slug: "llama-server-structured-outputs-json-schema-grammar-guide"
author: "AllieCat Productions"
description: "A practical llama-server structured outputs guide covering JSON Schema response_format, GBNF grammar rules, copy-paste curl examples, and failure modes."
tags: ["llama.cpp", "llama-server", "json-schema", "gbnf", "structured-outputs", "local-llm"]
draft: false
categories: ["Local AI Hardware"]
review_passes: 3
---

# llama-server Structured Outputs Guide: JSON Schema, response_format & GBNF Grammars

llama-server is the HTTP server bundled with llama.cpp, and it exposes three practical ways to force the model into structured output: OpenAI-style `response_format` on the chat endpoint, a `json_schema` request field for grammar-based sampling, and raw GBNF grammars (GGML BNF) for full control. This guide quotes the official documentation directly and gives you copy-paste requests you can run against a local server today.

## Quick Copy-Paste Summary / Deliverable

Start the server, then send a schema-constrained chat request:

```bash
llama-server -m ./project/models/your-model.gguf --port 8080
```

```bash
curl -s http://127.0.0.1:8080/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "messages": [
      {"role": "system", "content": "You output JSON only."},
      {"role": "user", "content": "List three planets with their average distance from the sun in millions of km."}
    ],
    "response_format": {
      "type": "json_schema",
      "schema": {
        "type": "object",
        "properties": {
          "planets": {
            "type": "array",
            "items": {
              "type": "object",
              "properties": {
                "name": {"type": "string"},
                "distance_mkm": {"type": "number"}
              },
              "required": ["name", "distance_mkm"]
            }
          }
        },
        "required": ["planets"]
      }
    }
  }'
```

The documented behavior, quoted verbatim from the server README: "The `response_format` parameter supports both plain JSON output (e.g. `{"type": "json_object"}`) and schema-constrained JSON (e.g. `{"type": "json_object", "schema": {"type": "string", "minLength": 10, "maxLength": 100}}` or `{"type": "json_schema", "schema": {"properties": { "name": { "title": "Name",  "type": "string" }, "date": { "title": "Date",  "type": "string" }, "participants": { "items": {"type: "string" }, "title": "Participants",  "type": "string" } } } }`), similar to other OpenAI-inspired API providers. The OpenAI wrapper form `{"type": "json_schema", "json_schema": {"name": ..., "strict": ..., "schema": {...}}}` is also accepted."

## The Three Structured Output Mechanisms Compared

| Mechanism | How you pass it | Endpoint it fits | What it constrains |
|---|---|---|---|
| `response_format: {"type": "json_object"}` | Request field on `/v1/chat/completions` | OpenAI-compatible chat | Plain JSON output; documented alongside schema-constrained JSON |
| `response_format: {"type": "json_schema", "schema": {...}}` | Request field on `/v1/chat/completions`; OpenAI wrapper form also accepted | OpenAI-compatible chat | JSON constrained to your schema; documented verbatim above |
| `json_schema` request field | Request field on the `/completion`-style API | Completion-style requests | "Set a JSON schema for grammar-based sampling (e.g. `{"items": {"type": "string"}, "minItems": 10, "maxItems": 100}` of a list of strings, or `{}` for any JSON)" |
| `grammar` request field (GBNF) | Request field on the `/completion`-style API | Completion-style requests | "Set grammar for grammar-based sampling.  Default: no grammar" |
| `--grammar` / `--grammar-file` CLI flags | Server startup flags | Whole server instance | "BNF-like grammar to constrain generations (see samples in grammars/ dir)" |

A practical convention: use `response_format` when you are already talking OpenAI-style to the chat endpoint, and use the `grammar` field or CLI flags when you want hand-written control over the exact character-level rules. Both paths end up as grammar-based sampling -- the docs point to `tests/test-json-schema-to-grammar.cpp` "for supported features." Scope note: sending both `response_format` and a raw `grammar` field in one request is undocumented in these READMEs -- stick to one mechanism per request as a practical convention.

## Step-by-Step Walkthrough

**Step 1: start the server.** As above, `llama-server -m ./project/models/your-model.gguf --port 8080`. The server's `/props` endpoint documents `default_generation_settings` showing `"max_tokens": -1` (unbounded) -- a practical convention is to leave it that way for schema-constrained output so the model can finish a large JSON object.

**Step 2: request plain JSON.** Send `"response_format": {"type": "json_object"}` on `/v1/chat/completions`. This is the plain-JSON form quoted verbatim in the summary above.

**Step 3: constrain JSON with a schema.** Send `"response_format": {"type": "json_schema", "schema": {...}}` with your own JSON Schema. The documented example uses `{"type": "string", "minLength": 10, "maxLength": 100}` for a simple string field, and a properties map for objects.

**Step 4: use the OpenAI wrapper form if your client emits it.** The docs state the wrapper form `{"type": "json_schema", "json_schema": {"name": ..., "strict": ..., "schema": {...}}}` "is also accepted", so OpenAI SDK-style payloads work without rewriting. Scope note: the README does not define `strict` flag semantics on the llama.cpp side, so do not assume the flat and wrapper forms behave identically.

**Step 5: use the completion-style fields.** The `grammar` field is documented as "Set grammar for grammar-based sampling.  Default: no grammar", and the `json_schema` field sets "a JSON schema for grammar-based sampling (e.g. `{"items": {"type": "string"}, "minItems": 10, "maxItems": 100}` of a list of strings, or `{}` for any JSON)". The server README also notes that "/completion-specific features such as `mirostat` are also supported" on the chat endpoint -- llama.cpp features travel between the two APIs.

**Step 6: pin a grammar at server start.** The CLI table documents two flags: `--grammar GRAMMAR` ("BNF-like grammar to constrain generations (see samples in grammars/ dir)") and `--grammar-file FNAME` ("file to read grammar from"). A practical convention: keep reusable grammars in files and point `--grammar-file` at them instead of pasting long rules into a shell flag.

**Step 7: write your first GBNF rule.** From the GBNF guide: "The basic format of a production rule is `nonterminal ::= sequence...`." The dedicated root-rule section shows that `root` specifies the pattern for the overall output, and the chess example shows comments and grouping: `root ::= ( "1. " move " " move "\n" ([1-9] [0-9]? ". " move " " move "\n")+ )`.

**Step 8: use repetition, ranges, and alternatives.** Verbatim: "`*` after a symbol or sequence means that it can be repeated zero or more times (equivalent to `{0,}).`", "`+` denotes that the symbol or sequence should appear one or more times (equivalent to `{1,}).`", "`?` makes the preceding symbol or sequence optional (equivalent to `{0,1}).`" Terminals "can be specified as a sequence like `"1"` or `"O-O"` or as ranges like `[1-9]` or `[NBKQR]`", and "Character ranges can be negated with `^`". Alternatives: "Alternatives, denoted by `|`, give different sequences that are acceptable."

**Step 9: match tokenizer tokens when needed.** The token rules match specific tokens rather than characters: `<token>` (for example `<think>` "will match the token whose text is exactly `<think>`"), token IDs like `<[1000]>`, inclusive ranges like `<[1000,1005-1010]>`, and negation with `!` such as `!<[1000]>`. The guide warns that a token string "only works if the string tokenizes to exactly one token in the vocabulary, otherwise the grammar will fail to parse", and that "Tokens are matched whole, so a token rule can only match at the start of a token".

**Step 10: diagnose a broken grammar.** The server README documents the parse-error path on the `/completions` endpoint: when the server receives invalid grammar, it returns `"message": "Failed to parse grammar"` with `"type": "invalid_request_error"` and code 400. A practical convention: pin reusable grammars with `--grammar-file` so parse failures surface at server startup -- far cheaper to debug than a mid-request surprise -- and validate a per-request `grammar` payload through a tiny local completion call before wiring it into app code.

## Common Structured-Output Failure Modes & Practical Fixes

| Failure mode | What happens | Practical fix |
|---|---|---|
| Forgetting the `root` rule in GBNF | A grammar without a `root` production gives the sampler no starting pattern | Define `root ::= ...` explicitly; the GBNF guide has a dedicated "The root rule" section |
| Inefficient optional repetitions | The syntax `x? x? x?.... x?` (with N repetitions) may result in extremely slow sampling | Write `x{0,N}` instead, per the GBNF guide's "Efficient optional repetitions" troubleshooting note |
| `max_tokens` cut mid-JSON | A small explicit token budget stops generation before the closing brace | Leave `max_tokens` at the documented default of `-1`, or size the budget to the expected output |
| Token string that is not a single token | "the grammar will fail to parse" when a token string splits across vocab tokens | Check tokenization first, or fall back to the token-ID form `<[1234]>` |
| Schema features not supported | A JSON Schema construct the grammar converter does not implement | Consult the docs' pointer to `tests/test-json-schema-to-grammar.cpp` "for supported features"; the GBNF guide also has an "A word about additionalProperties" section |
| Grammar accepted but output still loose | Grammar constrains syntax, not semantics | Pair a tight grammar with a system prompt that states the content rules |

## Sources

- llama.cpp server README (master): https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md -- accessed 2026-12-17
- llama.cpp GBNF guide (master): https://raw.githubusercontent.com/ggml-org/llama.cpp/master/grammars/README.md -- accessed 2026-12-17

*Published by AllieCat Productions (online digital publishing & tools).*
