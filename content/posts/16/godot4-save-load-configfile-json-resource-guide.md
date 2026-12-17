---
title: "Godot 4 Save & Load System Guide: ConfigFile, JSON vs Resource Security & Atomic Save Patterns"
date: "2026-12-17"
lane: "16"
slug: "godot4-save-load-configfile-json-resource-guide"
author: "AllieCat Productions"
description: "Godot 4 save and load guide covering ConfigFile, JSON vs ResourceSaver, user:// paths, FileAccess, and atomic save patterns with copy-paste code."
tags: ["godot", "godot4", "gdscript", "save-load", "configfile", "json", "resourcesaver"]
draft: false
categories: ["Game Dev Mechanics"]
review_passes: 3
---

# Godot 4 Save & Load System Guide: ConfigFile, JSON vs Resource Security & Atomic Save Patterns

Saving and loading in Godot 4 has three official routes, each with a different
job. `ConfigFile` is the documented convenience layer for simple settings and
small player state. The `JSON` class handles structured text round-trips.
`ResourceSaver` writes typed `.tres`/`.res` resources. This guide separates what
the official docs actually document from the atomic-save convention teams add on
top, and gives you copy-paste code for each.

All seven sources below are the official `docs.godotengine.org/en/stable` pages,
live-checked HTTP 200 on 2026-12-17.

## The seven official sources

| Source | URL | What it documents |
|---|---|---|
| Saving Games tutorial | `https://docs.godotengine.org/en/stable/tutorials/io/saving_games.html` | `user://` paths, `FileAccess`, `ConfigFile` intro, JSON limitations |
| ConfigFile class | `https://docs.godotengine.org/en/stable/classes/class_configfile.html` | `set_value`, `get_value`, `save`, `save_encrypted`, `load_encrypted`, `load` |
| JSON class | `https://docs.godotengine.org/en/stable/classes/class_json.html` | `stringify`, `parse_string`, float-conversion note |
| ResourceSaver class | `https://docs.godotengine.org/en/stable/classes/class_resourcesaver.html` | `save(resource, path, flags)` |
| FileAccess class | `https://docs.godotengine.org/en/stable/classes/class_fileaccess.html` | `get_var(allow_objects)` and the untrusted-source warning |
| Using Resources tutorial | `https://docs.godotengine.org/en/stable/tutorials/scripting/resources.html` | `Script` as a `Resource`, `.tres`/`.res` serialization |
| DirAccess class | `https://docs.godotengine.org/en/stable/classes/class_diraccess.html` | `rename`, `rename_absolute` overwrite behavior |

## Quick Copy-Paste Summary / Deliverable

```gdscript
# 1. ConfigFile for simple settings and small state
var cfg := ConfigFile.new()
cfg.set_value("Player1", "player_name", "PlayerOne")
cfg.set_value("Player1", "score", 42)
var err := cfg.save("user://save.cfg")          # err == OK on success
err = cfg.load("user://save.cfg")
var name = cfg.get_value("Player1", "player_name", "default")

# 2. JSON for structured data
var data := {"player": "PlayerOne", "score": 42, "inventory": ["sword", "map"]}
var text := JSON.stringify(data)
var parsed = JSON.parse_string(text)            # does not handle errors

# 3. ResourceSaver for typed resources
# In-memory construction first: a Resource subclass with @export fields is a
# plain in-memory object until you save it. Build (or preload) it, set fields,
# then hand it to ResourceSaver.save:
#
#   class_name PlayerStats extends Resource
#   @export var player_name: String = ""
#   @export var score: int = 0
#
#   var res := PlayerStats.new()
#   res.player_name = "PlayerOne"
#   res.score = 42
#   ResourceSaver.save(res, "user://player_stats.res")
#
# Or save an existing typed resource file:
var res := preload("res://data/player_stats.tres")
ResourceSaver.save(res, "user://player_stats.res")
```

## Exact Configuration / Step-by-Step Walkthrough

### Step 1 - pick your storage route

- **ConfigFile** - INI-style key/value store. Best for settings, options, and
  small named state. Documented methods: `set_value(section, key, value)`,
  `get_value(section, key, default)`, `save(path)`, `load(path)`. For encrypted
  files, `save_encrypted(path, key: PackedByteArray)` pairs with
  `load_encrypted(path, key)`; there is also a password-based pair,
  `save_encrypted_pass(path, password)` and `load_encrypted_pass(path, password)`.
- **JSON** - structured text. `stringify()` converts any data type into a JSON
  string; `parse_string()` reads it back but does not handle errors, so you must
  guard the result yourself.
- **ResourceSaver** - writes a `Resource` object to disk. Signature documented as
  `save(resource: Resource, path: String = "", flags: BitField[SaverFlags] = 0)`.
  Use it when your save data is already a typed `.tres`/`.res` resource.

### Step 2 - write to `user://`, not `res://`

The Saving Games tutorial points writes at `user://`, the per-user writable
directory. `res://` is your read-only project folder and is the wrong target for
runtime saves. `FileAccess` is the documented class for raw file reads and
writes when you need byte-level control instead of ConfigFile or JSON.

### Step 3 - save atomically (convention, not a documented Godot API)

Godot does not document an atomic-save API, so the safe pattern is a convention:
write to a temp file, then rename it over the real target. A rename is atomic on
the same filesystem, so a crash mid-write leaves the previous save intact.

`DirAccess.rename(from, to)` is documented as: "Renames (move) the from file or
directory to the to destination. Both arguments should be paths to files or
directories, either relative or absolute. If the destination file or directory
exists and is not access-protected, it will be overwritten." The static
`DirAccess.rename_absolute(from, to)` is the same operation and "Supports only
absolute paths" - which is what you want when `path` already carries a
`user://`-style prefix. Do not delete the old file before renaming: the rename
overwrites it, and deleting first destroys the atomicity you are after.

```gdscript
func save_atomic(cfg: ConfigFile, path: String) -> Error:
    var tmp := path + ".tmp"
    var err := cfg.save(tmp)
    if err != OK:
        return err
    return DirAccess.rename_absolute(tmp, path)
```

### Step 4 - load with a fallback

Always check the return code. `ConfigFile.load` and `FileAccess` both report
errors, and `JSON.parse_string` can return something unexpected on malformed
input. Fall back to defaults instead of crashing.

```gdscript
func load_with_fallback() -> Dictionary:
    var cfg := ConfigFile.new()
    if cfg.load("user://save.cfg") != OK:
        return {"player": "default", "score": 0}
    return {"player": cfg.get_value("Player1", "player_name", "default"),
            "score": cfg.get_value("Player1", "score", 0)}
```

### Step 5 - treat untrusted saves as executable input

A save file you did not write yourself is a deserialization surface, and in
Godot that surface can carry code. The Using Resources tutorial states that
"Anything Godot saves or loads from disk is a resource. Be it a scene (a .tscn
or a .scn file), an image, a script..." - so a `Script` is itself a `Resource`,
and a `.tres`/`.res` save can embed one.

The FileAccess class reference documents `get_var(allow_objects: bool = false)`
with this warning: "Warning: Deserialized objects can contain code which gets
executed. Do not use this option if the serialized object comes from untrusted
sources to avoid potential security threats such as remote code execution."

One honesty note: the ResourceSaver class page
(`class_resourcesaver.html`) does not itself carry that warning banner. The
risk is real anyway, and it lives on the load side: when you hand an untrusted
`.tres`/`.res` file to `ResourceLoader.load` (or feed its bytes through
`FileAccess.get_var` with object decoding enabled), an embedded `Script`
resource is instantiated and its code can execute. Practical rules:

- Only load saves from directories you control (`user://` writes you made).
- If you must accept third-party save files, validate structure before use and
  treat embedded scripts as untrusted code.
- Prefer `ConfigFile`/`JSON` for data you exchange with strangers; they carry
  no executable objects.

## Format Decision Table

| Format | Use case | Human-readable | Type fidelity | Untrusted-input safety |
|---|---|---|---|---|
| `ConfigFile` | Settings, options, small named state | Yes - INI-style text with sections and keys | Low - values round-trip through INI text; no typed objects | High - plain key/value text, no embedded objects |
| `JSON` | Structured data exchange, mods, web APIs | Yes - plain text | Medium - one number type only; `Vector2`/`Vector3`/`Color`/`Rect2`/`Quaternion` must be translated by hand | High - plain text, no embedded objects |
| `ResourceSaver` (`.tres`/`.res`) | Typed game state that is already a `Resource` | Sometimes - `.tres` is text, `.res` is binary | High - typed resources with their fields preserved | Lower - deserialized objects can contain code which gets executed; validate untrusted files |

## Common Failure Modes & Practical Fixes

| Failure mode | Cause | Fix | Source |
|---|---|---|---|
| Save vanishes after update | Wrote to `res://` | Write to `user://`; `res://` is read-only at runtime | Saving Games tutorial |
| `JSON.parse_string` returns null | Malformed input, no error handling | Check the result before use; `parse_string` does not handle errors | JSON class |
| Corrupted save after a crash | Non-atomic write overwrote the good file | Use the temp-then-rename convention from Step 3 | DirAccess class |
| `ConfigFile.load` fails silently | Ignored the return code | Compare against `OK` and fall back to defaults | ConfigFile class |
| Encrypted save unreadable | Used `save` instead of `save_encrypted` | Use the `save_encrypted(path, key)`/`load_encrypted(path, key)` pair (or the `save_encrypted_pass`/`load_encrypted_pass` password pair) for encrypted files | ConfigFile class |
| Resource save lost type info | Saved raw data instead of a `Resource` | Use `ResourceSaver.save` with a typed resource | ResourceSaver class |
| Untrusted save executes code on load | Deserialized objects can contain executable code | Validate structure before use; treat embedded `Script` resources as untrusted code | FileAccess class |
| Numbers come back as floats | JSON converts all numerical values to float types | Compare with a tolerance, or store integers as strings when exactness matters | JSON class |
| `Vector2`/`Vector3`/`Color`/`Rect2`/`Quaternion` will not parse | JSON cannot parse these types | Translate them to and from types JSON can handle before saving | Saving Games tutorial |

## Documented vs convention

**Documented by the official Godot 4 stable docs (accessed 2026-12-17):**
`ConfigFile.set_value`/`get_value`/`save`/`load`,
`ConfigFile.save_encrypted(path, key)`/`load_encrypted(path, key)` and the
`save_encrypted_pass`/`load_encrypted_pass` password pair,
`JSON.stringify`/`parse_string`, `ResourceSaver.save(resource, path, flags)`,
`user://` paths, `FileAccess` for raw file access, `FileAccess.get_var` with
`allow_objects`, and `DirAccess.rename`/`rename_absolute`.

**Convention added by this guide, not a documented Godot API:** the
write-to-temp-then-rename atomic pattern, and the load-with-fallback shape. These
are standard safe-save practice, presented as a convention so you can judge them
against your own project.

*Published by AllieCat Productions (online digital publishing & tools).*
