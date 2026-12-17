---
title: "jq JSON CLI Cookbook: Filtering, Selecting, Transforming & Formatting API Output Safely"
date: "2026-12-17"
lane: "12"
slug: "jq-json-cli-filtering-transform-cookbook"
author: "AllieCat Productions"
description: "Copy-paste jq cookbook: flags -r -c -e -s -S --arg --argjson, filters select, map, group_by, sort_by, to_entries and @csv, with runnable API examples."
tags: ["jq", "json", "cli", "api", "shell"]
draft: false
categories: ["CLI & Git Recipes"]
review_passes: 3
---

# jq JSON CLI Cookbook: Filtering, Selecting, Transforming & Formatting API Output Safely

Every flag and filter semantic below is quoted from the official jq manual at https://jqlang.org/manual/ (accessed 2026-12-17). Every example in this guide was run live against jq 1.8.2, so the inputs and outputs shown are tested outputs, not guesses. All paths are generic: `example.com` for APIs, `~/data` for local files, `./project` for a code tree. Items labeled "practical convention" are working habits, not documented requirements.

## Quick Copy-Paste Summary / Deliverable

The seven flags and twelve core filters that cover most day-to-day API work:

| Flag | Short | Documented behavior (condensed from the manual) |
|------|-------|--------------------------------------------------|
| `--raw-output` | `-r` | String results are written directly to standard output rather than formatted as a JSON string with quotes |
| `--compact-output` | `-c` | Pretty-printing is replaced by putting each JSON object on a single line |
| `--exit-status` | `-e` | Exit status is 0 if the last output was neither false nor null, 1 if it was false or null, 4 if no valid result was ever produced; normally jq exits with 2 if there was any usage problem or system error, 3 if there was a jq program compile error, or 0 if the jq program ran |
| `--slurp` | `-s` | The entire input stream is read into a large array and the filter runs just once |
| `--sort-keys` | `-S` | Output the fields of each object with the keys in sorted order |
| `--arg name value` | | Passes a value to the program as a predefined string variable `$name` |
| `--argjson name JSON-text` | | Passes a JSON-encoded value to the program as a predefined variable `$name` |

| Filter | What it does |
|--------|--------------|
| `.` | Returns the whole input unchanged |
| `.foo` | Selects the value of the `foo` field of an object |
| `.[]` | Iterates every element of an array (or every value of an object) |
| `expr1 \| expr2` | Pipes the output of `expr1` into `expr2` |
| `select(f)` | Produces its input unchanged if `f` returns true, otherwise no output |
| `map(f)` | Applies `f` to every element of an array and collects the results |
| `has(key)` | Returns whether an object has the given key, or an array has an element at the given index |
| `a // b` | Produces results of `a` that are neither false nor null; if none, produces `b` |
| `group_by(f)` | Groups array elements by the value of `f`, returning sorted groups |
| `sort_by(f)` | Sorts an array by comparing the result of `f` on each element |
| `unique_by(f)` | Keeps only one element for each distinct value obtained via `f` |
| `to_entries` / `from_entries` | Convert between an object and an array of key-value pairs |

Formatters `@csv`, `@tsv` and `@sh` render arrays as CSV, tab-separated values, and POSIX-shell-escaped strings respectively (details in step 11).

## Exact Configuration / Step-by-Step Walkthrough

### Step 1 -- Pull fields out of API JSON with `.`, `.foo`, `.[]` and `|`

The pipe `|` chains expressions: the output of the left side becomes the input of the right side. `.items[] | .name` iterates the array and then selects the `name` field of each element.

```bash
echo '{"items":[{"n":"a"},{"n":"b"}]}' | jq -c '.items[] | .n'
```

Live output:

```text
"a"
"b"
```

Nested access just keeps chaining:

```bash
echo '{"a":{"b":[1,2]}}' | jq -c '.a.b[]'
```

Live output: `1` then `2`, one value per line. To collect iterated values back into a single array, wrap the iteration in `[ ... ]`:

```bash
echo '[{"name":"w"}]' | jq -c '[.[] | .name]'
```

Live output: `["w"]`.

### Step 2 -- `-r` / `--raw-output`: talk to non-JSON systems

From the manual: "With this option, if the filter's result is a string then it will be written directly to standard output rather than being formatted as a JSON string with quotes. This can be useful for making jq filters talk to non-JSON-based systems."

```bash
echo '"txt"' | jq '.'
echo '"txt"' | jq -r '.'
```

Live output: `"txt"` with `-c`-less default printing (quotes included), and `txt` with `-r` (quotes gone). Practical convention: whenever the extracted value feeds `curl`, `grep`, a loop variable, or a file, reach for `-r` first.

### Step 3 -- `-c` / `--compact-output` and `-S` / `--sort-keys`

From the manual: "By default, jq pretty-prints JSON output. Using this option will result in more compact output by instead putting each JSON object on a single line." And: "Output the fields of each object with the keys in sorted order."

```bash
echo '{"b":2,"a":1}' | jq -cS '.'
```

Live output: `{"a":1,"b":2}` -- compact and keys sorted in one pass. Practical convention: `-cS` is the right default for diffs, checksums and log lines; plain pretty-print is for human reading.

### Step 4 -- `select(f)` and `has(key)`: filter without awk

From the manual: "The function select(f) produces its input unchanged if f returns true for that input, and produces no output otherwise. It's useful for filtering lists: [1,2,3] | map(select(. >= 2)) will give you [2,3]."

```bash
echo '[1,2,3]' | jq -c 'map(select(. >= 2))'
```

Live output: `[2,3]`. On objects:

```bash
echo '[{"id":7,"name":"x"},{"name":"no-id"}]' | jq -c 'map(select(has("id")))'
```

Live output: `[{"id":7,"name":"x"}]` -- the second object has no `id` key, so `select(has("id"))` drops it and only the first object survives.

Practical convention (POSIX shells -- bash, zsh, sh): `jq -c 'select(has("id"))'` -- single quotes around the whole filter, double quotes inside it. On Windows cmd.exe or PowerShell the inner double quotes can get mangled and jq receives `has(id)` instead; see the failure-mode table.

From the manual: "The builtin function has returns whether the input object has the given key, or the input array has an element at the given index." Passing the key as a variable avoids quoting problems entirely:

```bash
echo '{"id":7,"name":"x"}' | jq -c --arg k id 'has($k)'
```

Live output: `true`.

### Step 5 -- `//` the alternative operator: survive missing fields

Manual examples, run live:

```bash
echo 'null' | jq -c 'empty // 42'
echo '{"foo": 19}' | jq -c '.foo // 42'
echo '{}' | jq -c '.foo // 42'
```

Live output: `42`, `19`, `42`. Precedence note from the manual: "in false, 1 // 2 the left-hand side of // is 1, not false, 1" -- meaning `false, 1 // 2 parses the same way as false, (1 // 2)`. And `//` chains:

```bash
echo '{"a":{"b":1}}' | jq -c '.a.c // .a.b // 42'
echo '{"a":null}' | jq -c '.a.b // 42'
echo 'true' | jq -c '. // 42'
echo 'false' | jq -c '. // 42'
```

Live output: `1`, `42`, `true`, `42`. Practical convention: `.field // "default"` is the cheapest way to make API output that varies between endpoints safe to consume.

### Step 6 -- `map(...)`, `to_entries` and `from_entries`: reshape payloads

From the manual: "These functions convert between an object and an array of key-value pairs. If to_entries is passed an object, then for each k: v entry in the input, the output array includes {"key": k, "value": v}. from_entries does the opposite conversion, and with_entries(f) is a shorthand for to_entries | map(f) | from_entries, useful for doing some operation to all keys and values of an object. from_entries accepts "key", "Key", "name", "Name", "value", and "Value" as keys." Live:

```bash
echo '{"a":1,"x":{"y":2}}' | jq -c 'to_entries'
echo '[{"key":"a","value":1},{"key":"b","value":2}]' | jq -c 'from_entries'
echo '{"a":1,"x":{"y":2}}' | jq -c 'to_entries | from_entries'
```

Live output: `[{"key":"a","value":1},{"key":"x","value":{"y":2}}]`, then `{"a":1,"b":2}`, then the original object `{"a":1,"x":{"y":2}}` round-tripped. `map(f)` applies a filter to every element:

```bash
echo '[{"n":1},{"n":2}]' | jq -c 'map(.n) | add'
```

Live output: `3`. Practical convention: `map(.field) | add` is the jq idiom for summing a column; there is no separate `sum` builtin to remember.

### Step 7 -- `group_by`, `sort_by`, `unique_by`: aggregate and dedupe

From the manual: "group_by(.foo) takes as input an array, groups the elements having the same .foo field into separate arrays, and produces all of these arrays as elements of a larger array, sorted by the value of the .foo field."

```bash
echo '[{"k":"a","v":1},{"k":"b","v":2},{"k":"a","v":3}]' | jq -c 'group_by(.k)'
echo '[{"id":7},{"id":8},{"id":7}]' | jq -c 'group_by(.id) | map(.[0])'
```

Live output: `[[{"k":"a","v":1},{"k":"a","v":3}],[{"k":"b","v":2}]]`, and `group_by` used as a dedupe: `[{"id":7},{"id":8}]`.

From the manual: "sort_by may be used to sort by a particular field of an object, or by applying any jq filter. sort_by(f) compares two elements by comparing the result of f on each element." The manual's own example, run live:

```bash
echo '[{"foo":4, "bar":10}, {"foo":3, "bar":10}, {"foo":2, "bar":1}]' | jq -c 'sort_by(.foo)'
```

Live output: `[{"foo":2,"bar":1},{"foo":3,"bar":10},{"foo":4,"bar":10}]`. And from the manual: "The unique function takes as input an array and produces an array of the same elements, in sorted order, with duplicates removed." For the dedupe variant, from the manual: "The unique_by(path_exp) function will keep only one element for each value obtained by applying the argument. Think of it as making an array by taking one element out of every group produced by group."

```bash
echo '[3,1,2]' | jq -c 'unique'
echo '[{"id":1},{"id":2},{"id":1}]' | jq -c 'unique_by(.id)'
```

Live output: `[1,2,3]` and `[{"id":1},{"id":2}]`.

### Step 8 -- `--arg` and `--argjson`: inject values safely

From the manual: "This option passes a value to the jq program as a predefined variable. If you run jq with --arg foo bar, then $foo is available in the program and has the value "bar". Note that value will be treated as a string, so --arg foo 123 will bind $foo to "123"." And: "This option passes a JSON-encoded value to the jq program as a predefined variable. If you run jq with --argjson foo 123, then $foo is available in the program and has the value 123."

```bash
echo '{"n":"123"}' | jq -c --arg n 123 '{arg:$n}'
echo '{"n":"123"}' | jq -c --argjson n 123 '{arg:$n}'
```

Live output: `{"arg":"123"}` (string binding) and `{"arg":123}` (number binding). Practical convention: never interpolate user input into the filter text with shell variables -- pass it through `--arg`/`--argjson` so the value is always data, never code.

### Step 9 -- `-s` / `--slurp`: one filter run over the whole stream

From the manual: "Instead of running the filter for each JSON object in the input, read the entire input stream into a large array and run the filter just once."

```bash
echo '[1,2,3]' | jq -c -s '.'
```

Live output: `[[1,2,3]]` -- the stream was wrapped into one array before the filter ran. Practical convention: slurp is what makes cross-document work (comparing NDJSON lines, computing totals across many small JSON files) possible in a single pass.

### Step 10 -- `-e` / `--exit-status`: make jq a script guard

From the manual: "Sets the exit status of jq to 0 if the last output value was neither false nor null, 1 if the last output value was either false or null, or 4 if no valid result was ever produced. Normally jq exits with 2 if there was any usage problem or system error, 3 if there was a jq program compile error, or 0 if the jq program ran. Another way to set the exit status is with the halt_error builtin function."

```bash
echo '5' | jq -e '.'
echo 'null' | jq -e '.'
echo 'false' | jq -e '.'
echo '[]' | jq -e '.[]'
```

Live output: the first prints `5` with exit status 0; the second prints `null` with exit status 1; the third prints `false` with exit status 1; the fourth prints nothing with exit status 4, because no valid result was ever produced. A usage problem or system error exits 2, and a jq program compile error exits 3. Practical convention: `curl -sf https://example.com/api/thing | jq -e '.data' > /dev/null && echo ok || echo missing` turns a missing field into a real branch in a shell script.

### Step 11 -- `@csv`, `@tsv`, `@sh`: format for other tools

From the manual: "@csv: The input must be an array, and it is rendered as CSV with double quotes for strings, and quotes escaped by repetition." "@tsv: The input must be an array, and it is rendered as TSV (tab-separated values)." "@sh: The input is escaped suitable for use in a command-line for a POSIX shell. If the input is an array, the output will be a series of space-separated strings."

```bash
echo '[["name","qty"],["it,has comma","3"]]' | jq -r '.[] | @csv'
echo '[["n","q"],["w","3"]]' | jq -r '.[] | @tsv'
echo '["hello world"]' | jq -r '@sh'
```

Live output: `"name","qty"` and `"it,has comma","3"`; `n<TAB>q` and `w<TAB>3`; and `'hello world'`. Practical convention: pair `@csv`/`@tsv` with `-r` (see failure mode 5), and use `@sh` when jq output feeds `xargs` or a `for` loop.

## Common Failure Modes & Practical Fixes

| # | Failure mode | What you actually see | Practical fix |
|---|--------------|-----------------------|---------------|
| 1 | Missing `-r` on string output | `"txt"` arrives with quotes and confuses downstream tools | Add `-r`; documented behavior: strings are written directly instead of formatted as JSON strings with quotes |
| 2 | `.foo` applied to an array | `jq: error (at <stdin>:1): Cannot index array with string ("foo")` | Use `map(.foo)`, or check type first with `if type=="array" then ... end` |
| 3 | Silent null propagation | `.a.c.d` on `{"a":{"b":1}}` prints `null` with no error | Use the alternative operator: `.a.c.d // "fallback"` |
| 4 | Shell quoting errors | On Windows cmd.exe or PowerShell, `has("id")` can arrive at jq as `has(id)`: `jq: error: id/0 is not defined` | Under POSIX shells (bash/zsh/sh) wrap the whole filter in single quotes; on Windows cmd.exe/PowerShell pass the key with `--arg k id 'has($k)'` to avoid inner double quotes entirely |
| 5 | `@csv` without `-r` | Output is `"\"name\",\"qty\""` -- JSON-escaped | Pipe through `-r` so the CSV renders cleanly |
| 6 | `from_entries` given the wrong shape | `Cannot index string with string ("key")` on an object input | Pass an array of `{"key":..., "value":...}` objects |
| 7 | Ignoring `-e` exit codes | A script treats `null` output as success | Branch on jq exit status: 0 success, 1 false/null, 4 no valid result ever produced |

## Sources

- jq manual -- https://jqlang.org/manual/ (accessed 2026-12-17; all flag and filter quotations above come from this page)

*Published by AllieCat Productions (online digital publishing & tools).*
