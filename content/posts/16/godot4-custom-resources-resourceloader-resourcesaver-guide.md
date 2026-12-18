---
title: "Godot 4 Custom Resources Guide: ResourceLoader Cache Modes, preload vs load, and ResourceSaver Flags"
date: "2026-12-17"
lane: "16"
slug: "godot4-custom-resources-resourceloader-resourcesaver-guide"
author: "AllieCat Productions"
description: "Godot 4 custom resource guide: Resource subclassing, cache modes, preload vs load, threaded loading, and ResourceSaver save flags with code."
tags: ["godot", "godot4", "gdscript", "resources", "resourceloader", "resourcesaver"]
draft: false
categories: ["Game Dev Mechanics"]
review_passes: 3
---

# Godot 4 Custom Resources Guide: ResourceLoader Cache Modes, preload vs load, and ResourceSaver Flags

Custom resources are how a Godot 4 project carries typed data without forcing
everything into scenes or config files. This guide covers the four official
pages that define the system: the Using Resources tutorial and the class
references for Resource, ResourceLoader, and ResourceSaver. For ConfigFile
and JSON save-game persistence, see our separate Godot 4 Save & Load guide.

## Custom Resource subclasses

A custom resource starts as a script that extends Resource. The tutorial's
own example defines a stats container with exported properties:

```gdscript
class_name BotStats
extends Resource
@export var health: int
@export var sub_resource: Resource
@export var strings: PackedStringArray
# Make sure that every parameter has a default value.
# Otherwise, there will be problems with creating and editing
# your resource via the inspector.
func _init(p_health = 0, p_sub_resource = null, p_strings = []):
    health = p_health
    sub_resource = p_sub_resource
    strings = p_strings
```

Two rules do the heavy lifting here. `@export` properties are what the editor
sees and serializes into `.tres`/`.res` files. And the constructor comment above
is the documented rule for deserialization: give every constructor parameter a
default value, or the inspector cannot create and edit the resource. The class
reference adds the C# variant of the same rule, warning that a parameterless
constructor is not the same thing as a constructor with all default values.

`Resource` itself is documented as "the base class for all Godot-specific
resource types, serving primarily as data containers." Because resources are
reference-counted, they are freed when no longer in use, and they can be nested
inside other resources and saved on disk. `PackedScene` is itself a resource,
which is why scenes and resources share the same loading machinery.

## Sharing, duplication, and local-to-scene

Resources are shared by reference. Per the class reference:

> The engine keeps a global cache of all loaded resources, referenced by paths
> (see `ResourceLoader.has_cached()`). A resource will be cached when loaded
> for the first time and removed from cache once all references are released.
> When a resource is cached, subsequent loads using its path will return the
> cached reference.

The practical consequence: if you mutate a resource that several scenes or
nodes reference, every referencing instance sees the change. When you want an
independent copy instead, use `duplicate()`, whose signature is
`duplicate( deep: bool = false )`. The documented behavior:

> If `deep` is `false`, a **shallow** copy is returned: nested `Array`,
> `Dictionary`, and **Resource** properties are not duplicated and are shared
> with the original resource.

and with deep copying:

> **Note:** When duplicating with `deep` set to `true`, each resource found,
> including the one on which this method is called, will be only duplicated
> once and referenced as many times as needed in the duplicate. For instance,
> if you are duplicating resource A that happens to have resource B referenced
> twice, you'll get a new resource A' referencing a new resource B' twice.

One more documented detail: `duplicate(true)` only duplicates **local**
sub-resources. For external sub-resources, the class reference points to
`duplicate_deep()`, which duplicates deeply with extra control over how
subresources are handled.

The `resource_local_to_scene` property (default `false`) flips a resource so
each scene instance gets its own copy. Per the class reference:

> If `true`, the resource is duplicated for each instance of all scenes using
> it. At run-time, the resource can be modified in one scene without affecting
> other instances (see `PackedScene.instantiate()`).

One documented caveat: "Changing this property at run-time has no effect on
already created duplicate resources." That caveat is the key to the pattern:
the property does its work for sub-resources saved inside a `.tscn` BEFORE
instantiation -- typically toggled in the Inspector -- not for resources you
allocate at run-time. A practical convention (not a documented rule) for
giving an instantiated scene per-instance data at run-time:

```gdscript
@export var shared_stats: BotStats

func _ready():
    # Assign a BotStats resource in the Inspector before running.
    if shared_stats != null:
        # Each node gets an independent runtime copy of the shared resource.
        var stats := shared_stats.duplicate()
```

## preload() vs load() vs threaded loading

The tutorial documents two synchronous ways to load resources from code. The
plain `load()` function runs at runtime:

```gdscript
# Godot loads the Resource when it reads this very line.
var imported_resource = load("res://robi.png")
```

`preload()` runs at compile-time:

> "You can also `preload` resources. Unlike `load`, this function will read the
> file from disk and load it at compile-time. As a result, you cannot call
> `preload` with a variable path: you need to use a constant string."

The documented warning attached to it: "Preloaded resources will only be freed
on exit. However, users should not rely on this behavior, as it may change in
the near future."

For large resources that would stall the main thread, `ResourceLoader` offers
threaded loading. The request method is
`load_threaded_request( path: String, type_hint: String = "", use_sub_threads: bool = false, cache_mode: CacheMode = 1 )`,
documented as:

> "Loads the resource using threads. If `use_sub_threads` is `true`, multiple
> threads will be used to load the resource, which makes loading faster, but
> may affect the main thread (and thus cause game slowdowns)."

Poll it with `load_threaded_get_status()`, which returns one of four
`ThreadLoadStatus` constants, then collect with `load_threaded_get()`:

```gdscript
# Practical convention for a loading screen; the API names are the documented ones.
func _process(_delta):
    var progress = []
    var load_status = ResourceLoader.load_threaded_get_status("res://big_resource.tres", progress)
    if load_status == ResourceLoader.THREAD_LOAD_LOADED:
        var res = ResourceLoader.load_threaded_get("res://big_resource.tres")
```

The four statuses, in documented order: `THREAD_LOAD_INVALID_RESOURCE` (0),
`THREAD_LOAD_IN_PROGRESS` (1), `THREAD_LOAD_FAILED` (2), and
`THREAD_LOAD_LOADED` (3).

## The five ResourceLoader cache modes

The class reference lists five `CacheMode` constants. Per the class reference:

> **CACHE_MODE_IGNORE = 0**
> Neither the main resource (the one requested to be loaded) nor any of its
> subresources are retrieved from cache nor stored into it. Dependencies
> (external resources) are loaded with `CACHE_MODE_REUSE`.
>
> **CACHE_MODE_REUSE = 1**
> The main resource (the one requested to be loaded), its subresources, and
> its dependencies (external resources) are retrieved from cache if present,
> instead of loaded. Those not cached are loaded and then stored into the
> cache. The same rules are propagated recursively down the tree of
> dependencies (external resources).
>
> **CACHE_MODE_REPLACE = 2**
> Like `CACHE_MODE_REUSE`, but the cache is checked for the main resource (the
> one requested to be loaded) as well as for each of its subresources. Those
> already in the cache, as long as the loaded and cached types match, have
> their data refreshed from storage into the already existing instances.
> Otherwise, they are recreated as completely new objects.
>
> **CACHE_MODE_IGNORE_DEEP = 3**
> Like `CACHE_MODE_IGNORE`, but propagated recursively down the tree of
> dependencies (external resources).
>
> **CACHE_MODE_REPLACE_DEEP = 4**
> Like `CACHE_MODE_REPLACE`, but propagated recursively down the tree of
> dependencies (external resources).

`load_threaded_request()` takes a `cache_mode` parameter (defaulting to 1,
which is `CACHE_MODE_REUSE`), so threaded loads participate in the same cache
rules as synchronous ones.

## ResourceSaver.save() and the saver flags

`ResourceSaver.save()` has the signature
`save( resource: Resource, path: String = "", flags: SaverFlags = 0 )` and
returns an `Error`. The documented behavior:

> Saves a resource to disk to the given path, using a `ResourceFormatSaver`
> that recognizes the resource object. If `path` is empty, **ResourceSaver**
> will try to use `Resource.resource_path`.

The tutorial's simplest example is:

```gdscript
ResourceSaver.save(my_res, "res://my_res.tres")
```

The reference defines eight documented flags (per the class reference):

| Flag | Value | Documented behavior |
| --- | --- | --- |
| `FLAG_NONE` | 0 | No resource saving option. |
| `FLAG_RELATIVE_PATHS` | 1 | Save the resource with a path relative to the scene which uses it. |
| `FLAG_BUNDLE_RESOURCES` | 2 | Bundles external resources. |
| `FLAG_CHANGE_PATH` | 4 | Changes the `Resource.resource_path` of the saved resource to match its new location. |
| `FLAG_OMIT_EDITOR_PROPERTIES` | 8 | Do not save editor-specific metadata (identified by their `__editor` prefix). |
| `FLAG_SAVE_BIG_ENDIAN` | 16 | Save as big endian (see `FileAccess.big_endian`). |
| `FLAG_COMPRESS` | 32 | Compress the resource on save using `FileAccess.COMPRESSION_ZSTD`. Only available for binary resource types. |
| `FLAG_REPLACE_SUBRESOURCE_PATHS` | 64 | Take over the paths of the saved subresources (see `Resource.take_over_path()`). |

Flags are a bitfield, so combine them with addition or bitwise OR. A practical
convention (not a documented rule) for a portable, compact save file:

```gdscript
# FLAG_COMPRESS needs a binary .res file -- .tres is text, and at runtime in
# exported builds user:// is the writable location, not res://.
# ResourceSaver.save() does not auto-create missing subdirectories.
DirAccess.make_dir_recursive_absolute("user://saves")
ResourceSaver.save(my_res, "user://saves/my_res.res", ResourceSaver.FLAG_COMPRESS | ResourceSaver.FLAG_RELATIVE_PATHS)
```

On untrusted `.tres`/`.res` files: the four official pages above do not
document a security caveat for them. A practical convention teams add on top
is to treat third-party resource files like any other untrusted input: load
them only from paths you control, and check the loaded object's type before
using it.

## Sources

- [Using Resources (Godot 4 tutorial)](https://raw.githubusercontent.com/godotengine/godot-docs/master/tutorials/scripting/resources.rst) (accessed 2026-12-17)
- [Resource class reference (Godot 4)](https://raw.githubusercontent.com/godotengine/godot-docs/master/classes/class_resource.rst) (accessed 2026-12-17)
- [ResourceLoader class reference (Godot 4)](https://raw.githubusercontent.com/godotengine/godot-docs/master/classes/class_resourceloader.rst) (accessed 2026-12-17)
- [ResourceSaver class reference (Godot 4)](https://raw.githubusercontent.com/godotengine/godot-docs/master/classes/class_resourcesaver.rst) (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
