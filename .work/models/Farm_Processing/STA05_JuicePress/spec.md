# STA-05 Basket fruit press (central screw, tripod) - FMS_Workshop_STA_05, pack hero

Redesign 2026-12-03: the two-post bench press looked like STA-02 / STA-10. The new model is a free-standing central-screw
basket press and deliberately no longer follows `planning/FarmProcessing/references/STA-05.png`.

## Feature list
- Tripod: three splayed legs, head blocks with red caps, round deck, three spokes to a hub and central pillar.
- Red painted iron tray with rolled lip, juice pool, open spout; falling stream into a cream jug with red band, handle and juice.
- Slatted basket: 16 separate staves with real gaps, two iron hoops with rivets, two latch straps with pins.
- Chopped-apple mash (two-tone triangle patches + apple pieces, three tall pieces carry the plate).
- Ring pressing plate, 2+2 cribbing blocks, red travelling nut on a washer with a long wooden T handle and red knobs.
- Fixed central screw with a helical thread and hex cap. Two apples on the ground.

## NOT modelled
Basket floor, juice flow animation, second hoop latch hardware, text, nails, collider.

## Size
1.080 x 1.290 x 1.602 m. Previous 1.226 x 1.169 x 1.600 (-12 % X, +10 % depth: the jug stands in front). Catalogue 1.0 x 0.9 x 1.6.

## Parts / pivots (Blender coords)
_Frame (0,0,0; includes tray, spout, fixed screw) | _Basket (0,0,0.505) | _Mash (0,0,0.505) | _Plate (0,0,1.0795; plate + blocks) |
_Screw (0,0,1.305; washer, nut, handle - the threaded rod itself is now static) | _Juice (0,-0.40,0.505) | _Jug (0,-0.60,0) |
_Apples (0,-0.58,0).

## Motion (checked travel 0..0.210 m and handle angles 30-135 deg at both ends, 16 poses, no unintended intersections)
Travel d down: _Plate and _Screw move -d in Z; _Screw turns -360*d/0.064 deg about +Z (clockwise from above, 3.28 turns total).
_Mash scaleZ = min(1, (0.547 - d)/0.5478).

## Result
Tris LOD0 3992 (budget 2200-4000) / LOD1 2252. LOD0: 0 non-manifold / loose / degenerate, 0 coplanar overlaps, all components
connected to the ground (jug and apples stand on it). Re-import PASS.

## LOD1 (authored in the build script)
Section "authored LOD1" of `build_juice_press.py`: one simplified mesh per part, same pivot, built from the same dimensions - chamfers,
rivets and inner steps removed, colour borders kept on polygon edges. Tris 2252 (56 % of 3992): Frame 620, Basket 408, Mash 320, Plate 176, Screw 224, Juice 128, Jug 216, Apples 160.
Checked like LOD0 (topology, coplanar faces, connectivity, the same motion poses). `lod_manifest.json` records the counts.
**Do not run `Tools/blender/make_lod1.py` on this asset** - it would overwrite the authored LOD1 with plain decimation.

## Pipeline (headless, idempotent; paths are derived from the script location)
1. `blender --background --factory-startup --python <this folder>/build_juice_press.py` - LOD0 + LOD1 build, checks, motion checks, then FBX,
   `.fbm` texture, library `.blend` (LOD1 hidden) and preview, written to a staging folder and swapped into `art/` atomically.
   Any failed check aborts before export. `-- check` renders a draft to %TEMP% only.
2. `... --python _common/qa_verify.py` - clean-scene re-import check of all three presses
   (report: `AssetStore/FarmProcessing/QA/Models/reimport_report.txt`).
3. QA views/sheets: `_common/qa_render.py -- <art> <tmp>/after`, `_common/qa_lod_render.py -- <art> <tmp>/lodcrops`,
   `python -I _common/qa_sheets.py <tmp> <repo>` (`<tmp>/before` is rendered from the pre-redesign blends, see git history).
Shared code: `_common/station_kit.py` (shapes, build, connectivity, motion), `_common/station_render.py`, `Tools/blender/pack_common.py`.

## Material class
Flat palette: own atlas T_FarmProcessing_STA05_BaseColor.png (256 px, 4x4 solid cells, UVs at cell centres), one material M_FarmProcessing_STA05.
Cells 0-12 = shared pack layout; 13 juice #F2921E, 14 juice dark #E07B12 (same as PRD-06), 15 green apple #93B14B. No noise textures.
