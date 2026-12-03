# Farm Processing - Low Poly Workshops & Production Props

Documentation, version 1.0.0

## Contents

1. Overview
2. Requirements
3. Quick start
4. Folder structure
5. Naming
6. What is included
7. Animated stations
8. Demo scenes
9. Using the prefabs
10. Modular pieces
11. Technical details
12. Limitations
13. AI disclosure
14. Support

## 1. Overview

A low poly art pack for farm food-processing workshops: cheese, butter, juice, flour, jam, dried fruit, bread, seed oil, smoked food and honey. It contains production stations, tools, products, furniture, modular workshop pieces, composition prefabs and animated versions of the stations. The pack contains no scripts and needs no setup.

## 2. Requirements

- Unity 6000.3 (made in 6000.3.10f1)
- Universal Render Pipeline (URP) 17.3, set up as the active render pipeline of your project
- Built-in Render Pipeline and HDRP are not supported
- No other Asset Store package is required

## 3. Quick start

1. Create or open a URP project and import the package.
2. Open `Assets/FarmProcessing/Demo/Scenes/Demo_WorkshopCourtyard.unity` and press Play to watch a camera tour of the working stations.
3. Drag any prefab from `Assets/FarmProcessing/Art/Prefabs` into your own scene.

## 4. Folder structure

```
FarmProcessing/
  Art/
    Models/          FBX files, one per item (STA, TOL, PRD, FUR, MOD)
    Prefabs/         item prefabs (STA, TOL, PRD, FUR, MOD), compositions (CMP), animated stations (Animated)
    Materials/       URP Lit materials of the models
    Textures/        256x256 Base Color palette textures
    Animations/      animation clips and Animator Controllers of the stations
  Demo/
    Scenes/          three demo scenes
    Animations/      camera tour clips and controllers of the demo scenes
    Materials/       backdrop materials used only by the demo scenes
  Documentation/     this file
```

## 5. Naming

Item prefabs are named `FMS_Workshop_<CATEGORY>_<NN>`; animated stations are `FMS_Workshop_STA_<NN>_Animated`.

| Code | Category | Count |
|---|---|---|
| STA | Production stations | 12 |
| TOL | Tools | 18 |
| PRD | Processed products | 18 |
| FUR | Furniture | 12 |
| MOD | Modular workshop pieces, plus `MOD_02_Plain` (a plain version of the stone floor) | 12 + 1 |
| CMP | Composition prefabs | 8 |

Total prefabs: 93 (73 item prefabs, 12 animated stations, 8 compositions).

## 6. What is included

Stations (triangles LOD0 / LOD1):

| Prefab | Station | Triangles |
|---|---|---|
| STA_01 | Cheese vat | 2,388 / 1,902 |
| STA_02 | Lever cheese press with hanging weight | 2,904 / 1,612 |
| STA_03 | Butter churn | 1,448 / 1,128 |
| STA_04 | Fruit crusher | 2,240 / 1,452 |
| STA_05 | Basket juice press with centre screw | 3,992 / 2,252 |
| STA_06 | Millstone mill | 1,536 / 1,104 |
| STA_07 | Jam kettle on a brick hearth | 2,252 / 1,964 |
| STA_08 | Drying rack with three trays | 1,740 / 1,252 |
| STA_09 | Bread oven | 2,902 / 2,270 |
| STA_10 | Horizontal auger oil press with flywheel | 3,420 / 1,904 |
| STA_11 | Smoker with door and racks | 2,988 / 1,728 |
| STA_12 | Honey extractor | 2,104 / 1,280 |

- 18 tools and 18 processed products (cheese, butter, curds, pomace, juice, jam, dried fruit, herbs, flour, dough, bread, seed cake, oil, smoked fish and ham, honey and others)
- 12 furniture pieces: tables, shelves, racks, sink, cart, pallet and others
- 12 modular pieces: floors, walls, window and door walls, door, posts, beam, roof panel, partition, shelf
- 8 compositions: `CMP_01_Dairy`, `CMP_02_Juice`, `CMP_03_Grain`, `CMP_04_JamDrying`, `CMP_05_Bakery`, `CMP_06_SeedOil`, `CMP_07_Smokehouse`, `CMP_08_Honey`

## 7. Animated stations

`Art/Prefabs/Animated` holds a prefab variant of each of the 12 stations with an Animator. Drop one into a scene and press Play: its first clip starts by itself and loops. The item prefabs in `Art/Prefabs/STA` have no Animator and stay still.

There are 16 clips in `Art/Animations`, named `FMS_Workshop_STA_<NN>_<State>`:

| Station | State (clip) | Seconds | Loops | What moves |
|---|---|---|---|---|
| STA_01 | Stir | 2.4 | yes | paddle |
| STA_02 | Press | 8 | yes | lever, weight, press plate, cheese (squashed), whey stream (switched on and off) |
| STA_03 | Churn | 1.4 | yes | dasher |
| STA_04 | Crush | 2 | yes | crank and both rollers |
| STA_05 | Press | 7 | yes | screw nut with handle, press plate, fruit mash (squashed), juice (switched on and off) |
| STA_06 | Grind | 3 | yes | upper millstone with hopper and crank |
| STA_07 | Stir | 2 | yes | paddle |
| STA_08 | Trays | 6 | yes | three trays slide out and in |
| STA_09 | DoorCycle | 4.5 | yes | oven door opens and closes |
| STA_09 | DoorOpen | 1 | no | oven door opens |
| STA_09 | DoorClose | 1 | no | oven door closes |
| STA_10 | Press | 6 | yes | screw and flywheel turn, oil stream (switched on and off) |
| STA_11 | SmokerCycle | 8 | yes | the racks slide out one after the other, then the door closes and opens |
| STA_11 | DoorOpen | 1.2 | no | smoker door opens (racks stay in) |
| STA_11 | DoorClose | 1.2 | no | smoker door closes (racks stay in) |
| STA_12 | Extract | 1.6 | yes | crank and basket |

### Playing another clip, for example DoorOpen

The controllers have no parameters; each clip is a state with the name in the table.

- From your own code, on the instance of the animated prefab: `GetComponent<Animator>().Play("DoorOpen");` and later `Play("DoorClose")`. A clip that does not loop holds its last pose.
- Without code: select the controller (`Art/Animations/FMS_Workshop_STA_09_Animated` or `..._STA_11_Animated`), open the Animator window, right-click the state and choose **Set as Layer Default State**. Duplicate the controller first if you want to keep the original.

To stop a station, disable its Animator component or use the item prefab without animation.

## 8. Demo scenes

In `Demo/Scenes`. Each scene has one active camera (`Main Camera`) that plays a looping tour in Play mode.

| Scene | Content | Tour |
|---|---|---|
| `Demo_WorkshopCourtyard` | an assembled workshop with all 12 stations animated | 62.9 s, nine stops |
| `Demo_Compositions` | the 8 composition prefabs side by side | 32 s, one stop per composition |
| `Demo_Catalog` | all item prefabs in grids by category | 25 s, one stop per category |

The cameras named `Cam_...` are still framings and are switched off. To use one, disable `Main Camera` and enable the camera you want.

## 9. Using the prefabs

- Prefab roots are at position 0, rotation 0, scale 1. The front of an item is its local +Z axis.
- Items stand on the ground at y = 0. The hanging items (herb bunch, smoked fish, smoked ham, hook) also have their pivot below them, so raise them to the height of your hook or rail.
- Moving parts of the stations are separate child objects with their own pivots.
- Colliders: 77 Box Colliders on the 73 item prefabs. Most items have one box on the root. The lever cheese press (STA_02) has four on the root. The smoker (STA_11) has two: one on the root for the body and one on a child of its door, which follows the door animation. All other boxes describe the rest pose and do not follow moving parts; pulled-out smoker racks reach outside the body box. Animated stations and compositions contain the colliders of their items.
- LOD: the 12 stations have a LOD Group. LOD0 is used down to 25 % of the screen height, LOD1 down to 1.5 %, below that the object is culled.
- Hanging items on the hook rail (FUR_10): give them the same rotation as the rail stand and raise them above the stand's pivot by 0.85 m (smoked fish and ham) or 1.07 m (hook).
- Materials: URP Lit with one Base Color texture. Most items have their own material. Items with identical palettes share one: `M_FarmProcessing_Workshop` (26 items: many tools, furniture and modular pieces), `M_FarmProcessing_Worktop` (FUR_01, FUR_09, MOD_10) and `M_FarmProcessing_Walls` (MOD_03, MOD_04, MOD_05). To recolour only one of these items, duplicate the material and its texture first.

## 10. Modular pieces

- Walls, floors and the roof panel are made for a 2 m grid. Wall height 2.4 m. The door is a separate piece that fits the arched door wall (opening about 0.96 x 2 m).
- Floor tiles are 0.15 m thick: place items that stand on a floor at y = 0.15.

## 11. Technical details

- 1 Unity unit = 1 metre, Y up.
- 72 unique items; 73 FBX files and 73 item prefabs including the plain floor version.
- Triangles, LOD0, over the 73 item prefabs: 65,544 in total, 28 to 3,992 per item, 898 on average.

| Category | Items | Triangles per item | Total |
|---|---|---|---|
| Stations | 12 | 1,448 - 3,992 | 29,914 |
| Tools | 18 | 164 - 1,996 | 11,824 |
| Products | 18 | 160 - 1,504 | 10,828 |
| Furniture | 12 | 412 - 1,244 | 8,308 |
| Modular pieces | 13 | 28 - 784 | 4,670 |

- LOD1: 19,848 triangles over the 12 stations (about 66 % of their LOD0 total of 29,914; from 56 % to 87 % per station).
- Materials: 44 model materials and 2 demo backdrop materials, all URP Lit.
- Textures: 44 PNG Base Color flat-colour palettes, 256x256, point filtering. No normal, metallic or smoothness maps.
- UV0 only. No rigs, no skinned meshes.
- Animation: 16 station clips, 12 station controllers; 3 camera tour clips and 3 controllers for the demo scenes.
- No scripts and no custom shaders.

## 12. Limitations

This is an art pack. It has no production logic, inventory, recipes, economy, saving, characters or fluid simulation. The liquids in the animations are simple meshes that are switched on and off. Apart from the smoker door, colliders do not follow the moving parts.

## 13. AI disclosure

AI tools used:

- OpenAI image generation (ChatGPT, gpt-image) produced one reference image for each of the 72 items and concept images for the workshop layout and the store page. These images are not part of the package.
- OpenAI Codex wrote and revised Python scripts that build part of the 3D models in Blender.
- Anthropic Claude wrote Blender (Python) and Unity Editor (C#) scripts that build models, prefabs, animation clips and demo scenes, and drafted this documentation.
- No AI image-to-3D or text-to-3D generator was used.

Work on top of the generated images:

- Each item is a separate 3D mesh built by a script at metre scale, with defined pivots and a flat-colour palette texture. The generated images are not used as geometry or textures.
- The cheese press, the juice press and the oil press were rebuilt as three different mechanisms (lever and weight, basket with centre screw, horizontal auger with flywheel). These three no longer follow their generated reference images.
- The smoker door, handle, hinges, rack clearance and colliders were corrected.
- The brace of the modular door, the hanging loops of the smoked fish and ham, the eye of the hook and the rail of the hook stand were corrected so that the door is flat and the items rest on the rail.
- The stations have separate moving parts, 16 animation clips and 12 animated prefabs.
- Their LOD1 meshes are built by scripts without automatic decimation: for four stations the model scripts define separate simplified parts, for the other eight a script removes bevels.
- Item prefabs have URP materials and Box Colliders; the modular pieces, 8 compositions and 3 demo scenes are assembled from them.

## 14. Support

Email: sergvved@gmail.com. Please include your Unity version, render pipeline and the name of the affected prefab.
