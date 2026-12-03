# STA-02 Lever cheese press (dead weight) - FMS_Workshop_STA_02

Redesign 2026-12-03 after the Asset Store rejection: the screw-and-barrel press looked like STA-05 / STA-10. The new model is a
classic lever press and deliberately no longer follows `planning/FarmProcessing/references/STA-02.png` (screw press).
Catalogue name/description ("tabletop wooden screw cheese press", moving part "screw") is outdated.

## Feature list
- Low bench, four splayed chamfered legs, stretchers, plank shelf with a spare red-wax cheese wheel and a spare iron weight.
- Fulcrum: two tall cheek posts with outer braces, spacer block and a through pin with hex heads.
- Long lever over the bench with iron bands, three weight notches, red end grip; hanging stone weight (yoke, hook, eye, iron band).
- Perforated tin mould (14 sides, 21 blind perforations with the cheese colour inside, rolled rims) on a level wooden pedestal.
- Cheese head standing above the mould; follower disc with batten, stem and a half-round saddle bearing on the lever underside.
- Sloped wooden drain tray narrowing into a spout; whey film and drip; staved pail with two hoops under the spout.

## NOT modelled
Cheese cloth, rope, text, nails, collider; the mould is not hollow-perforated (recesses 12 mm deep with a cheese-coloured bottom).

## Size
1.029 x 0.727 x 1.180 m (X x depth x height). Previous model 0.90 x 0.62 x 1.20 (+14 % X, +17 % depth; bbox area +34 % because
the weight overhangs the bench). Catalogue 0.8 x 0.7 x 1.2.

## Parts / pivots (Blender coords, all direct children of the identity root)
_Frame (0,0,0) | _Mould (-0.07,0,0.545) | _Cheese (-0.07,0,0.5595) | _Plate (-0.07,0,0.862) | _Lever (-0.35,0,1.06) |
_Weight (0.46,0,1.06) | _Whey (-0.07,-0.315,0.464) | _Pail (-0.07,-0.368,0). Removed: _Screw.

## Motion (checked -7..+20 deg, 9 poses, no unintended intersections)
Lever angle th (weight end up = +) about the pin, axis Y. Plate dz = 0.28*tan(th) - 0.068*(1/cos(th) - 1).
Weight: pin follows the lever end (0.81 m arm), stays upright. Cheese scaleZ = min(1, (0.3025 + dz)/0.3025).

## Result
Tris LOD0 2904 (budget 1600-3000) / LOD1 1612. LOD0: 0 non-manifold / loose / degenerate, 0 coplanar overlaps, all components
connected to the ground. Re-import PASS.

## LOD1 (authored in the build script)
Section "authored LOD1" of `build_cheese_press.py`: one simplified mesh per part, same pivot, built from the same dimensions - chamfers,
rivets and inner steps removed, colour borders kept on polygon edges. Tris 1612 (56 % of 2904): Frame 484, Mould 416, Cheese 80, Plate 108, Lever 120, Weight 192, Whey 56, Pail 156.
Checked like LOD0 (topology, coplanar faces, connectivity, the same motion poses). `lod_manifest.json` records the counts.
**Do not run `Tools/blender/make_lod1.py` on this asset** - it would overwrite the authored LOD1 with plain decimation.

## Pipeline (headless, idempotent; paths are derived from the script location)
1. `blender --background --factory-startup --python <this folder>/build_cheese_press.py` - LOD0 + LOD1 build, checks, motion checks, then FBX,
   `.fbm` texture, library `.blend` (LOD1 hidden) and preview, written to a staging folder and swapped into `art/` atomically.
   Any failed check aborts before export. `-- check` renders a draft to %TEMP% only.
2. `... --python _common/qa_verify.py` - clean-scene re-import check of all three presses
   (report: `AssetStore/FarmProcessing/QA/Models/reimport_report.txt`).
3. QA views/sheets: `_common/qa_render.py -- <art> <tmp>/after`, `_common/qa_lod_render.py -- <art> <tmp>/lodcrops`,
   `python -I _common/qa_sheets.py <tmp> <repo>` (`<tmp>/before` is rendered from the pre-redesign blends, see git history).
Shared code: `_common/station_kit.py` (shapes, build, connectivity, motion), `_common/station_render.py`, `Tools/blender/pack_common.py`.

## Material class
Flat palette: own atlas T_FarmProcessing_STA02_BaseColor.png (256 px, 4x4 solid cells, UVs at cell centres), one material M_FarmProcessing_STA02.
Cells 0-12 = shared pack layout; 13 cheese #F4C95A, 14 rind #DFA93A, 15 stone #A7A39A. No noise textures.
