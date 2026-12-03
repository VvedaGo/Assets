# Farm Machinery — Asset Store card

Product: Farm Machinery (Full) · Version: 1.0.0 · Updated: 2026-12-03 · Status: ready for independent QA (STORE-18) and
the owner's review. Numbers are checked against `.work/export/FarmMachinery_1.0.0.unitypackage` (7,388,808 bytes, sha256
`79d94b5e6ff57018923ebd8a3927bb67671e0f66e05852ef8ccdf0d30a975778`). A change inside Assets/FarmMachinery means a new
export. Checks of this file: `.work/export/qa/FM_Full*/`, `.work/export/qa/validator_full.txt`.
Fields and rules: REQUIREMENTS.md 7.1–7.3 and section 11.

## Package Title

```text
Farm Machinery - Animated Harvesters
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

<!-- characters incl. spaces: 162 -->

```text
Animated low poly farm machines: tractors, implements, trailers, combine and forage harvesters with detachable headers, baler and grain yard. Playable demos. URP.
```

## Description

```text
Farm Machinery is a set of 26 low poly farm machines built to work together: tractors, implements, trailers, a combine and a forage harvester with detachable headers, a round baler, a hay rake and a grain yard. 25 of the 26 come with ready-made animations.

ANIMATIONS AND SCRIPTS
- Animator variants with clips for every machine with moving parts: wheels and rotors turning, booms, wings and bodies opening, a turnover plough, headers, augers, tailgates and doors.
- Playable variants with plain C# scripts: drive the tractors and harvesters, couple implements and trailers, pick up and drop headers, run their mechanisms. No rigidbody physics.
- Playable demo scenes driven from the keyboard.

MOVING PARTS
Wheels, doors, headers, reels, augers, folding arms, tipping and opening bodies are separate objects with the pivot on their axis. Tractors and harvesters have modelled cab interiors behind transparent glass.

READY FOR YOUR GAME
- Named attach points: header feeder, drawbar, three-point linkage, PTO, unload outlets.
- Colour variants of tractors and harvesters (Red, Green, Blue), pose and load variants, 5 compositions.
- LOD1 on every model, box colliders (several boxes on the larger machines).

LIMITATIONS
No Rigidbody or WheelCollider physics, no skinned rigs, no sound, no crop cutting, grain flow or bale spawning logic. Colliders are boxes. Ground, crops, bales, road, grass and clouds in the demo scenes are demo-only assets. Blender files are not included.

Requires the Universal Render Pipeline.
```

## Technical Details

| Block | Value |
|---|---|
| Unique Assets / Prefabs | 26 unique models (13 Lite + 13 Full). Base and variant prefabs: 43 = 26 + 17 (colour 8, pose 5, load 4). 5 composition prefabs. Playable variants: 37; animated variants: 30 |
| Polygon Count | LOD0 triangles: 892 (Quick Hitch) to 10,564 (Large Tractor) per model, 137,018 for the 26 models (13 Lite: 65,872; 13 Full: 71,146); the loads of the four load variants add 4,004 |
| LODs | LOD Group with LOD0 + LOD1 on all 26 models; LOD1 64,938 triangles in total (loads add 1,436) |
| Textures | 3 PNG Base Color atlases 256 × 256 of flat colour cells (Red, Green, Blue); demo-only textures separately |
| Materials / Shaders | M_FarmMachinery_Red / Green / Blue (URP/Lit) and M_FarmMachinery_Glass (URP/Lit, transparent); demo-only materials and demo shaders separately |
| UVs | UV0 only: every face mapped to one flat colour cell. No lightmap UV2 |
| Rigging / Animations | No skinned rigs. 25 Animator controllers with 49 clips (transform animation) for the item prefabs |
| Colliders | 68 Box Colliders on the 26 base prefabs; larger machines have several boxes. No MeshColliders |
| Scale / Setup | 1 unit = 1 m, Y up, machines face +Z. Root on the ground at the centre of the footprint (grain bin: on its axis). Wheels and moving parts pivot on their axes. Attach points are empty objects |
| Files / Sources | 297 files in Assets/FarmMachinery (Lite 165 + Full 132): 26 FBX, 115 prefabs, 8 scenes, 15 C# scripts, 2 demo shaders. Blender files and build scripts are not included |
| Demo / Scripts | Assemblies FarmMachinery.Runtime (Lite) and FarmMachinery.Full.Runtime (Full). 8 demo scenes: Demo_Playground, Demo_Animations, Demo_FieldWork, Demo_Catalog_Lite, Demo_HarvestPlay, Demo_FullYard, Demo_Harvest, Demo_Catalog |
| Compatibility / Dependencies | Unity 6000.3, URP 17.3. Input System optional (the demos fall back to the Input Manager). Tested by clean import into new URP projects with and without it |
| Package Size | 7.4 MB (7,388,808 bytes) |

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
- Tractors and harvesters with cab interiors and transparent glass; detachable combine headers
- Animator variants with clips for 25 machines; playable variants with C# scripts and playable demo scenes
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
Same series: Farm Market Starter (https://assetstore.unity.com/packages/package/421724), Farm Yard (https://assetstore.unity.com/packages/package/424220), Farm Nature, Farm Processing
```

## AI / Third-party

<!-- STORE-16. Owner wish 2026-12-03: a short general wording. The owner reads and edits Description and this block
     personally before submission. -->

```text
AI tools were used while creating this package: for exploring ideas, reference images, colour matching and inspiration (OpenAI image generation), and as a coding assistant (Anthropic Claude) that wrote the scripts which build the models, prefabs, animations and demo scenes, the runtime C# scripts and the draft store texts. No AI 3D model generator was used. Store images and videos are rendered in Unity from the content of the package; afterwards they were resized and arranged in grids, the product name and tagline were added to the card, the cover and the first two seconds of the first video, LOD labels to the technical image, and the icon was brightened by 6% and given a "3D" corner label.

Third-party content: none in the package.
```

## Media

Files in `Media/final/`, made from the Unity renders in `Media/rework/` by `../Media/layout/build_media_full.py`
(resize, grid layout, product name on Card and Cover, LOD labels on 09, +6 % brightness and the `3D` badge on the icon).

| Video | Upload this file | Content |
|---|---|---|
| 1 (first) | `Media/video/FarmMachinery_Full_video_upload.mp4` (8.4 MB, 59 s) | quick montage, header pick-up, view from the combine cab while driving, 16 animated machines posed only by the shipped clips |
| 2 (optional) | `Media/video/FarmMachinery_Full_mechanisms_upload.mp4` (8.5 MB, 40 s) | playable scenes: harvest, unloading, grain bin, towed machines |

Both 1920×1080, 30 fps, H.264 yuv420p (TV range), silent AAC (STORE-25). The files without `_upload` are the masters for
YouTube; do not upload them to the portal.

| File | Size | Content |
|---|---|---|
| 01_Icon.png / 01_Icon_1024.png | 160×160 / 1024×1024 | Combine with grain header on the dark backdrop of the series, corner badge `3D` (owner decision 2026-12-03, exception from STORE-12) |
| 02_Card.png / 02_Card_1260x840.png | 420×280 / 1260×840 | Combine; product name and tagline ANIMATED LOW POLY |
| 03_Cover.png | 1950×1300 | Harvest scene; product name and tagline ANIMATED LOW POLY |
| 04_Social.png | 1200×630 | Harvest scene, no text |
| 05_Hero.png | 2400×1600 | Harvest and haymaking scene |
| 06_FullCollection.png | 2400×1600 | All 43 base and variant prefabs |
| 07_Closeups.png | 2400×1600 | Four detail renders |
| 08_VariantsAndModules.png | 2400×1600 | Colour variants |
| 09_Technical.png | 2400×1600 | LOD0 and LOD1 wireframes (labelled), colliders: combine, cab tractor, corn header |
| 10_Demo.png | 2400×1600 | Demo_Harvest |
| 11_CategoryDetails.png | 2400×1600 | Harvest machines, headers, grain yard |
| 12_Compositions.png | 2400×1600 | 5 composition prefabs |
| 13_Materials.png | 2400×1600 | 3 atlases and the result on a model |
| 14_PosesAndLoads.png | 2400×1600 | Pose and load variants (replaces the Unity editor screenshot of 7.5) |

## Submission Notes

<!-- STORE-17. "Tested with" refers to the file with the sha256 at the top. -->

```text
Changes since the previous version, following the review of this series (package too simple, generated content):
- All 26 models were rebuilt with far more mechanical detail; tractors and harvesters have cab interiors behind transparent glass.
- Added Animator variants with clips, playable variants with C# scripts and playable demo scenes.
- Added compound colliders and more load variants.
- Store images and videos are Unity renders without feature text or feature badges; the only added text is the product name and tagline (card, cover, start of the video), LOD labels on one image and the "3D" corner label on the icon. The previous AI-generated icon artwork was removed.
- The AI description states what AI tools produced.

The pack is split into Assets/FarmMachinery/Lite (shared with Farm Machinery Lite) and Assets/FarmMachinery/Full.

Tested with Unity 6000.3.10f1 and URP 17.3.0: clean import into a new project with and without the Input System package,
Asset Store Publishing Tools Validator passes.
```

## Notes (not for the portal)

Title is 36 characters (the portal field cut a name longer than about 40, STORE-23). Owner decisions 2026-12-03: the icon
carries the series corner badge `3D` (STORE-26; risk: a remark under §2.7.3); the Description has no LITE VERSION
section.

Owner questions before submission:
1. Which product generated the reference images (ChatGPT, the Codex image tool, an API)? Were other people's images given to it?
2. Did any person edit models, textures or scenes by hand? If so, what exactly (only then may the AI description mention it)?
3. Publisher website (§4.1.a) and your own edit of Description and AI description.
4. Price stays USD 19.99 (decision of 2026-11-25) unless you change it.

Facts and sources: REWORK_FULL.md, .work/export/qa/FM_Full*/check.txt and play.txt, validator_full.txt, .work/FullPlayQA.md,
the notes.md of each model.
The previous version of this card (2026-11-26) is in git history and is historical.
