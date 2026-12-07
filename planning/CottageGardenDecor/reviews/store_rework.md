
## R1 WTR-01 Fountain_Tiered (reviewer: model-reviewer, 2026-12-04)

Sheets: .work/pipeline/CottageGardenDecor/audit/rework/views/WTR-01.png, .../rework/lod/Fountain_Tiered.png (old: audit/views, audit/lod). Counts from re-render: LOD0 1482 / LOD1 1050 (6 nodes each).

- STORE-04 (FIX from audit): FIXED. Rigid vertical bars are replaced by tapered arcs leaving the rim and falling into the next bowl or basin. All 5 views are closed, no gaps or floating parts; top view shows no stray grey stubs.
- STORE-05: LOD1 is clean. The basin is 12 straight panels, the bowls are 8-sided, no shards or crumpled walls (the audit defect is gone). The silhouette matches LOD0 in the shared framing. Only differences: pointed finial instead of stepped and a coarser bowl rim, both fine at LOD distance.
- LOD1 share 71 %: acceptable. The rules require a clean LOD1, not a ratio, and the arcs plus 12/8-gon cannot go lower without bringing the damage back.
- Preview FMS_Garden_WTR_01_Preview.png vs references/WTR-01.png: same spirit (cream 3 tiers, blue water, 12-gon basin, finial). The falls now arc out beyond the rims instead of hugging them, which is a visible but acceptable deviation.
- Residual (minor): the 8 lower falls are still straight verticals at front/back, so in the front view they look a bit like posts under the arc head; the 4 mid arcs end in a flat horizontal head over the rim.

Verdict: 🟡 (usable, no blocker).
FIX 1 (optional): bend the lower 8 falls outward 2-4 cm at the bottom (splash foot) or add a small blue splash ring where they meet the basin, so they stop reading as posts.

## R2 STR-03 Arbor_Bench and STR-06 Gazebo (LOD1 only; reviewer: model-reviewer, 2026-12-04)

Sheets: audit/rework/lod/Arbor_Bench.png, Gazebo.png (full 2x2), *_small.png (300 px = LOD switch distance); audit/rework/views/STR-03.png, STR-06.png (5 views, LOD0 unchanged, sanity only). Re-render counts: Arbor_Bench 1276 / 1044, Gazebo 2314 / 1122.

- STR-03 Arbor_Bench: STORE-05 PASS. Box posts, straight-chord arch, bench legs and seat are clean, lattices intact; no shards, hair-lines or wedge ends (audit defects gone). Arch is faintly polygonal in front view and the back lattice slats are triangular, both only visible at 1024 px, invisible at 300 px. 82 % share: acceptable, lattices are 744 tris and are what makes the model read. STORE-04 views unchanged and OK.
- STR-06 Gazebo: STORE-05 PASS. Single deck slab with edge and steps, shaft + cube-capital posts, balusters (every second full height) all present, benches intact, roof 3 colour bands with hip rafters and finial kept. Roof band colours are a little brighter/flatter than LOD0 shingles at 1024 px; at 300 px mean colour reads the same. 48 % share: fine. STORE-04 views unchanged and OK.
- Nothing new broken in either; LOD0 sheets identical to the audit.

Verdict R2: STR-03 ✅, STR-06 ✅. No FIX.

## R3 FUR-01 Swing, STR-04 Pergola, STR-05 Pergola_Bay, STR-01_Gate (reviewer: model-reviewer, 2026-12-04)

Sheets: audit/rework/lod/Swing.png, Pergola.png, Pergola_Bay.png (+ *_small.png at 300 px); audit/rework/views/FUR-01.png, STR-04.png, STR-05.png, STR-01_Gate.png (old: audit/views/STR-01_Gate.png). Re-render counts: Swing 580 / 436, Pergola 332 / 156, Pergola_Bay 248 / 120 (match the builder).

- FUR-01 Swing LOD1: STORE-05 PASS. Hangers are straight 4-sided bars (no hair-lines), seat rail straight, cushion a plain box, backrest balusters intact; pivot reads the same. Cushion is flat cream without the LOD0 bevel, invisible at 300 px. 75 % fine. ✅
- STR-04 Pergola / STR-05 Pergola_Bay LOD1: PASS. Rafter ends are square-cut boxes, no wedge shards; posts and beams identical to LOD0. Square ends are a visible but acceptable change from the rounded LOD0 ends. 47/48 % fine. ✅ (LOD0/LOD1 rafter-end mismatch is by design.)
- STR-01_Gate STORE-04: FIXED. Straps and latch are now visible on both faces (the audit back view had none; now two straps on the right and the latch on the left, mirrored from the front), nothing floating or coplanar-flickering in the 5 views. Leaf height 1.55 instead of the spec's 1.50 (bottom 0.05): ACCEPT, reads as a normal ground clearance and the arch opening is unchanged. Note: the gate has no LOD1 (2 LOD0 nodes only), not part of this task.
- Nothing new broken.

Verdict R3: Swing ✅, Pergola ✅, Pergola_Bay ✅, Gate ✅. No FIX.

## R4 FLB-01/02/03 beds (reviewer: model-reviewer, 2026-12-04)

Sheets: audit/rework/views/FLB-01, FLB-01_Planted, FLB-02, FLB-02_Planted, FLB-03_Planted.png; audit/rework/groups/beds_planted.png (colour / silhouette / 128 px, the three _Planted side by side; compose.py crashes on empty groups so this sheet is hand-assembled from the same cache); audit/rework/lod/Straight_Planted.png, Corner_Planted.png, Round_Planted.png (+ *_small.png at 300 px); audit/rework/top_zoom.png (kerb joint close-up, FLB-01 top).

- Kerb seams (FLB-01/02): FIXED for STORE-04 purposes. No soil visible through the joints in front/back/left/3/4; joints read as thin grey lines. Residual (minor): in the TOP view at joint ends a ~1-2 px sliver of background shows at the outer kerb edge and a 1 px soil dot at the inner edge (backing ring stops a few mm short of the kerb faces). Only visible from straight above at close range.
- STORE-01 at 128 px: the three _Planted beds are now distinguishable. Plan differs (rectangle / L / round) and the planting reads differently: three lupin accents in a row (FLB-01), one tall corner group on low arms (FLB-02), one central spike over concentric tiers (FLB-03). The audit's "one bag of flowers" complaint is resolved. The FLB-03 centre is only moderately taller than its tiers, still reads.
- LOD1 (Straight/Corner/Round _Planted): clean. Bushes keep the same faceted look, lupin spikes and petals kept, no shards or hair-lines, kerb unchanged; silhouette matches LOD0 at 1024 and 300 px. Tiny nit: Round LOD1 has one loose white petal at the left edge in the front view. Shares 67 / 60 / 57 %: fine.
- Style: same faceted-icosphere bushes, flower petals and lupin colours as PLT-01 and the atlas; consistent.
- Nothing new broken.

Verdict R4: 🟡 (usable, only a cosmetic top-view nit).
FIX 1 (optional): extend the hidden backing ring flush to both kerb faces (or +2 mm each side) so no background/soil pixel shows in the top-down joint view.

## R5 PLT-01 Rose_Bush (+Pink, White), PLT-03 Rose_Climbing_Top (+Pink), TOP-01_Rose (reviewer: model-reviewer, 2026-12-04)

Sheets: audit/rework/views/PLT-01.png, PLT-01_Pink.png, PLT-01_White.png, PLT-03.png, PLT-03_Pink.png, TOP-01_Rose.png (old: audit/views/*). No LOD for these IDs.

- PLT-01 (+2 colours): FIXED. Bare stems with blooms and the sharp leaf tufts are gone in all 5 views; the crown hole in the top view is closed (solid canopy); the back now carries blooms (3 + 1 bud) instead of an empty bush. Pink and white variants inherit the fix identically. Residual (minor): from the left/back two blooms sit very close top-left, reads as a double bloom.
- PLT-03 (+Pink): FIXED. The two floating bud cones are gone (front/back/top/3/4), canes end inside clusters and the five clusters overlap into one garland; top view no longer shows stray red dots or cane stubs. Residual (minor): a ~4 cm brown cane piece in the gap between two clusters in the 3/4 view, as the builder noted; acceptable, it reads as stem.
- TOP-01_Rose: FIXED. The wedge-shaped lower blooms are replaced by cups pressed into the ball in all 5 views; no spikes at the outline. Residual (minor): the equator cups show as thin red rims at the outline in the top view, reads as petals.
- Nothing new broken.

Verdict R5: ✅ for PLT-01 (+variants), PLT-03 (+Pink) and TOP-01_Rose. No FIX (optional: nudge the close bloom pair on PLT-01 apart by ~3 cm).

## R6 ORN-03_Planted, ORN-04 Insect_Hotel, MOD-07 Pond_Edge, MOD-08 Pond_Edge_Corner (reviewer: model-reviewer, 2026-12-04)

Sheets: audit/rework/views/ORN-03_Planted.png, ORN-04.png, MOD-07.png, MOD-08.png; audit/rework/groups/modules_3_7_8.png (MOD-03 | MOD-07 | MOD-08: colour / silhouette / 128 px nearest, hand-assembled from the same cache because compose.py crashes on empty groups). MOD-09 unchanged, not reviewed.

- ORN-03_Planted: FIXED. The four rigid rods are now bent green stems curling over the lip and down the wall with leaves and blooms, on front/left/3/4 and the back (2 back blooms visible). Nothing floating. Urn base untouched. Residual (minor): a thin dark soil strip at the right edge in the top view, reads as soil.
- ORN-04 Insect_Hotel: FIXED. Left view shows the gable closed (full pentagon to the ridge, ridge 1.5 cm proud), no open triangle under the roof; front/back/top clean.
- MOD-07 / MOD-08 STORE-01: now distinguishable. MOD-07 is a long block with two big masonry panels on the pond face, half-pilasters and darker masonry on the back; MOD-08 is a square pier with a pyramid cap (clear in silhouette and at 128 px, its top is visibly higher than the coping). MOD-03 stays a long course-brick wall with a rounded coping (small bricks vs the two large panels of MOD-07). Silhouette-only, MOD-03 and MOD-07 remain two long boxes of different proportion; the texture/masonry scale and the pilasters carry the difference. Acceptable. Residual (minor): MOD-08 pyramid rises only ~3 cm so the cap reads as a low hip, fine at 128 px.
- Nothing new broken.

Verdict R6: ORN-03_Planted ✅, ORN-04 ✅, MOD-07 ✅, MOD-08 ✅. No FIX.

## Portion 2 summary (R1-R6)

| Task | ID | Verdict | Open optional notes |
|---|---|---|---|
| R1 | WTR-01 Fountain_Tiered | 🟡 | STORE-04 and STORE-05 fixed, LOD1 71 % accepted; optional: bend the 8 lower falls outward at the base or add a splash ring so they stop reading as posts |
| R2 | STR-03 Arbor_Bench | ✅ | LOD1 arch faintly polygonal at 1024 px only; 82 % accepted |
| R2 | STR-06 Gazebo | ✅ | LOD1 roof bands slightly brighter than LOD0 at 1024 px; 48 % |
| R3 | FUR-01 Swing | ✅ | LOD1 cushion without bevel; 75 % |
| R3 | STR-04 Pergola | ✅ | LOD1 rafter ends square (design) |
| R3 | STR-05 Pergola_Bay | ✅ | same as STR-04 |
| R3 | STR-01_Gate | ✅ | leaf 1.55 m accepted; gate has no LOD1 (not in scope) |
| R4 | FLB-01 / FLB-02 (kerb) | 🟡 | top view: 1-2 px background/soil sliver at joint ends; optional: extend the backing ring flush |
| R4 | FLB-01/02/03_Planted | ✅ (with FLB note above) | distinguishable at 128 px, LOD1 clean (67/60/57 %); one loose petal on Round LOD1 |
| R5 | PLT-01 (+Pink, White) | ✅ | optional: nudge the close bloom pair apart |
| R5 | PLT-03 (+Pink) | ✅ | ~4 cm cane piece in the 3/4 gap, acceptable |
| R5 | TOP-01_Rose | ✅ | thin red rims at the top outline, acceptable |
| R6 | ORN-03_Planted | ✅ | none |
| R6 | ORN-04 | ✅ | none |
| R6 | MOD-07 / MOD-08 | ✅ | MOD-08 pyramid only ~3 cm; MOD-03/07 silhouettes similar, carried by masonry |

No blockers in portion 2: all STORE-04 audit FIX items checked in R1-R6 are resolved and every authored LOD1 is clean. Reviewer-side tooling note: render_all.py needs absolute paths, compose.py crashes when a group has no FBX in the folder (run on a one-FBX folder only for views).
