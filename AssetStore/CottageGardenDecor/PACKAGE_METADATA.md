# Cottage Garden Decor — Asset Store card

Product: Cottage Garden Decor (one paid product, no Lite) · Version: 1.0.0 · Updated: 2026-12-04 · Status: checked — STORE rework; final 1.0.0 export, clean import, Play Mode and Validator passed in independent QA 2026-12-04 (`.work/pipeline/CottageGardenDecor/release_check_v2.md`); waiting for the owner's answers to «Owner questions» and the owner's personal edit of Description and AI description
Fields and rules: REQUIREMENTS.md 7.1–7.3 and 11–12 (STORE-15…23). Final texts go into the labelled blocks only; notes, options, TODO and
`[ПРОВЕРИТЬ]` go into the blocks marked «not for the portal».

Sources of numbers (pack state on disk 2026-12-04, confirmed on the final export `.work/release/CottageGardenDecor_1.0.0.unitypackage` by QA, `release_check_v2.md`): `.work/ImportReport_CottageGardenDecor.txt` (written by
the pack builder; triangles and colliders counted by the STORE-22 rule — enabled renderers in the active hierarchy only), files under
`Assets/CottageGardenDecor/` (166 files: 60 FBX, 60 + 3 + 6 prefabs, 3 clips + 3 controllers in Art (+ the camera-tour clip and controller in Demo), 2 materials, 2 textures, 3 scenes, demo assets, 2 docs),
`.work/pipeline/CottageGardenDecor/rework_unity_report.md` (colliders, animated variants, camera tour, Play Mode checks),
`planning/CottageGardenDecor/reviews/store_rework.md` (model fixes), `AssetStore/CottageGardenDecor/Media/raw_v2/MANIFEST.md` (media v2, video).
Content = all rows of `planning/CottageGardenDecor/CATALOG.md` (sizes = «Фактические размеры после сборки»).

## Package Title
<!-- characters: 38 (STORE-23: ≤ 40) -->

```text
Cottage Garden Decor - Arches & Gazebo
```

## Category

```text
3D / Props / Exterior
```

## Keywords / Tags

```text
low poly, garden, cottage, cottagecore, gazebo, pergola, arch, roses, fountain, topiary, flower bed, garden furniture, modular, stylized, URP
```

## Summary
<!-- characters incl. spaces: 194 -->

```text
Low poly cottage garden: 42 models in 60 prefabs - arches, gazebo, pergola, fountains, flower beds, roses, topiaries, furniture, modular wall and pond. Colliders, LOD1, 3 animated variants. URP.
```

## Description

<!-- The owner reads and edits this block personally before submission (STORE-16). -->

```text
Cottage Garden Decor is a set of stylized low poly garden models for building front gardens, parks, village greens and backyards: rose arches, a hexagonal gazebo, a pergola with wisteria, fountains, flower beds, roses, topiaries and garden furniture.

It is the last pack of our Farm series and uses the same style, palette and scale (1 unit = 1 m) as Farm Market, Farm Yard, Farm Nature, Farm Processing, Farm Machinery and Farm Animals. None of its models repeat those packs. It works on its own.

KEY FEATURES
- 42 models in 60 prefabs (42 base + 18 colour and mesh variants), 3 animated prefab variants and 6 composition prefabs
- Colliders on 48 prefabs: 160 Box and Capsule colliders shaped to the model (the openings of the arches and the gazebo entrance stay free, flower beds have colliders on the kerbs only). Plants and the pond water tile have no colliders
- 3 animated prefab variants with Animator Controllers: a garden gate that opens and closes, a garden swing and a swaying hanging basket. The base prefabs have no Animator
- LOD1 on 9 prefabs (gazebo, pergola, pergola bay, arbor bench, tiered fountain, swing and the 3 planted flower beds)
- 5 modular systems on fixed grids: lattice screen (2 m), low stone wall with pillars (2 m), brick edging with a 90° curve (1 m), raised pond with edges, corners and water tiles (1 m), pergola with extension bay (3 m)
- Climbing roses, rose garland, wisteria and ivy are separate models; the arches and the arbor bench have empty Plant_L, Plant_R and Plant_Top points for placing them
- 2 colour atlases 256 x 256 and 2 URP/Lit materials for all models
- 3 demo scenes; the garden scene has an animated camera tour

WHAT'S INCLUDED
- Structures (7): wooden arch, wrought iron arch, arbor bench, pergola 3 x 3 m, pergola extension bay 3 m, hexagonal gazebo, obelisk
- Modular pieces (9): lattice panel 2 m, lattice post, low stone wall 2 m, wall pillar, brick edging 1 m, brick edging curve 90°, pond edge 1 m, pond corner, pond water tile 1 x 1 m
- Flower beds (3): straight 2 x 1 m, corner 2 x 2 m, round 2 m - each empty and planted
- Water (3): tiered fountain, wall fountain, birdbath
- Ornaments (5): sundial, garden gnome, stone urn, insect hotel, shepherd's hook with hanging basket
- Furniture (5): garden swing, hammock, bistro table, bistro chair, deck chair
- Plants (6): rose bush, climbing rose, rose garland, ivy patch, wisteria drape, hollyhock
- Topiary (4): ball standard, cone, spiral, three-ball tiered
- 18 variants (11 colour, 7 mesh): white arch, white arch with gate, white obelisk, 3 planted flower beds, blue-hat gnome, planted urn, hook with bird feeder, white bistro table and chair, blue deck chair, pink and white rose bush, pink climbing rose, pink rose garland, white hollyhock, rose standard topiary
- 3 animated variants: gate (FMS_Garden_Gate_OpenClose, 4 s loop), swing (FMS_Garden_Swing_SeatSwing, 2.4 s loop), hanging basket (FMS_Garden_Shepherd_Hook_BasketSway, 3 s loop)
- 6 compositions: Rose Arch Entrance, Pergola Terrace, Gazebo Retreat, Fountain Parterre, Walled Pond Corner, Wildlife Lawn
- 3 demo scenes: Demo_CottageGarden (all six compositions in one garden, animated gate, swing and basket, 24 s camera tour), Demo_Compositions (each composition and the modular systems on their own plinths), Demo_Catalog (all 60 prefabs with ID labels)

LIMITATIONS
This is an art pack: there are no scripts and no rigs. The animations are transform clips on separate prefab variants. Water is opaque geometry without a water shader or simulation; plants are static meshes without wind. The island, lawn, path, sky and clouds in the demo scenes are demo-only assets and are not counted as models.

Requires only the Universal Render Pipeline.
```

## Technical Details

| Block | Value |
|---|---|
| Unique Assets / Prefabs | 42 unique models. 60 FBX files and 60 single-item prefabs = 42 base models + 18 variants (11 colour: same mesh, faces mapped to other atlas cells; 7 mesh: added geometry — gate, planted flowers, feeder, roses). 3 animated prefab variants (`Art/Prefabs/Animated`: `FMS_Garden_Arch_Wood_Gate_Animated`, `FMS_Garden_Swing_Animated`, `FMS_Garden_Shepherd_Hook_Animated`) of existing prefabs, no new meshes. 6 composition prefabs (`FMS_Garden_Comp_RoseArchEntrance` 13 prefab instances, `_PergolaTerrace` 17, `_GazeboRetreat` 14, `_FountainParterre` 33, `_WalledPondCorner` 33, `_WildlifeLawn` 15) built only from pack prefabs, no new meshes. 69 product prefabs in total. A unique asset = one catalogue model; variants, animated variants and compositions are counted separately |
| Polygon Count | Triangles, LOD0, counted in Unity on the imported meshes (enabled renderers only), each prefab once; compositions are not counted again. 42 base models: min 36 (lattice post, pond water tile), max 2,722 (wrought iron arch), average 648, total 27,226. All 60 single prefabs incl. variants: total 47,678, average 795, largest variant 1,988 (pink / white rose bush). By category, base models: Structures 7 — 236…2,722 (7,940); Modular 9 — 36…464 (1,524); Flower beds 3 — 236…300 (786; planted variants 1,456…1,798); Water 3 — 336…1,482 (2,246); Ornaments 5 — 348…892 (2,862); Furniture 5 — 384…1,096 (3,844); Plants 6 — 498…1,988 (6,698); Topiary 4 — 158…672 (1,326). Animated variants use the meshes of their base prefabs (1,264 / 580 / 600) |
| LODs | LOD Group with LOD0 + LOD1 on 9 prefabs (LOD0 / LOD1 triangles): gazebo 2,314 / 1,122, pergola 332 / 156, pergola bay 248 / 120, arbor bench 1,276 / 1,044, tiered fountain 1,482 / 1,050, swing 580 / 436, planted beds straight 1,456 / 976, corner 1,798 / 1,080, round 1,794 / 1,030. LOD1 = 47–82 % of LOD0, 7,014 triangles in total; the swing's animated variant has the same LOD Group. LOD1 parts are separate simplified meshes (`<Part>_Low1`) built together with LOD0, not decimated copies. Transitions: LOD0 down to 25 % screen height, LOD1 down to 1.5 %, culled below. No LOD on the other 51 prefabs |
| Textures | 2 PNG Base Color atlases, 256 × 256, RGB, no alpha: `FMS_Garden_AtlasA` (structures, furniture, stone, metal, water) and `FMS_Garden_AtlasF` (plants, flower beds, topiary, urn, shepherd's hook). Each is a 4 × 4 grid of flat colour cells. Import: Point filter, no mipmaps, uncompressed, sRGB. No Normal, Metallic, AO or other maps. Demo-only texture under Demo / Scripts |
| Materials / Shaders | 2 materials (`FMS_Garden_AtlasA`, `FMS_Garden_AtlasF`), shader Universal Render Pipeline/Lit, opaque, smoothness 0.15, metallic 0, GPU instancing on. Each model uses one of the two. Demo-only materials under Demo / Scripts |
| UVs | One UV channel (UV0) per mesh: every face is mapped to one flat colour cell of its atlas (no unwrap, no texture detail). No lightmap UV2 (Generate Lightmap UVs off) |
| Rigging / Animations | No rigs, no skinning. 3 transform animation clips, each with its own Animator Controller on a separate prefab variant (Apply Root Motion off; base prefabs have no Animator): `FMS_Garden_Gate_OpenClose` — `Gate_Leaf` 0° → 85° → 0° about its hinge, 4.0 s loop; `FMS_Garden_Swing_SeatSwing` — `Seat` ±18° about the top beam, 2.4 s loop; `FMS_Garden_Shepherd_Hook_BasketSway` — `Hanging` basket ±6° roll and ±2.5° pitch, 3.0 s loop. The same parts are separate pivoted objects in the base prefabs. Demo-only: camera tour clip `FMS_Garden_Demo_CameraTour` (24 s loop) |
| Colliders | 160 colliders (155 BoxCollider, 5 CapsuleCollider) on 48 of the 60 single prefabs, no MeshColliders. Shaped to the model: separate boxes for posts, frames, beams, kerbs, rails and roofs; the arch openings (1.20 m wide) and the gazebo entrance stay free (on the arch with gate the closed gate leaf has its own collider, which moves with the gate); flower beds have colliders on the kerbs only; topiaries have a thin capsule on the stem. Moving parts carry their own colliders (`Gate_Leaf`, `Seat`, `Hanging`) and move with the animation. No colliders on the 11 plant prefabs and the pond water tile (by design). Compositions use the colliders of their nested prefabs |
| Scale / Setup | 1 unit = 1 m, Y up. Root pivot on the ground (Y = 0) at the base centre, root position 0, rotation 0, scale 1. Grid pieces: lattice panel + post and stone wall + pillar on a 2 m grid, brick edging and pond on a 1 m grid, pergola bay at pergola + 1.5 m, then every 3.0 m; flower beds fill whole 1 m cells. Deliberate exceptions: lattice panel frame starts 0.05 m above its pivot (the posts carry it); pond water slab top at 0.38 m with the pivot on the ground; wisteria pivot on its top face (hangs under a beam, e.g. the pergola beam at 2.24 m); pond edge pivot at the middle of its inner face, pond corner and curved edging pivots at the grid corner / circle centre. Empty attach points `Plant_L`, `Plant_R`, `Plant_Top` on the wooden, white, gated and iron arches and the arbor bench. Naming `FMS_Garden_<Name>`, variants `FMS_Garden_<Name>_<Variant>`, animated variants `FMS_Garden_<Name>_Animated`, compositions `FMS_Garden_Comp_<Name>` (origin at the front centre, root identity). Real sizes, e.g. gazebo 3.58 × 3.58 × 4.00 m, tiered fountain 2.40 × 2.40 × 2.42 m, garden gnome 0.24 × 0.23 × 0.45 m |
| Files / Sources | `Assets/CottageGardenDecor/Art`: 60 FBX (Models/<category>), 60 prefabs (Prefabs/<category>), 3 animated variants + 3 clips + 3 controllers (Prefabs/Animated), 6 composition prefabs (Prefabs/CMP), 2 materials, 2 PNG textures. `Assets/CottageGardenDecor/Demo`: demo scenes and demo-only assets. `Assets/CottageGardenDecor/Documentation`: README.txt, Changelog.txt. All files are inside `Assets/CottageGardenDecor`; no scripts. Blender files, Blender build scripts and the Unity editor build tools are not included |
| Demo / Scripts | 3 demo scenes in `Demo/Scenes`, each with one Main Camera: Demo_CottageGarden (six compositions and free-standing items in one garden on a floating island; the gate, swing and hanging basket are the animated variants; the Main Camera plays a 24 s looping camera tour through an Animator, no script), Demo_Compositions (the 6 compositions and the 5 modular systems on island plinths in two rows), Demo_Catalog (all 60 prefabs in rows by category with ID labels as TextMesh in the built-in font). No scripts in the package; the scenes use a URP Volume for post-processing. Demo-only assets (not counted above): 3 FBX (island, path, clouds), 7 prefabs (island, path, 5 clouds), 6 materials, 1 texture 256 × 256, 2 shaders (gradient sky, clouds), 1 Volume profile (`FMS_Garden_Look`), 1 camera tour clip + controller |
| Compatibility / Dependencies | Unity 6000.3, Universal Render Pipeline 17.3 (made and tested with Unity 6000.3.10f1 and URP 17.3.0: clean import into a new empty URP project, Play Mode checked). Built-in Render Pipeline and HDRP are not supported. No other packages required; no Input System dependency |
| Package Size | 2.6 MB (2,584,801 bytes, `.unitypackage` 1.0.0) |

## Price

```text
USD 12.99
```

(Decision 2026-11-26, delegated by the owner to the pipeline; no launch discount. Reasoning in Notes.)

## Version / Release Notes

Version: `1.0.0`

```text
1.0.0 - First release.
- 42 low poly cottage garden models: 7 structures, 9 modular pieces, 3 flower beds, 3 water features, 5 ornaments, 5 furniture pieces, 6 plants, 4 topiaries
- 60 prefabs (42 models + 18 colour and mesh variants), 3 animated variants and 6 compositions
- 160 Box and Capsule colliders on 48 prefabs
- 3 animation clips with Animator Controllers: gate open / close, swing, hanging basket sway
- LOD1 on 9 prefabs; 2 atlases 256 x 256, 2 URP/Lit materials
- 5 modular systems on 1 m / 2 m / 3 m grids, plant attach points on arches
- 3 demo scenes: Demo_CottageGarden (with camera tour), Demo_Compositions, Demo_Catalog
- Unity 6000.3, URP 17.3
```

## Compatibility

```text
Unity 6000.3 and Universal Render Pipeline (URP) 17.3. Tested with Unity 6000.3.10f1 and URP 17.3.0. Built-in Render Pipeline and HDRP are not supported. The package contains no code, so there are no platform-specific requirements; performance on specific mobile devices has not been measured.
```

## Dependencies

```text
Required: Universal Render Pipeline (com.unity.render-pipelines.universal) 17.3.
No other Asset Store products are needed. The demo scenes use only assets included in this package.
```

## Support

```text
Support: contact via the publisher profile
Documentation: Assets/CottageGardenDecor/Documentation/README.txt
Same series: Farm Market, Farm Yard, Farm Nature, Farm Processing, Farm Machinery, Farm Animals
```

## AI / Third-party

<!-- STORE-16. Portal field "AI description": English, plain words, no marketing, no human-effort words. Only facts with
     evidence; unknowns go to "Owner questions" below. The owner edits Description and this block personally. -->

```text
AI tools used and what they produced:
- Sol 6.2 image generator (the image tool of the Codex app): reference images - one kept image for each of the 42 models and 11 scene layout images. They were used only as visual references for shapes, proportions and colours. They are not included in the package and are not used as store images.
- Claude (Anthropic): wrote the catalogue, the text prompts for the image generator, the Blender Python scripts that build every model and its LOD1, and the Unity editor scripts that build the prefabs, colliders, animation clips, compositions, demo scenes, the store renders and the video frames. It also reviewed render sheets of the models and scenes against the references.
- Codex (OpenAI): wrote the Python layout script that adds the title text to the card and cover images and the triangle labels to the technical image.
- No AI 3D generator was used. The package contains no images, textures or audio made by an AI generator, and no code.

What was done beyond the generated content:
- All 42 models and their 18 variants (60 FBX meshes) were built from geometric primitives by the Blender scripts (procedural modelling) to real-world sizes and to the 1 m / 2 m / 3 m grids of the modular pieces. The reference images were not converted into meshes.
- LOD1 for 9 prefabs was built by the same scripts as separate simplified parts.
- Every model was rendered from front, back, sides and top; defects found on these renders were fixed in the scripts and the models were rebuilt.
- The two colour atlases (256 x 256, 16 flat colours each) were written by script.
- In Unity, editor scripts added 160 colliders, 3 animation clips with Animator Controllers, 6 compositions, 3 demo scenes and the camera tour animation.

Store images and video: rendered in Unity 6000.3 (URP) from the pack prefabs and demo scenes by editor scripts; no generated images are used. After rendering, only the title text on the card and cover images and the triangle labels on the technical image were added by script (font Montserrat, SIL Open Font License). The video frames were encoded with ffmpeg; no text in the video.
Third-party content: none in the package.
```

Evidence (not for the portal):
- Sol 6.2 = the Codex built-in image tool — owner decision 2026-11-25, `planning/CottageGardenDecor/PIPELINE_STATE.md` «Настройки» («Генератор превью») and journal 2026-11-25; still to be confirmed by the owner as the product name to state (Owner question 1).
- 42 model references: `planning/CottageGardenDecor/references/*.png` (42 files); per-ID generation tables «Generations (filled by Codex)» with `Sol 6.2 built-in` in `planning/CottageGardenDecor/prompts/*.preview.md`; generation counters in the PIPELINE_STATE journal (Э6 portions: 14 / 13 / 11 / 15).
- 11 scene layout references (27 generations): `planning/CottageGardenDecor/scenes/*.png` + `*.md` («Prompt (Codex, Sol 6.2)»), PIPELINE_STATE journal entry Э9.
- Prompts and catalogue written by Claude: roles «Автор промптов», «Планировщик каталога» in `AGENT_PIPELINE.md` §2; `planning/CottageGardenDecor/prompts/*.md`, `CATALOG.md`.
- Models built procedurally by scripts, no AI 3D generator: `.work/models/CottageGardenDecor/*/build.py` (32 build scripts, tracked in git); `Tools/README.md` («No AI 3D generators were available; models are procedural»); role «Строитель моделей» (Claude Opus, Blender MCP) in `AGENT_PIPELINE.md`.
- LOD1 authored in the same scripts: header comments «LOD1 … is AUTHORED here … Do NOT run Tools/blender/make_lod1.py» in the build.py of STR-04/05, STR-06, STR-03, FUR-01, WTR-01, FLB-01, FLB-02/03; review `planning/CottageGardenDecor/reviews/store_rework.md` R1–R4.
- Five-side renders and fixes: `.work/pipeline/CottageGardenDecor/audit/rework/views/*.png`, `planning/CottageGardenDecor/reviews/store_audit.md`, `store_rework.md`, `models_1…4.md`.
- Atlases by script: `Tools/blender/pack_common.py` `atlas_image()` (4 × 4 cells × 64 px from a palette); `Assets/CottageGardenDecor/Art/Textures/FMS_Garden_Atlas{A,F}.png` 256 × 256 RGB.
- Unity editor scripts (colliders, animated variants, tour, scenes): `Assets/Editor/CottageGardenDecor/*.cs` (`CottageGardenDecorColliders.cs`, `…Animated.cs`, `…DemoTour.cs`, `…PrefabBuilder.cs`, `…SceneFinalize.cs`); `.work/pipeline/CottageGardenDecor/rework_unity_report.md`; role «Сборщик Unity» (Claude) in `AGENT_PIPELINE.md`.
- Store images and video rendered in Unity: `AssetStore/CottageGardenDecor/Media/raw_v2/MANIFEST.md` (scene, camera, processing per file; capture code `Assets/Editor/CottageGardenDecor/CottageGardenDecorMedia.cs`, `CottageGardenDecorVideo.cs`); `.work/pipeline/CottageGardenDecor/renders_v2_report.md`; `planning/CottageGardenDecor/reviews/renders_v2.md`.
- Layout by Codex: `AssetStore/CottageGardenDecor/Media/layout/build_media.py`, brief `.work/pipeline/CottageGardenDecor/specs/spec_R9_layout.md` (role codex-image); font `Media/layout/fonts/` + `FONTS.md` (Montserrat 9.000, SIL OFL 1.1).
- Git: the pack commits (`642b902`, `c50478a`, `f051c50`, `5eeb0c3`, `0ebfcae`) carry no AI co-author trailer, so the AI share is documented by the pipeline files above, not by commit trailers.
- No human edits of models, textures or scenes are recorded in the repository — not stated in the text; Owner question 2.

Third-party files and licences: none in the package. Store images only: font Montserrat 9.000, SIL Open Font License 1.1
(`AssetStore/CottageGardenDecor/Media/layout/fonts/`, `Media/layout/FONTS.md`, source Google Fonts).

## Media

<!-- STORE-12…14: Unity renders only; text only on Card/Cover (title, tagline); screenshots carry none except LOD labels. -->

Media v2 (STORE rework): all frames rendered in Unity from the pack prefabs (`Media/raw_v2/MANIFEST.md`), layout by
`Media/layout/build_media.py` (Codex, brief `specs/spec_R9_layout.md`, self-check `Media/layout/CHECKS.md`). Text only on Card and Cover:
title `COTTAGE GARDEN DECOR` + tagline `LOW POLY COTTAGE GARDEN` (dark plate `#20242A`, accent `#C8473B`, Montserrat); no counts, no badges
(`3D` removed), no logo. Icon and Social: no text. Gallery: no text except the two triangle labels on 16_Technical. Final files: `Media/final/`
(18 PNG RGB incl. the 1024 icon and 1260×840 card masters); gallery files numbered 05–16 in upload order.

| File | Size | Purpose | Plate text (exact) | Source render (raw_v2) | Status |
|---|---|---|---|---|---|
| 01_Icon (+ 01_Icon_1024) | 160×160 (+1024×1024) | Store icon: rose arch with gate, climbing roses, garland, rose bushes on a small island | — | IconSource.png (crop) | final ✅ (CHECKS.md; 160 and 60 px checked) |
| 02_Card (+ 02_Card_1260x840) | 420×280 (+1260×840) | Card: rose arch entrance | Title `COTTAGE GARDEN DECOR` · tagline `LOW POLY COTTAGE GARDEN` | Card.png | final ✅ |
| 03_Cover | 1950×1300 | Cover: whole garden from the north-west, gazebo in front | Title `COTTAGE GARDEN DECOR` · tagline `LOW POLY COTTAGE GARDEN` | Cover.png | final ✅ |
| 04_Social | 1200×630 | Social preview: whole garden centred | — | Social.png | final ✅ |
| 05_Hero | 2400×1600 | Whole demo garden from the south | — | 05_Hero.png | final ✅ |
| 06_DetailsA | 2400×1600 | Rose arch entrance: gate arch, roses, garland, planted beds, gnome | — | 06_DetailsA.png | final ✅ (background gazebo spire tip cut by the top edge — CHECKS.md) |
| 07_Closeups | 2400×1600 | 2 × 2 collage: swing, topiaries + urn, insect hotel + birdbath, iron arch + pond | — | 08_Closeup_*.png (4) | final ✅ |
| 08_DetailsB | 2400×1600 | Gazebo retreat beside the fountain parterre | — | 07_DetailsB.png | final ✅ (minor: arch in front of the gazebo steps) |
| 09_Compositions | 2400×1600 | 3 × 2 grid of the six compositions | — | 12_Compositions_1…6_*.png | final ✅ |
| 10_Demo | 2400×1600 | Demo garden from the east | — | 10_Demo.png | final ✅ |
| 11_Modules | 2400×1600 | 5 modular systems assembled | — | 13_Modules.png | final ✅ |
| 12_VariantsA | 2400×1600 | Arches, obelisk, beds empty / planted, bistro set, deck chair variants | — | 11a_Variants.png | final ✅ |
| 13_VariantsB | 2400×1600 | Rose, hollyhock, topiary, urn, hook and gnome variants | — | 11b_Variants.png | final ✅ |
| 14_CatalogA | 2400×1600 | Structures, water, furniture, beds — 18 base models | — | 14a_Catalog.png | final ✅ |
| 15_CatalogB | 2400×1600 | Plants, topiary, ornaments, modules — 24 base models | — | 14b_Catalog.png | final ✅ |
| 16_Technical | 2400×1600 | Gazebo LOD0 / LOD1 with wireframe | `LOD0 · 2,314 tris` · `LOD1 · 1,122 tris` (numbers = ImportReport) | 09_Technical.png | final ✅ |
| Video | 1920×1080, 30 fps, 45 s | First in gallery: 5 s montage (gate, swing, basket), demo camera tour, close-ups of the 3 animations | no text | video/CottageGardenDecor_trailer_portal.mp4 (8,805,368 bytes, H.264 yuv420p TV range, silent AAC, +faststart — STORE-25); master `CottageGardenDecor_trailer.mp4` 90.4 MB | ✅ (renders_v2 pass 2) |

Gallery upload order (STORE-14: distinctive details first, catalogues last): Video → 05_Hero → 06_DetailsA → 07_Closeups → 08_DetailsB →
09_Compositions → 10_Demo → 11_Modules → 12_VariantsA → 13_VariantsB → 14_CatalogA → 15_CatalogB → 16_Technical.
Main images: 01_Icon, 02_Card, 03_Cover, 04_Social.

## Submission Notes

```text
First submission. Before submitting we reworked the package against the reasons other packs of our series were rejected for ("too simple", "generated content"):
- Content beyond static meshes: 160 Box and Capsule colliders on 48 prefabs shaped to the models (free openings, kerb-only beds), 3 animated prefab variants with clips and Animator Controllers (gate, swing, hanging basket), LOD1 on 9 prefabs built as separate simplified meshes, 5 modular grid systems, 6 composition prefabs, a demo garden with an animated camera tour.
- Model quality: every model was checked from front, back, sides and top; fixes include the fountain water arcs, closed gaps in the flower bed kerbs, different planting for the three planted beds, fuller rose bushes and garland, gate fittings on both faces, and distinct pond edge and corner pieces.
- Transparency: the AI description lists each AI tool and what it produced. Reference images came from an image generator; all 42 models and their 18 variants (60 FBX meshes) were built procedurally by Blender scripts (no AI 3D generator); all store images and the video are Unity renders of the package content, with text only on the card and cover.
Art-only package: no scripts. Animations play through Animator Controllers on the *_Animated prefab variants; base prefabs have no Animator. The plants and the pond water tile have no colliders by design. The island, path, clouds and plinths in Demo/ exist only for the demo scenes. Three prefabs have deliberate pivots off the base: the lattice panel (frame starts 0.05 m up, carried by the posts), the pond water tile (slab at 0.34-0.38 m, pivot on the ground) and the wisteria drape (pivot on the top face, hangs under a beam).
```

## Release check (not for the portal)

| Item | Value |
|---|---|
| Final `.unitypackage` size / sha256 | `.work/release/CottageGardenDecor_1.0.0.unitypackage`, exported 2026-12-04 19:45 from the authoring Editor with `AssetDatabase.ExportPackage(new[]{"Assets/CottageGardenDecor"}, …, ExportPackageOptions.Recurse)` only. **2,584,801 bytes**; sha256 `154949bc2e2a0ff879640f8bd8082ed8e96bde97d542159f52cb73ebb6db5d8d` (`.work/release/CottageGardenDecor_1.0.0.sha256`). 201 entries (166 files + 35 folders), **0 entries outside `Assets/CottageGardenDecor`**, 0 `.cs`/`.dll`; file list = disk (`CottageGardenDecor_1.0.0_files.txt`, `qa/package_listing.txt`) |
| Clean import (project, date) | 2026-12-04: new empty project `CGD_QA_2026-12-04` (Unity 6000.3.10f1, template `com.unity.template.urp-blank`, URP 17.3.0), opened in a normal (non-batch) Editor, `AssetDatabase.ImportPackage` of that exact file: 166 files; Console from the pack 0 errors / 0 warnings (7 template errors existed before the import: URP `Host type is not matching…`, VisualScripting `DirectoryNotFoundException`); compile errors 0; missing scripts 0; pink / unsupported materials 0; 76 prefabs load (60 + 3 animated + 6 CMP + 7 demo); 160 colliders on 48 prefabs; 9 LODGroups; 3 scenes: 0 missing scripts / prefabs / references, exactly 1 enabled Main Camera each. Report `.work/pipeline/CottageGardenDecor/release_check_v2.md` |
| Play Mode | Not batchmode, Demo_CottageGarden, 2026-12-04: camera tour runs (camera moves along the path, t = 0…22.7 s), `Gate_Leaf` 0° → 85° → 82.8° → 35.6°, `Seat` 0.9° → −17.8° → 17.6°, `Hanging` roll/pitch change at every sample; 0 errors / 0 warnings from the pack. Game-view captures `.work/release/qa/play_A.png`, `play_B.png` looked at: no pink, post-processing on, nothing missing |
| Asset Store Validator (version, pass/warn/fail) | Asset Store Publishing Tools **12.0.6** in the QA project, category 3D, path `Assets/CottageGardenDecor`, type UnityPackage: **37 tests — 37 Pass, 0 Warning, 0 Fail**, RanToCompletion, no compilation errors. Full list `.work/release/qa/Validator_full.txt`. Note: «Check Colliders» only looks at static prefabs; the collider count above is our own measurement |
| Descriptions verified against this file by | QA session 2026-12-04 (independent; did not write this card or build the pack). Numbers of Title, Summary, Description, Technical Details, Release Notes, Compatibility, AI description, Submission notes, README.txt and Changelog.txt match the measured file; text mismatches (Media table file names, «60 models» wording) are listed in `release_check_v2.md` §4 |

## Owner questions (not for the portal)

1. **Image generator name.** The card states «Sol 6.2 image generator (the image tool of the Codex app)» (your decision 2026-11-25). Is that the product name to state, or should it read differently (e.g. the exact Codex / OpenAI image model name)?
2. **Input images for the generator.** Were any images not made by us (photos, Synty or competitor pictures) given to the image generator? What the repository shows: the Э9 brief for the scene references (`.work/pipeline/CottageGardenDecor/specs/spec_e9_scenes.md`) pointed Codex to renders of our own earlier packs (`.work/pipeline/CottageGardenDecor/series_media/`: Farm Nature, Farm Machinery, Farm Processing) as style samples; whether they were attached to the generator is not recorded. The Synty pictures (`.work/pipeline/CottageGardenDecor/synty_ref/`, Docs/references) were used by agents for style comparison of our Unity renders; no record shows them going to the generator. If our own pack renders were attached, add to the AI description: «Scene layout references were generated with renders of our earlier packs as style examples.»
3. **Human work.** Did a person check or edit any models, textures or scenes, and what exactly? The AI description currently says nothing about human edits; add them only if they happened.
4. **AI tools outside the repository.** Any other AI tools used (upscalers, other generators, chat assistants for texts)?
5. **Publisher website** (Submission Guidelines §4.1.a) — URL of a working publisher site.
6. **Public e-mail** for support — the card uses «contact via the publisher profile»; is a public e-mail required or wanted?
7. **Personal edit.** Please read and edit the Description and the AI description yourself before submission (STORE-16: purely AI-written descriptions may be rejected).
8. **Title** `Cottage Garden Decor - Arches & Gazebo` (38 characters, STORE-23 limit ~40) — keep, or another wording?

## Notes (not for the portal)

**Решения (действуют):**
1. **Title:** `Cottage Garden Decor - Arches & Gazebo` — 38 симв. (STORE-23: портал обрезал названия длиннее ~40; прежнее «… - Arches, Gazebo & Pergola», 47, отменено). «low poly» — в тегах и Summary.
2. **Цена:** **USD 12.99**, без стартовой скидки (2026-11-26). Обоснование: якорь серии — Farm Nature $9.99 и Farm Market $9.99 при большем числе предметов; спрос в Э3 не подтверждён (у 13 из 15 страниц конкурентов «not enough ratings», NO-GO отменён владельцем); но у пака 42 модели + 18 вариантов + 3 анимированных варианта + 6 композиций (5 модульных систем) — самое большое содержимое среди садовых конкурентов Э3 (Low Poly Garden & Backyard Kit $6, Low-poly garden $12.50, Flowers Pack $18.49, Low Poly Style Fountains $22.90, Stylized Garden Asset Pack $30). Цена ниже Farm Animals ($14.99) и Machinery ($19.99). Цена нигде не публиковалась.
3. **Support:** «contact via the publisher profile», как в Farm Machinery; e-mail в карточке нет (вопрос 6).
4. **Ссылки на серию:** только названия паков, без ID и ссылок.
5. **Медиа:** по STORE-12 и брифу Codex spec_R9 — текст только на Card/Cover (название + tagline), бейджа `3D` нет (STORE-26: только по решению владельца; решения нет), подписи и плашки галереи сняты.
6. **Не отклонён:** пак ещё не отправлялся; Submission Notes описывают доработку перед первой подачей по причинам отказа серии (REQUIREMENTS §11–12).

**Сверка цифр (диск 2026-12-04; совпали с финальным файлом по проверке QA, `release_check_v2.md`):** ImportReport: 60 префабов, LOD0 47 678 (min 36 Lattice_Post, max 2 722 Arch_Iron), LOD1 7 014 (9 LODGroup), коллайдеров 160 (155 Box + 5 Capsule, пересчитано по таблице коллайдеров), без коллайдеров 12 (11 PLT + Pond_Water), Animator 0; анимированные 3: LOD0 2 444, LOD1 436; все 63 предметных префаба LOD0 50 122 / LOD1 7 450. 42 базовые модели: сумма 27 226 (пересчитано по строкам ImportReport: базовые = без суффиксов вариантов), среднее 648; 60: среднее 795. CMP: составы прежние (13 / 17 / 14 / 33 / 33 / 15), коллайдеры через вложенные префабы 72 / 43 / 21 / 17 / 38 / 32. Изменились против карточки v1: tris (Bed_Corner 252→300, Bed_Straight 204→236, Pond_Edge 76→112, Pond_Edge_Corner 80→76, Insect_Hotel 888→892, Rose_Bush 1996→1988, Rose_Climbing_Top 1064→1040, Fountain_Tiered 1258→1482, Urn_Planted 1296→1300, planted beds Straight 1456 / Corner 2024→1798 / Round 1766→1794), все LOD1, коллайдеры 0→160, анимации 0→3, размеры MOD-08 (h 0,53), ORN-04 (h 0,865), PLT-01 (1,01×0,77×1,09), PLT-03 (1,56×0,55×0,51). Файлов в паке 166 (было 155): + 3 анимированных префаба, 6 файлов анимации, 2 файла тура. Скриптов `.cs` в паке 0. Текстуры 3 × 256×256 RGB (2 арт + 1 демо).

**Порция 7 (финальный экспорт, независимая проверка) — выполнена 2026-12-04** (`.work/pipeline/CottageGardenDecor/release_check_v2.md`): экспорт 2 584 801 байт (sha256 в таблице Release check), чистый импорт, Play Mode, Validator 37/37 Pass, сверка чисел — см. таблицу Release check. Замечания QA M1–M4 к тексту карточки исправлены (имена финальных медиа и порядок галереи, «42 models and their 18 variants (60 FBX meshes)» в AI description и Submission Notes, строки статуса и источников, длина Description 3 735). README.txt и Changelog.txt не менялись после экспорта.

**Исторические документы (STORE-15):** пометка добавлена в `.work/pipeline/CottageGardenDecor/release_check.md` и `planning/CottageGardenDecor/reviews/media_1.md`. `AssetStore/CottageGardenDecor/Media/layout/CHECKS.md` — актуальная проверка медиа v2 (Codex закончил, 18 финалов), не исторический.

**Прочее:**
- **Category:** `3D / Props / Exterior` — там же конкуренты Э3; альтернатива `3D / Environments`. Сверить со списком категорий портала.
- **Лимиты:** Title 38, Summary 194, Description 3 735 (замер QA; рабочий диапазон 10–200), тегов 15 — сверить с формой портала.
- **Не упомянуто для покупателя:** перерасход tris STR-02 (2 722 при бюджете 1 400, в пределах допуска ×2 для кованых деталей).
- **Известные особенности моделей (store_rework):** нижние 8 струй фонтана — прямые (🟡, опционально); тонкая щель в стыке бортиков клумб только сверху вплотную (🟡); STR-01_Gate без LOD1 — в тексте не обещается.
