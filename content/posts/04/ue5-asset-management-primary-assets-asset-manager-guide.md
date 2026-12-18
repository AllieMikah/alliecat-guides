---
title: "Unreal Engine 5 Asset Management Guide: Primary Assets, Asset Manager, Bundles and Chunks"
date: "2026-12-17"
lane: "04"
slug: "ue5-asset-management-primary-assets-asset-manager-guide"
author: "AllieCat Productions"
description: "UE5 Asset Management guide: Primary vs Secondary Assets, Asset Manager settings, Asset Bundles, async load and unload, cook rules, and chunk IDs."
tags: ["ue5", "asset-management", "asset-manager", "primary-assets", "cooking", "chunking"]
draft: false
categories: ["Game Optimization"]
review_passes: 3
---

# Unreal Engine 5 Asset Management Guide: Primary Assets, Asset Manager, Bundles and Chunks

Unreal Engine handles asset loading and unloading automatically, but when you need precise control over when and how assets are discovered, loaded, and audited, the Asset Manager is the tool for the job. This guide walks through the whole system using the official Epic documentation (Unreal Engine 5.9 Documentation for the core system, Unreal Engine 5.5 Documentation for cooking and chunking): primary versus secondary assets, the Asset Manager and its settings, Asset Bundles, async loading, and how cook rules and chunk IDs turn your project into distributable .pak files.

## Primary and Secondary Assets

The asset management system splits everything into two types. From the official docs: "The Asset management system in Unreal Engine breaks all Assets into two types, Primary Assets and Secondary Assets." Primary Assets are the ones the Asset Manager can manipulate directly: "Primary Assets can be manipulated directly by the Asset Manager from their Primary Asset ID, which is obtained by calling the function GetPrimaryAssetId."

Secondary Assets work the other way around: "Secondary Assets are not handled directly by the Asset Manager, but instead are loaded automatically by the Engine in response to being referenced or used by Primary Assets." Note the default split: "By default, only UWorld Assets (levels) are Primary, all other Assets are Secondary."

To make any other asset primary, its class must override GetPrimaryAssetId: "In order to make a Secondary Asset into a Primary Asset, the GetPrimaryAssetId function for its class must be overridden to return a valid FPrimaryAssetId structure." The identity is two-part: "A Primary Asset ID has two parts, a unique Primary Asset Type that identifies a group of Assets, and the name of that specific Primary Asset, which defaults to the Asset's name as it appears in the Content Browser."

The easiest base class is UPrimaryDataAsset. "The easiest way for a programmer to create a class that can be used in this way is to inherit from the UDataAsset child class, UPrimaryDataAsset, which has built-in functionality for loading and saving Asset Bundle data." Because it inherits from UPrimaryDataAsset, the class gets a working GetPrimaryAssetId using the asset's short name and native class: "For example, a UMyGameZoneTheme saved under the name "Forest" would have a Primary Asset ID of "MyGameZoneTheme:Forest"."

## Blueprint Classes and Data Assets

The Asset Manager handles two flavors of primary asset, and the difference matters in code:

- Blueprint Class Assets: create a Blueprint class descended from a class that overrides GetPrimaryAssetId (Primary Data Asset or any of its children, or an Actor subclass that overrides it). Access them with functions like GetPrimaryAssetObjectClass, or Blueprint functions that include the word "Class" in their names. For data you never instantiate, "you can store your data in a Data-Only Blueprint that inherits from UPrimaryDataAsset."
- Non-Blueprint Assets: created as Data Assets (instances of a class, not classes themselves). They are "simpler to access in code, and are more memory-efficient." Access them with GetPrimaryAssetObject or the Blueprint functions without "Class" in their name. Because these are instances, "you cannot inherit classes or other Assets from them."

Inheritance chains stack by name. The docs walk through a C++ base class UMyShape extending UPrimaryDataAsset, then a Blueprint subclass BP_MyRectangle, then a Blueprint child BP_MySquare: "With the default settings, the PrimaryAssetId of the last class you created would be MyShape:BP_MySquare."

## Asset Manager and Streamable Managers

"The Asset Manager is a unique, global object that exists in the Editor and packaged games. It can be overridden and customized for any project and provides a framework for managing Assets that can divide content into chunks that make sense in the context of your project, without losing the advantages of Unreal Engine's loose package architecture."

"The base Asset Manager class that is included in the Engine provides basic management functionality, but can be extended to suit project-specific needs." Inside it sits the piece that does the actual async work: "A Streamable Manager structure, contained within the Asset Manager, performs the actual work of asynchronously loading objects, as well as keeping objects in memory via the use of Streamable Handles until they are no longer needed and can be unloaded." Unlike the singleton Asset Manager, multiple Streamable Managers exist in different parts of the Engine for different use cases.

## Asset Bundles

"An Asset Bundle is a named list of specific Assets associated with a Primary Asset." The tag-based way to create one: "Asset Bundles are created by tagging the UPROPERTY section of a TSoftObjectPtr or FStringAssetReference member of a UObject with the "AssetBundles" meta tag."

```cpp
/** Mesh */
UPROPERTY(EditDefaultsOnly, BlueprintReadOnly, Category = Display, AssetRegistrySearchable, meta = (AssetBundles = "TestBundle"))
TSoftObjectPtr<UStaticMesh> MeshPtr;
```

When the UObject is saved, that mesh lands in the bundle named TestBundle. The runtime way: "a programmer will need to write code that fills in an FAssetBundleData structure and then passes that structure to the Asset Manager. You can do this by either by overriding the UpdateAssetBundleData function, or calling AddDynamicAsset with the Primary Asset ID you want to associate with the Secondary Assets in the bundle." (The double "by" is verbatim from the docs.)

## Registering and Loading Primary Assets from Disk

First, tell the engine about your custom Asset Manager class, if you have one. "You only need to override the default Asset Manager class, UAssetManager, if your project requires special functionality." The override lives in DefaultEngine.ini:

```ini
[/Script/Engine.Engine]
AssetManagerClassName=/Script/Module.UClassName
```

Where Module is your project module name and UClassName is the class you want. For the docs' example project:

```ini
AssetManagerClassName=/Script/FortniteGame.FortAssetManager
```

Then register the primary assets. You can do this in the editor or in code. The editor path is Project Settings, and the docs point to one specific place: "Configuring with Project Settings (under the Game / Asset Manager section) looks like this:" That screen exposes seven documented settings:

| Setting | What it does |
| --- | --- |
| Primary Asset Types to Scan | "Lists the types of Primary Assets to discover and register, as well as where to look for them and what to do with them." |
| Directories to Exclude | "Directories that will explicitly not be scanned for Primary Assets. This is useful for excluding test Assets." |
| Primary Asset Rules | "Lists the specific Rules Overrides, which dictate how Assets are handled." |
| Only Cook Production Assets | "Assets designated as DevelopmentCook will cause errors during the cook process if this is checked. Good for ensuring that final, shipping builds are free of test Assets." |
| Primary Asset ID Redirects | "When the Asset Manager looks up data about a Primary Asset whose ID appears in this list, the ID will be substituted for the alternate ID provided." |
| Primary Asset Type Redirects | "When the Asset Manager looks up data about a Primary Asset, the type name provided in this list will be used instead of its native type." |
| Primary Asset Name Redirects | "When the Asset Manager looks up data about a Primary Asset, the Asset name provided in this list will be used instead of its native name." |

The code path: "If you want to register Primary Assets directly in code, override the StartInitialLoading function in your Asset Manager class and call ScanPathsForPrimaryAssets from there." The docs add one practical note: "In this case, we recommend that you put all Primary Assets of the same type in a single subfolder. This will make discovery and registration faster."

Loading and unloading are symmetric. From the docs: "Load the Asset. Use the Asset Manager functions LoadPrimaryAssets, LoadPrimaryAsset, and LoadPrimaryAssetsWithType to begin loading Primary Assets at the appropriate time. Unload Assets later with UnloadPrimaryAssets, UnloadPrimaryAsset, and UnloadPrimaryAssetsWithType." When you call these, "you can specify a list of Asset Bundles. Loading this way will cause the Asset Manager to load the Secondary Assets that those Asset Bundles reference." The UAssetManager API page also lists ChangeBundleStateForPrimaryAssets alongside the load and unload family, for changing bundle state on primary assets at runtime.

## Registering and Loading Dynamically-Created Primary Assets

Runtime-registered bundles use two functions. "ExtractSoftObjectPaths examines all UPROPERTY members of the UScriptStruct it is given, and identifies Asset references, which are then stored in an array of Asset names. This array can be used when creating an Asset Bundle." Its four documented parameters:

| Parameter | Purpose |
| --- | --- |
| Struct | "UStruct to search for Asset references." |
| StructValue | "A void pointer to the struct." |
| FoundAssetReferences | "Array used to return Asset references found in the struct." |
| PropertiesToSkip | "Array of property names to exclusive from the return array." |

The second function digs deeper: "RecursivelyExpandBundleData will find all references to Primary Assets and recursively expands to find all of their Asset Bundle dependencies." The docs' example builds and loads assets from downloaded data:

```cpp
// Construct the name from the theater ID
UMyGameAssetManager& AssetManager = UMyGameAssetManager::Get();
FPrimaryAssetId WorldMapAssetId = FPrimaryAssetId(UMyGameAssetManager::WorldMapInfoType, FName(*WorldMapData.UniqueId));

TArray<FSoftObjectPath> AssetReferences;
AssetManager.ExtractSoftObjectPaths(FMyGameWorldMapData::StaticStruct(), &WorldMapData, AssetReferences);

FAssetBundleData GameDataBundles;
GameDataBundles.AddBundleAssets(UMyGameAssetManager::LoadStateMenu, AssetReferences);
```

## Cooking and Chunking

Cooking turns your chunk layout into distributable files. From the 5.5 docs: "A chunk is a numbered collection of assets recognized by the engine's asset management system, and when a project cooks, each chunk generates a .pak file which you can then distribute through a content delivery system."

"Primary asset rules are used to determine which primary assets have management authority over which secondary assets, as well as how to handle assets during the cooking process. These rules are defined by the FPrimaryAssetRules structure, and are used by the Asset Manager to determine how to handle Assets at cook time." The enum behind the cook behavior is EPrimaryAssetCookRule.

Chunk assignment works like this: "By defining a rule and giving it a Chunk ID, all primary assets that fall under that rule are divided into a chunk with that ID number. Any secondary assets that those primary assets have authority over will be chunked alongside it." And the fallback: "Any asset not given a specific chunk ID or given a negative chunk ID will be packaged as part of chunk 0, which is the "default" chunk that is distributed with your game's base data."

There are three ways to define rules. "You can define primary asset rules in the Asset Manager, edit them directly in your *Game.ini file, or you can use Primary Asset Labels in the Content Browser."

The editor way is again Project Settings: "You can manually edit primary asset rules for your project by opening your Project Settings and navigating to Game > Asset Manager." There, "Primary Asset Types to Scan designates the asset types that you want the asset manager to recognize as primary assets. The primary asset rules list lets you designate the Priority and Chunk ID of individual primary assets."

The config way uses Rules Overrides in DefaultGame.ini. The docs' ShooterGame three-chunk setup:

```ini
[/Script/Engine.AssetManagerSettings]
+PrimaryAssetRules=(PrimaryAssetId="Map:/Game/Maps/Sanctuary",Rules=(Priority=-1,ChunkId=1,CookRule=Unknown))
+PrimaryAssetRules=(PrimaryAssetId="Map:/Game/Maps/Highrise",Rules=(Priority=-1,ChunkId=2,CookRule=Unknown))
+PrimaryAssetRules=(PrimaryAssetId="Map:/Game/Maps/ShooterEntry",Rules=(Priority=-1,ChunkId=0,CookRule=AlwaysCook))
```

Note: `Unknown` and `AlwaysCook` are the two `EPrimaryAssetCookRule` values shown in Epic's ShooterGame example above -- they are not the complete `EPrimaryAssetCookRule` enumerator list; the full list lives on the EPrimaryAssetCookRule API page that the cooking docs link to. One more doc quirk: Epic's snippet spells the Highrise line's key `Prority=-1` (a typo in the docs), corrected to `Priority` above.

Two details worth keeping: "The priority value of -1 sets priority to the default value, which is 1," and the last entry governing chunk 0 "ensures that anything referenced by the map that loads when the game first starts up will be in chunk 0, which is also the default chunk."

The label way batches the work. "Primary Asset Labels include both a Chunk ID and Priority, just like Primary Asset Rules in the Asset Manager. However, you can apply those rules to multiple assets at a time in a Primary Asset Label." To create one, right-click in the Content Browser, choose Miscellaneous > Data Asset, and select PrimaryAssetLabel. You can fill the Explicit Assets field with specific assets or an Asset Collection, or check Label Assets in My Directory to affect every asset in that folder.

Packaging then writes one .pak per chunk: "You can locate them in your project's Saved/StagedBuilds/[PlatformName]/[ProjectName]/Content/Paks folder." The files are platform-specific: "they are not interchangeable between platforms."

## Auditing Chunks: the Asset Audit Window

To inspect what landed where: "To open the Asset Audit Window, open the Windows dropdown menu, expand Developer Tools, and choose Asset Audit." It opens blank; clicking Add Chunks fills it with a summary of every chunk in the project. Right-click a chunk for either view:

- Size Map: "provides a visual representation of the type and size of each asset contained within a chunk," with nested boxes showing parent-child reference relationships. It also supports memory-usage mode in the editor: "In-editor memory size can be substantially different from a shipped product's disk space usage for the same group of assets."
- Reference Viewer: "generates a graph which represents inter-asset references as a network of connections between the assets themselves." Right-clicking a node and selecting Re-Center Graph (or double-clicking it) re-centers the view on that asset's references, which helps you "discover and remove unnecessary asset references, or adjust your chunking strategy to better fit your project's needs."

## Quick Checklist

A practical ordering that follows the documented system (practical convention, not a documented rule):

1. Subclass UPrimaryDataAsset for each type of content you want to address by Primary Asset ID.
2. Set AssetManagerClassName in DefaultEngine.ini only if you need a custom Asset Manager class.
3. Configure Primary Asset Types to Scan under Project Settings > Game > Asset Manager.
4. Tag secondary-asset members with the AssetBundles meta tag, or register bundles at runtime via UpdateAssetBundleData / AddDynamicAsset.
5. Load with LoadPrimaryAssets / LoadPrimaryAsset / LoadPrimaryAssetsWithType and unload with the matching Unload functions at the right moments.
6. Assign Priority and ChunkId through rules overrides, Primary Asset Labels, or both.
7. Cook, then verify the .pak layout with the Asset Audit Window before shipping.

## Sources

- [Asset Management in Unreal Engine -- Unreal Engine 5.9 Documentation](https://dev.epicgames.com/documentation/en-us/unreal-engine/asset-management-in-unreal-engine) (accessed 2026-12-17)
- [Cooking Content and Creating Chunks in Unreal Engine -- Unreal Engine 5.5 Documentation](https://dev.epicgames.com/documentation/unreal-engine/cooking-content-and-creating-chunks-in-unreal-engine?application_version=5.5) (accessed 2026-12-17)
- [UAssetManager -- Unreal Engine API documentation](https://dev.epicgames.com/documentation/unreal-engine/API/Runtime/Engine/Engine/UAssetManager?application_version=5.5) (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
