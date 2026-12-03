# STA-10 Horizontal seed-oil screw press - FMS_Workshop_STA_10

Redesign 2026-12-03: the vertical screw press with a small basket looked like STA-02 / STA-05. The new model is a horizontal
hand-cranked expeller and deliberately no longer follows `planning/FarmProcessing/references/STA-10.png`.

## Feature list
- Heavy bench with splayed legs, stretchers, shelf; bearing pedestal and two barrel saddles.
- Press chamber along X: feed housing with flanges, open slotted cage (8 bars + ring) showing the helical screw, tapered die.
- Large wooden seed hopper with iron rim and heaped seeds.
- Large red four-spoke flywheel with a crank grip on the screw shaft.
- Oil output: drip pan under the cage, spout, stream into a funnel on a glass bottle full of oil (on the ground).
- Cake output: cake pushed out of the die, sloped chute with three cake discs, a stack of cakes on the ground.

## NOT modelled
Individual seeds inside the chamber, bolts on every flange, text, collider.

## Size
1.206 x 0.823 x 1.322 m. Previous 1.013 x 0.840 x 1.400 (+19 % X, -2 % depth). Catalogue 1.0 x 0.8 x 1.4.

## Parts / pivots (Blender coords)
_Frame (0,0,0) | _Chamber (0,0,0.54; housing, cage, die, pan, spout) | _Screw (0,0,0.80; shaft, core, flight) |
_Wheel (-0.468,0,0.80; flywheel + crank grip) | _Seeds (-0.1945,0,1.135) | _Cakes (0.255,0,0.80) | _Bottle (0.015,-0.378,0) |
_Stream (0.015,-0.138,0.568). Removed: _Plate.

## Motion (checked 360 deg in 15 deg steps, 24 poses, no unintended intersections)
_Screw and _Wheel turn together about the X axis through (y 0, z 0.80). Right-hand flight: NEGATIVE rotation about Blender +X
conveys towards the die (+X).

## Result
Tris LOD0 3420 (budget 1800-3500) / LOD1 1904. LOD0: 0 non-manifold / loose / degenerate, 0 coplanar overlaps, all components
connected to the ground. Re-import PASS.

## LOD1 (authored in the build script)
Section "authored LOD1" of `build_oil_press.py`: one simplified mesh per part, same pivot, built from the same dimensions - chamfers,
rivets and inner steps removed, colour borders kept on polygon edges. Tris 1904 (56 % of 3420): Frame 348, Chamber 440, Screw 228, Wheel 264, Seeds 124, Cakes 224, Bottle 244, Stream 32.
Checked like LOD0 (topology, coplanar faces, connectivity, the same motion poses). `lod_manifest.json` records the counts.
**Do not run `Tools/blender/make_lod1.py` on this asset** - it would overwrite the authored LOD1 with plain decimation.

## Pipeline (headless, idempotent; paths are derived from the script location)
1. `blender --background --factory-startup --python <this folder>/build_oil_press.py` - LOD0 + LOD1 build, checks, motion checks, then FBX,
   `.fbm` texture, library `.blend` (LOD1 hidden) and preview, written to a staging folder and swapped into `art/` atomically.
   Any failed check aborts before export. `-- check` renders a draft to %TEMP% only.
2. `... --python _common/qa_verify.py` - clean-scene re-import check of all three presses
   (report: `AssetStore/FarmProcessing/QA/Models/reimport_report.txt`).
3. QA views/sheets: `_common/qa_render.py -- <art> <tmp>/after`, `_common/qa_lod_render.py -- <art> <tmp>/lodcrops`,
   `python -I _common/qa_sheets.py <tmp> <repo>` (`<tmp>/before` is rendered from the pre-redesign blends, see git history).
Shared code: `_common/station_kit.py` (shapes, build, connectivity, motion), `_common/station_render.py`, `Tools/blender/pack_common.py`.

## Material class
Flat palette: own atlas T_FarmProcessing_STA10_BaseColor.png (256 px, 4x4 solid cells, UVs at cell centres), one material M_FarmProcessing_STA10.
Cells 0-12 = shared pack layout; 13 oil #E3B01E, 14 bottle glass #BCD5CB, 15 seed cake #A28C3C. No noise textures.
