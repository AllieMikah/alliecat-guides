---
title: "Unreal Engine 5 Save Games: USaveGame, Sync vs Async Save/Load, Slots and UserIndex"
date: "2026-12-18"
lane: "04"
slug: "ue5-savegame-serialization-async-save-load-slots-guide"
author: "AllieCat Productions"
description: "Unreal Engine 5 save games explained: USaveGame objects, sync vs async SaveGameToSlot and LoadGameFromSlot, slot names, UserIndex and failure modes."
tags: ["unreal-engine", "ue5", "savegame", "serialization", "blueprint", "cpp"]
draft: false
categories: ["Game Optimization"]
review_passes: 3
---

# Unreal Engine 5 Save Games: USaveGame, Sync vs Async Save/Load, Slots and UserIndex

Unreal Engine's saving and loading system revolves around one or more custom `SaveGame` classes that you create to meet your game's specific needs, holding all of the information that must survive across multiple play sessions. The system supports multiple saved game files and different SaveGame classes per file, which is useful for separating globally-unlocked features from playthrough-specific game data. Everything below comes from the official Epic documentation, accessed 2026-12-18.

## Quick Copy-Paste Summary

| Task | Call | Key fact |
|---|---|---|
| Create a save object | `CreateSaveGameObject` | returns a new `UMySaveGame` instance |
| Save immediately (sync) | `SaveGameToSlot` | returns bool; fine for small formats or paused/menu saves |
| Save in background (async) | `AsyncSaveGameToSlot` | recommended; delegate reports success |
| Load immediately (sync) | `LoadGameFromSlot` | returns base `USaveGame`; cast it back |
| Load in background (async) | `AsyncLoadGameFromSlot` | requires a callback delegate |
| Binary round-trip | `SaveGameToMemory` / `LoadDataFromSlot` | synchronous only |

## Creating a SaveGame Object

The `USaveGame` class sets up an object that can be used as a target for the saving and loading functions declared in `Kismet/GameplayStatics.h`. You can create a new class based on `USaveGame` using the C++ Class Wizard. In the official example the new class is called `UMySaveGame`. Add these lines to your game module's header file, after any other `#include` directives:

```cpp
#include "MySaveGame.h"
#include "Kismet/GameplayStatics.h"
```

In the header file for your SaveGame object, declare any variables you want the SaveGame to store. These are the fields that get serialized:

```cpp
UPROPERTY(VisibleAnywhere, Category = Basic)
FString PlayerName;
```

`PlayerName` is one example field; the serialization path writes out the SaveGame class's non-transient `UPROPERTY` properties, and the fetched guide notes the `SaveGame` property flag itself is not checked.

You can also declare variables that store default values for the `SaveSlotName` and the `UserIndex`, so each class that saves to this SaveGame object does not have to independently set them. This step is optional. If the default values are not changed, there will be one save slot that gets overwritten. The example sets them in the constructor:

```cpp
UMySaveGame::UMySaveGame()
{
    SaveSlotName = TEXT("TestSaveSlot");
    UserIndex = 0;
}
```

Generally, the SaveGame object's source file does not need any particular code to function, unless your save system has additional functionality you want to set up there.

## Saving A Game

First, call `CreateSaveGameObject` (from the `UGameplayStatics` library) to get a new `UMySaveGame` object. Once you have the object, populate it with the data you want to save. Finally, call `SaveGameToSlot` or `AsyncSaveGameToSlot` to write the data out to your device.

### Asynchronous Saving

`AsyncSaveGameToSlot` is the recommended method for saving the game. Running asynchronously prevents a sudden framerate hitch, making it less noticeable to players and avoiding a possible certification issue on some platforms. When the save process is complete, the delegate (of type `FAsyncSaveGameToSlotDelegate`) is called with the slot name, the user index, and a `bool` indicating success or failure. The delegate function is a void function that takes `const FString& SlotName`, `const int32 UserIndex`, and `bool bSuccess`:

```cpp
if (UMySaveGame* SaveGameInstance = Cast<UMySaveGame>(UGameplayStatics::CreateSaveGameObject(UMySaveGame::StaticClass())))
{
    FAsyncSaveGameToSlotDelegate SavedDelegate;
    SavedDelegate.BindUObject(SomeUObjectPointer, &USomeUObjectClass::SaveGameDelegateFunction);
    SaveGameInstance->PlayerName = TEXT("PlayerOne");
    UGameplayStatics::AsyncSaveGameToSlot(SaveGameInstance, SlotNameString, UserIndexInt32, SavedDelegate);
}
```

### Synchronous Saving

`SaveGameToSlot` is sufficient for small SaveGame formats, and for saving the game while paused or in a menu. It simply saves the game immediately and returns a `bool` indicating success or failure. For larger amounts of data, or for auto-saving while the player is still actively interacting with the game world, `AsyncSaveGameToSlot` is the better choice:

```cpp
if (UMySaveGame* SaveGameInstance = Cast<UMySaveGame>(UGameplayStatics::CreateSaveGameObject(UMySaveGame::StaticClass())))
{
    SaveGameInstance->PlayerName = TEXT("PlayerOne");
    if (UGameplayStatics::SaveGameToSlot(SaveGameInstance, SlotNameString, UserIndexInt32))
    {
        // Save succeeded.
    }
}
```

### Binary Saving

You can transfer a SaveGame object to memory with the `SaveGameToMemory` function. This function only offers synchronous operation, but is faster than saving to a drive. The caller provides a reference to a buffer (a `TArray<uint8>&`) where the data will be stored. On success, the function returns true:

```cpp
TArray<uint8> OutSaveData;
if (UGameplayStatics::SaveGameToMemory(SaveGameObject, OutSaveData))
{
    // OutSaveData now contains a binary representation of the SaveGame object.
}
```

You can also save binary data directly to a file, similar to `SaveGameToSlot`, by calling `SaveDataToSlot` with the buffer (a `const TArray<uint8>&`) and the slot name and user ID information. As with `SaveGameToMemory`, this function only offers synchronous operation and returns a `bool`:

```cpp
if (UGameplayStatics::SaveDataToSlot(InSaveData, SlotNameString, UserIndexInt32))
{
    // InSaveData has been written to the save file defined by the slot name and user ID.
}
```

On development platforms, saved game files use the `.sav` extension and appear in the project's `Saved\SaveGames` folder. On other platforms, particularly consoles, this varies to accommodate the specific file system.

## Loading A Game

To load a saved game, you must provide the save slot name and user ID that you used when you saved it. If the SaveGame you specified exists, the Engine will populate your SaveGame object with the data it contains and return it as a base `USaveGame` object. You can then cast that object back to your custom SaveGame class and access the data. Depending on what kind of data your SaveGame type contains, you may want to keep a copy of it, or simply use the data and discard the object.

As with saving, you can load synchronously or asynchronously. For a large amount of data, or if you wish to use a loading screen or animation during load time, the asynchronous method is recommended. For small amounts of data that load quickly, a synchronous method exists.

### Asynchronous Loading

When loading asynchronously with `AsyncLoadGameFromSlot`, you must provide a callback delegate in order to receive the data that the system loads. The delegate function takes `const FString& SlotName`, `const int32 UserIndex`, and `USaveGame* LoadedGameData`:

```cpp
FAsyncLoadGameFromSlotDelegate LoadedDelegate;
LoadedDelegate.BindUObject(SomeUObjectPointer, &USomeUObjectClass::LoadGameDelegateFunction);
UGameplayStatics::AsyncLoadGameFromSlot(SlotName, 0, LoadedDelegate);
```

### Synchronous Loading

The `LoadGameFromSlot` function will create and return a `USaveGame` object if it succeeds:

```cpp
if (UMySaveGame* LoadedGame = Cast<UMySaveGame>(UGameplayStatics::LoadGameFromSlot(SlotName, 0)))
{
    // The operation was successful, so LoadedGame now contains the data we saved earlier.
    UE_LOG(LogTemp, Warning, TEXT("LOADED: %s"), *LoadedGame->PlayerName);
}
```

### Binary Loading

You can load SaveGame data from a file in raw, binary form with `LoadDataFromSlot`. This function is very similar to `LoadGameFromSlot`, except that it does not create a SaveGame object. Only synchronous operation is available:

```cpp
TArray<uint8> OutSaveData;
if (UGameplayStatics::LoadDataFromSlot(OutSaveData, SlotNameString, UserIndexInt32))
{
    // OutSaveData now contains a binary representation of the SaveGame object.
}
```

You can also convert this binary data to a SaveGame object by calling `LoadGameFromMemory`. This is a synchronous call, and returns a new `USaveGame` object upon success, or a null pointer on failure:

```cpp
if (UMySaveGame* SaveGameInstance = Cast<UMySaveGame>(UGameplayStatics::LoadGameFromMemory(InSaveData)))
{
    // The operation succeeded, and SaveGameInstance was able to cast to the type we expected.
}
```

## Blueprint Nodes

The same save/load API is exposed through the `UGameplayStatics` library as Blueprint nodes. The node labels below are the standard Blueprint display-name conventions for these functions -- they are not verbatim strings from the fetched guide, and the mapping is not one-to-one:

```text
Blueprint node (UGameplayStatics)    | C++ function
Create Save Game Object              | CreateSaveGameObject
Save Game to Slot                    | SaveGameToSlot
Async Save Game to Slot              | AsyncSaveGameToSlot
Load Game from Slot                  | LoadGameFromSlot
Async Load Game from Slot            | AsyncLoadGameFromSlot
```

The raw `TArray<uint8>` binary serialization path is C++-side: `SaveGameToMemory`, `SaveDataToSlot`, `LoadDataFromSlot` and `LoadGameFromMemory` work on raw byte buffers, and in the fetched UGameplayStatics API reference the binary functions list no `BlueprintCallable` specifier, unlike `CreateSaveGameObject`, `SaveGameToSlot` and `LoadGameFromSlot`.

## Slot Names and UserIndex

Slot identity is the pair `SaveSlotName` (an `FString`) plus `UserIndex` (an `int32`). You must provide the same slot name and user ID when loading that you used when saving. Setting defaults in the SaveGame constructor means every class saving through that object shares them; if the defaults are not changed, everything lands in one save slot that gets overwritten. The official examples use `SaveSlotName = TEXT("TestSaveSlot")` and `UserIndex = 0`.

## Common Failure Modes

- Forgetting to cast: `LoadGameFromSlot` returns a base `USaveGame`; without `Cast<UMySaveGame>` you cannot access your custom fields.
- Slot mismatch: loading with a different slot name or user index than the save used silently targets a different (or nonexistent) save.
- Unchanged constructor defaults: everything overwrites the single default slot.
- Sync save with large data during active play: causes a framerate hitch; async is the recommended fix.
- Async load without a delegate: `AsyncLoadGameFromSlot` requires the callback delegate or the loaded data has nowhere to go.
- `LoadGameFromMemory` failure: returns a null pointer on failure, so always check the cast before using the object.

## Sources

- [Saving and Loading Your Game in Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/saving-and-loading-your-game-in-unreal-engine) -- accessed 2026-12-18

*Published by AllieCat Productions (online digital publishing & tools).*
