# Media review v2 - final set (E12), CottageGardenDecor

Checked: exact sizes (Pillow), every final opened (gallery at ~100 %, Card at 420x280 and 1260x840), unchanged frames pixel-compared with raw_v2 (05, 10, 12_VariantsA, 14_CatalogA, 04_Social: identical), LOD numbers vs .work/ImportReport_CottageGardenDecor.txt line 49 (STR/FMS_Garden_Gazebo: tris 2314, LOD1 1122).

| File | Size | Verdict | Note |
|---|---|---|---|
| 01_Icon 160 / 01_Icon_1024 | ok | OK | no text, arch centred ~76 %, silhouette reads at 160 and 60 |
| 02_Card 420x280 / 1260x840 | ok | OK | island and arch fully above the plate (plate from ~65 %), title and tagline readable at 420x280, only 'COTTAGE GARDEN DECOR' + 'LOW POLY COTTAGE GARDEN', left space free for a logo |
| 03_Cover | ok | OK | island underside ends above the plate, nothing under it, only the same two lines |
| 04_Social | ok | OK | no text, 12 % margins |
| 05_Hero | ok | OK | |
| 06_DetailsA | ok | RED | top edge clips the spire tip of the background gazebo (the gazebo is a named main object, the cut is visible), right edge cuts bush/path/bed pieces; see FIX 1 |
| 07_Closeups (2x2) | ok | OK (minor) | all objects whole; island plinths are cut by the tile edges (Swing left/right/bottom, InsectHotel left) - reads as a collage, acceptable |
| 08_DetailsB | ok | OK | nothing cut; arch partly covers the gazebo steps (accepted before) |
| 09_Compositions (3x2) | ok | OK | |
| 10_Demo | ok | OK | |
| 11_Modules | ok | OK | |
| 12_VariantsA, 13_VariantsB | ok | OK | |
| 14_CatalogA, 15_CatalogB | ok | OK | |
| 16_Technical | ok | OK | only two labels, 'LOD0 - 2,314 tris' and 'LOD1 - 1,122 tris' match the report; labels on calm floor, not on the model |

Text check: no text on 01, 04, 05-15; Card/Cover only title + tagline; 16 only the two LOD labels.
Gallery order: Hero, DetailsA, Closeups, DetailsB, Compositions, Demo, Modules, Variants, Catalogues, Technical - distinctive details first, catalogues late, technical last: OK.

## FIX (RED)
1. 06_DetailsA: re-render Cam_06_DetailsA (pos -7.73, 3.45, -13.80, rot 14/12/0, vFOV 30) so the whole gazebo spire is inside the frame with ~3 % margin: raise the view by 2-3 deg (rot x 14 -> ~11.5, so the picture moves down) or widen vFOV 30 -> 33; and shift the yaw 12 -> ~9 so the right edge does not cut through the path beds (or accept right-edge continuation of the garden, but not the spire). Keep the hidden iron arch and the rest. Then rebuild 06_DetailsA with build_media.py and refresh the manifest line.

## Orchestrator check (2026-12-04)
06_DetailsA re-rendered per FIX 1 (rot 11.5/9.0, vFOV 33) and rebuilt with build_media.py; only 06 changed (other 17 finals byte-identical). Looked at 100 %: spire whole with margin, right edge continues the garden naturally. Accepted ✅ — media_2 final: 18/18 ✅.
