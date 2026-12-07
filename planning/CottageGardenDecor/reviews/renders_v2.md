# Render review v2 — CottageGardenDecor (STORE portion 4, E11)

Method: every PNG of raw_v2 opened at ~100 % (the 2400x1600 shown at 2000 px; 12_Compositions only on the sheet at 800 px), video: ffmpeg frames of the master (every 0.4 s in 0-6 s, every 4.5 s tour, every 1.5 s in 29-45 s), ffprobe of the portal copy.
Look v2 not questioned.

## Verdicts
| File | Verdict | Note |
|---|---|---|
| 05_Hero | OK | full island 5-95 %, nothing cut, no pink artefacts, readable at 50 % |
| 06_DetailsA | YELLOW | black iron arch behind the gate garland reads as a handle/artefact sticking out of the garland; pergola/gazebo cut at frame edge (garden continues) |
| 07_DetailsB | YELLOW | frame is cut through the pergola (top right), trellis (right), topiary/hammock (left/top) - big items cut by the edge, looks accidental |
| 08 x4 | YELLOW | clean, lit side, nothing cut; but items fill only ~55-60 % of the frame, large empty sky (InsectHotelBirdbath weakest) |
| 09_Technical | YELLOW | OK for labels (bottom 23 % calm), LOD0/LOD1 readable |
| 09b_Technical_Wire | YELLOW | wire IS visible (thin black triangle edges, clear on the roof/steps) but at 1/1 it is ~1 px and 09 vs 09b look nearly identical in the gallery |
| 10_Demo | OK | different angle from Hero, full island, nothing cut |
| 11a_Variants | RED | items small, rows of different width (row1 26-80 %, row2 4-97 %, row3 28-72 %), ~45 % of the frame empty |
| 11b_Variants | RED | right third of rows 2 and 3 empty, items small, row 1 4-97 % vs row 3 14-78 % |
| 12_Compositions x6 | OK (sheet only) | same camera, fitted, nothing cut |
| 13_Modules | OK | modules assembled, big, nothing cut; slightly empty top-left corner, acceptable |
| 14a_Catalog | OK | 18 items, 4 rows, fills frame; beds/furniture row is small but readable |
| 14b_Catalog | RED | 24 items very small: rows 1-2 occupy only 25-80 % of the width, y 19-81 %, big empty top and bottom |
| Card | OK | content y 5-64 %, bottom calm sky; arch centred, low wide silhouette |
| Cover | OK | bottom ~25 % calm (island underside + sky); gazebo focus; nothing cut |
| IconSource | OK | no text, centre-weighted ~76 %, readable at 160 px |
| Social | OK | no text, 12 % side margins |
| Video master | OK | see below |
| Video portal | OK | h264 High, yuv420p, color_range tv, bt709, 1920x1080 30 fps, 45.0 s, AAC, 8 795 122 B (8.39 MiB), moov at offset 36 before mdat (faststart) |

## FIX items (RED)
1. **11a_Variants** - rows must have equal width. Reflow to 4 rows: (a) arch wood/white/gate + obelisk x2 (5 items), (b) beds empty straight/corner/round (3), (c) beds planted (3), (d) table x2, chair x2, deck chair x2 (6). Keep spacing ~1.2 item widths; then each row <= 55-60 % of the width at the current camera, so move the camera closer: vFOV 24 -> ~19 (or distance x0.78 along the view axis, pos approx (1.2, 16.5, -15.9)) and re-Fit to content 8-92 % x, 10-90 % y. Target item height >= 1.5x now.
2. **11b_Variants** - 3 rows of 6/6/5 items with equal row widths instead of 7/6/4: row1 rose bush x3 + climbing x2 + one garland; row2 other garland + hollyhock x2 + standard topiary x2 + urn empty; row3 urn planted + hook x2 + gnome x2. Camera: Fit to x 6-94 %, y 10-90 % (now y 7.7-92.3 but only on row 1), vFOV 24 -> ~20 or move x0.8 closer.
3. **14b_Catalog** - reflow 24 items into 4 rows of 6: PLT-01...06; TOP-01...04 + ORN-01, ORN-02; ORN-03...05 + MOD-01...03; MOD-04...09. Equal row width, row spacing ~1.3 item height, camera Fit to x 5-95 %, y 8-92 % (a ~1.35x zoom vs now). Same camera rule as 14a (rot 50/356) so the two catalogue frames stay a pair.

## YELLOW - recommended, not blocking
4. 07: shift the camera/crop so the pergola and trellis are not cut, or render it as a diorama like 08 (report item 1 already offers this). Or move 07 behind 06 in the gallery and accept "garden continues".
5. 06: yaw the camera by about 8-10 deg (rot y 12 -> ~3) or lift the iron arch out of the shot so it does not poke out of the garland.
6. 09b: raise line weight to >= 2 px at 2400 and darken the shading (key only, lower albedo) so the wire contrast is obvious; or drop 09b from the gallery and keep one technical frame (09 with LOD labels + 09b strip as the second row in the layout).
7. 08 x4: Fit closer to 75-80 % of the width (distance x0.8), keep lit side.

## Gallery order (STORE-14)
Suggested: Hero, 06, 08 Swing, 08 TopiaryUrn, 08 InsectHotelBirdbath, 08 IronArchPond, 07, 12 compositions, 10 Demo, 13 Modules, 11a, 11b, 14a, 14b, 09 (+09b). Catalogues and variants last, distinctive details first. Not all 24 stills fit the portal gallery - the layout step must choose and the sheet order is not a gallery order.

## Video (STORE-24 / 25)
- Structure OK: 0-1.8 s gate (closed -> opens), 1.8-3.4 swing, 3.4-5 basket = fast montage; tour 5-29 s over the demo garden; 29-35 gate full cycle, 35-40 swing, 40-45 basket; all three card animations shown; no text overlays.
- Gate and basket close-ups are lit from the sun side. The swing close-ups look at the shaded side of the seat/frame (darker), YELLOW: move the 35-40 s camera ~30-40 deg towards the sun (SW) side.
- Tour opens with ~1 s of an almost static overview - acceptable.
- Basket sway amplitude is not verifiable from stills (sampled frames look nearly identical): check the clip once in motion.

# Pass 2

Looked at 100 %: 11a, 11b, 14b, 06, 07, 09_Technical, the four 08 close-ups; video: 4 frames in 1.7-3.5 s and 5 in 35-39 s of the portal copy (+ ffprobe). raw_v2 now holds 24 PNG, 09b is gone.

- 11a: 4 equal rows, items ~1.5x larger, nothing cut - fixed.
- 11b: 3 rows, large items, no empty right third - fixed (gnomes still small, acceptable; row 3 is a little narrower than rows 1-2).
- 14b: 4 rows, items ~1.35x, fills 12-88 % x 8-92 % y, same camera rule as 14a - fixed.
- 06: iron arch no longer pokes out of the garland - fixed.
- 07: one island, gazebo + fountain parterre, nothing cut, readable. Minor: the wood arch stands in front of the gazebo steps (partly hides the entrance); not a blocker.
- 09_Technical: wire now bold (~2 px), LOD1 triangulation obvious on the roof, bottom 23 % calm for labels - fixed, 09b removed.
- 08 x4: items fill ~75-80 %, nothing cut, lit side - fixed.
- Video swing (1.8-3.4 s, 35-40 s): lit from the SW side, seat/frame brightly lit, swing motion clearly visible across frames - fixed. Portal ffprobe: h264, yuv420p, color_range tv, AAC, 8 805 368 B (8.40 MiB), 45.0 s - OK.

## Final table
| File | Verdict |
|---|---|
| 05_Hero, 10_Demo, 12_Compositions x6, 13_Modules, 14a_Catalog | OK |
| Card, Cover, IconSource, Social | OK |
| 06_DetailsA, 08 x4, 09_Technical | OK |
| 07_DetailsB | OK (minor: arch in front of gazebo steps) |
| 11a_Variants, 11b_Variants, 14b_Catalog | OK |
| Video master and portal copy | OK (basket sway amplitude not verifiable from stills) |
No RED items remain.
