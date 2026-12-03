# Farm Machinery — Asset Store card

Product: Farm Machinery (Full) · Version: 1.0.0 · Updated: 2026-12-03 · Status: DRAFT after the rework of the 13 Full
models (REWORK_FULL.md). Not ready for the portal: the Lite part of the package is still being reworked (REWORK_LITE.md),
then media re-render, export, clean import, Validator and independent QA (STORE-18). Numbers marked [LITE] depend on it.
Fields and rules: REQUIREMENTS.md 7.1–7.3 and section 11.

## Package Title

```text
Farm Machinery - Animated Low Poly Tractors & Harvesters
```

## Category

```text
3D / Vehicles / Land
```

## Keywords / Tags

```text
low poly, farm, animated, animation, tractor, combine, harvester, trailer, plough, baler, agriculture, machinery, vehicles, stylized, LOD, URP
```

## Summary

<!-- characters incl. spaces: 177 -->

```text
Low poly farm machines with animations: combine and forage harvesters with detachable headers, trailers, baler and grain yard, plus tractors and implements. Playable demos. URP.
```

## Description

```text
Farm Machinery is a set of 26 low poly farm machines built to work together: tractors, implements, trailers, a combine and a forage harvester with detachable headers, a round baler, a hay rake and a grain yard. The harvest machines, headers, trailers and grain yard come with ready-made animations.

ANIMATIONS AND SCRIPTS
- Animator variants of the 12 Full machines with moving parts: a Work loop (rotating parts) and a Cycle loop (mechanisms open and close).
- Playable variants with plain C# scripts: drive the harvesters, pick up and drop headers, tow and unfold trailers and implements. No rigidbody physics.
- Playable demo scenes driven from the keyboard.

MOVING PARTS
Wheels, doors, headers, reels, augers, folding arms, tipping and opening bodies are separate objects with the pivot on their axis. Both harvesters have a modelled cab interior behind transparent glass.

READY FOR YOUR GAME
- Named attach points: header feeder, drawbar, three-point linkage, PTO, unload outlets.
- Colour variants of tractors and harvesters (Red, Green, Blue), pose and load variants, 5 compositions.
- LOD1 on the Full machines, box colliders (several boxes on the larger machines).

LIMITATIONS
No Rigidbody or WheelCollider physics, no skinned rigs, no sound, no crop cutting, grain flow or bale spawning logic. Colliders are boxes. Ground, crops, bales, road, grass and clouds in the demo scenes are demo-only assets. Blender files are not included.

LITE VERSION
Farm Machinery Lite contains the 13 tractor, implement and trailer models of this pack. Requires the Universal Render Pipeline.
```

## Technical Details

| Block | Value |
|---|---|
| Unique Assets / Prefabs | 26 unique models (13 Full + 13 Lite). Base and variant prefabs: 42 = 26 + 16 (colour 8, pose 5, load 3). 5 composition prefabs. Full-only playable variants: 18; animated variants: 17. [LITE] playable and animated variants of the Lite folder |
| Polygon Count | 13 Full models, LOD0 triangles as imported: 1,234 (Windrow) to 10,544 (Forage Harvester), 73,186 in total. [LITE] 13 Lite models and the pack total |
| LODs | LOD Group with LOD0 + LOD1 on all 13 Full models; LOD1 31,286 triangles in total. [LITE] |
| Textures | 3 PNG Base Color atlases 256 × 256 of flat colour cells (Red, Green, Blue); demo-only textures separately |
| Materials / Shaders | M_FarmMachinery_Red / Green / Blue (URP/Lit) and M_FarmMachinery_Glass (URP/Lit, transparent); demo-only materials and two demo shaders separately |
| UVs | UV0 only: every face mapped to one flat colour cell. No lightmap UV2 |
| Rigging / Animations | No skinned rigs. Full: 12 Animator controllers with 23 clips (transform animation). [LITE] |
| Colliders | Box colliders. 9 of the larger Full machines have 2–6 boxes; the others one box. No MeshColliders |
| Scale / Setup | 1 unit = 1 m, Y up, machines face +Z. Root on the ground at the centre of the footprint (grain bin: on its axis). Wheels and moving parts pivot on their axes. Attach points are empty objects |
| Files / Sources | [from the final export]. Blender files and build scripts are not included |
| Demo / Scripts | Full scripts (asmdef FarmMachinery.Full.Runtime): FarmHarvester, FarmHeader, FarmWorkingParts, FarmRams, FarmHarvestDemo; they use the Lite runtime. Full scenes: Demo_HarvestPlay, Demo_FullYard (playable), Demo_Harvest, Demo_Catalog. [LITE] Lite scripts and scenes |
| Compatibility / Dependencies | Unity 6000.3, URP 17.3. Input System optional (the demos fall back to the Input Manager). Clean import of the final package: not done yet |
| Package Size | [from the final export] |

## Price

```text
USD 19.99
```

(Owner decision 2026-11-25; no launch discount.)

## Version / Release Notes

Version: `1.0.0`

```text
1.0.0
- 26 low poly farm machines with separate moving parts and named attach points
- Combine and forage harvester with cab interiors, transparent glass and detachable headers
- Animator variants with Work and Cycle clips; playable variants with C# scripts and playable demo scenes
- Colour, pose and load variants, 5 compositions, LOD1, box colliders
- Unity 6000.3, URP 17.3
```

## Compatibility

```text
Unity 6000.3 (built with 6000.3.10f1). Universal Render Pipeline (URP) 17.3. Built-in Render Pipeline and HDRP are not supported. Scripts are plain C#; the keyboard demos use the Input System when it is installed, otherwise the Input Manager. Performance on specific mobile devices has not been measured.
```

## Dependencies

```text
Required: Universal Render Pipeline (com.unity.render-pipelines.universal) 17.3.
No other Asset Store products are needed. The demo scenes use only assets included in this package (the demo bales are demo-only props, not Farm Market assets).
```

## Support

```text
Support: contact via the publisher profile
Documentation: Assets/FarmMachinery/Full/Documentation/README.txt
Lite version: Farm Machinery Lite - [Asset Store link]
Same series: Farm Market Starter (https://assetstore.unity.com/packages/package/421724), Farm Yard (https://assetstore.unity.com/packages/package/424220), Farm Nature, Farm Processing
```

## AI / Third-party

<!-- STORE-16. Owner wish 2026-12-03: a short general wording. The owner reads and edits Description and this block
     personally before submission. -->

```text
AI tools were used while creating this package: for exploring ideas, reference images, colour matching and inspiration (OpenAI image generation), and as a coding assistant (Anthropic Claude) that wrote the scripts which build the models, prefabs, animations and demo scenes, the runtime C# scripts and the draft store texts. No AI 3D model generator was used. Store images and the video are rendered in Unity from the content of the package.

Third-party content: none in the package.
```

## Media

Files in `Media/final/`, made from the Unity renders in `Media/rework/` by `../Media/layout/build_media_full.py`
(resize, grid layout, product name on Card and Cover; nothing else). Videos (upload before the gallery): first
`Media/rework/FarmMachinery_Full_animations.mp4` (48 s, the 12 animated Full machines posed only by the shipped clips,
Cycle at double speed), second `Media/rework/FarmMachinery_Full_mechanisms.mp4` (40 s, playable scenes). [LITE] Frames with Lite machines show the pilot state: re-render after the Lite merge.

| File | Size | Content |
|---|---|---|
| 01_Icon.png / 01_Icon_1024.png | 160×160 / 1024×1024 | Combine with grain header, Unity render, no text |
| 02_Card.png / 02_Card_1260x840.png | 420×280 / 1260×840 | Combine; product name and tagline ANIMATED LOW POLY |
| 03_Cover.png | 1950×1300 | Harvest scene; product name and tagline ANIMATED LOW POLY |
| 04_Social.png | 1200×630 | Harvest scene, no text |
| 05_Hero.png | 2400×1600 | Harvest and haymaking scene |
| 06_FullCollection.png | 2400×1600 | All 42 base and variant prefabs |
| 07_Closeups.png | 2400×1600 | Four detail renders |
| 08_VariantsAndModules.png | 2400×1600 | Colour variants |
| 09_Technical.png | 2400×1600 | LOD0 and LOD1 wireframes, colliders |
| 10_Demo.png | 2400×1600 | Demo_Harvest |
| 11_CategoryDetails.png | 2400×1600 | Harvest machines, headers, grain yard |
| 12_Compositions.png | 2400×1600 | 5 composition prefabs |
| 13_Materials.png | 2400×1600 | 3 atlases and the result on a model |
| 14_PosesAndLoads.png | 2400×1600 | Pose and load variants (replaces the Unity editor screenshot of 7.5) |

## Submission Notes

<!-- STORE-17. "Tested with" is added only after a clean import of the final file. -->

```text
Changes since the previous version, following the review of this series (package too simple, generated content):
- The 13 Full models were rebuilt with far more mechanical detail; both harvesters have cab interiors behind transparent glass.
- Added Animator variants with clips, playable variants with C# scripts and two playable demo scenes.
- Added compound colliders on the larger machines and a loaded bale trailer variant.
- Store images and the video are Unity renders without descriptive text; the previous AI-generated icon artwork was removed.
- The AI description states what AI tools produced.

The pack is split into Assets/FarmMachinery/Lite (shared with Farm Machinery Lite) and Assets/FarmMachinery/Full.
```

## Notes (not for the portal)

Title is 56 characters: check the portal limit before submission (shorter: "Farm Machinery - Animated Low Poly Vehicles").

Owner questions before submission:
1. Which product generated the reference images (ChatGPT, the Codex image tool, an API)? Were other people's images given to it?
2. Did any person edit models, textures or scenes by hand? If so, what exactly (only then may the AI description mention it)?
3. Publisher website (§4.1.a) and your own edit of Description and AI description.
4. Price stays USD 19.99 (decision of 2026-11-25) unless you change it.

Facts and sources: REWORK_FULL.md, .work/ImportCheck_FarmMachinery.md, .work/FullPlayQA.md, the notes.md of each model.
The previous version of this card (2026-11-26) is in git history and is historical.
