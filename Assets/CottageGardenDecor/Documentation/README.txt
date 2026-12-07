COTTAGE GARDEN DECOR  (v1.0.0)
Stylized low poly cottage garden models: 42 models in 60 prefabs (with colour and mesh variants), 3 animated prefab
variants and 6 compositions. Arches, hexagonal gazebo, pergola with extension bay, fountains, flower beds, roses,
topiaries, garden furniture, modular lattice screen, stone wall, brick edging and raised pond.
Colliders on 48 prefabs, LOD1 on 9 prefabs. Last pack of our Farm series.

REQUIREMENTS
- Unity 6000.3 (made with 6000.3.10f1).
- Universal Render Pipeline (URP) 17.3. Built-in Render Pipeline and HDRP are not supported.
- No scripts, no other packages.

QUICK START
1. Open Demo/Scenes/Demo_CottageGarden.unity and press Play: the Main Camera flies a 24 s looping tour of the garden,
   the gate opens and closes, the swing and the hanging basket move.
2. Demo/Scenes/Demo_Compositions.unity shows each composition and the modular systems on their own plinths;
   Demo/Scenes/Demo_Catalog.unity shows all 60 prefabs in rows by category with ID labels.
3. Drag any prefab from Art/Prefabs/<Category> into your scene. Art/Prefabs/CMP holds the compositions,
   Art/Prefabs/Animated the animated variants.

FOLDERS  (Assets/CottageGardenDecor)
  Art/Models        FBX meshes, one FBX per prefab, grouped by category (LOD1 parts are inside the FBX where used)
  Art/Textures      2 colour atlases, 256 x 256 PNG: FMS_Garden_AtlasA, FMS_Garden_AtlasF
  Art/Materials     2 URP/Lit materials: FMS_Garden_AtlasA, FMS_Garden_AtlasF
  Art/Prefabs       Prefabs by category (STR, MOD, FLB, WTR, ORN, FUR, PLT, TOP), compositions (CMP) and
                    animated variants (Animated, with their clips and Animator Controllers in Animated/Animations)
  Demo              Demo scenes and demo-only assets (floating island, path, clouds, sky, plinth and catalogue floor
                    materials, post-processing volume, camera tour animation). Not counted as product models.
                    Safe to delete.
  Documentation     This readme and the changelog

PREFABS  (naming: FMS_Garden_<Name> for a base prefab, FMS_Garden_<Name>_<Variant> for a variant)
STR Structures (7)   Arch_Wood (+ _White, _Gate), Arch_Iron, Arbor_Bench, Pergola, Pergola_Bay, Gazebo,
                     Obelisk (+ _White)
MOD Modular (9)      Lattice_Panel, Lattice_Post, Wall_Stone, Wall_Pillar, Edging_Brick, Edging_Brick_Curve,
                     Pond_Edge, Pond_Edge_Corner, Pond_Water
FLB Flower beds (3)  Bed_Straight, Bed_Corner, Bed_Round (+ _Planted of each)
WTR Water (3)        Fountain_Tiered, Fountain_Wall, Birdbath
ORN Ornaments (5)    Sundial, Gnome (+ _Blue), Urn (+ _Planted), Insect_Hotel, Shepherd_Hook (+ _Feeder)
FUR Furniture (5)    Swing, Hammock, Bistro_Table (+ _White), Bistro_Chair (+ _White), Deck_Chair (+ _Blue)
PLT Plants (6)       Rose_Bush (+ _Pink, _White), Rose_Climbing_Side (+ _Pink), Rose_Climbing_Top (+ _Pink),
                     Ivy_Patch, Wisteria_Drape, Hollyhock (+ _White)
TOP Topiary (4)      Topiary_Standard (+ _Rose), Topiary_Cone, Topiary_Spiral, Topiary_Tiered
                     60 prefabs = 42 models + 18 variants (11 colour: same mesh, other atlas cells;
                     7 mesh: added gate, flowers, feeder or roses)
Animated (3)         Arch_Wood_Gate_Animated, Swing_Animated, Shepherd_Hook_Animated (prefab variants of the
                     base prefabs, see ANIMATIONS)
CMP Compositions (6) Comp_RoseArchEntrance, Comp_PergolaTerrace, Comp_GazeboRetreat, Comp_FountainParterre,
                     Comp_WalledPondCorner, Comp_WildlifeLawn (built only from the prefabs above; they add no new
                     models; origin at the front centre)

SETUP CONTRACT
- Scale 1 unit = 1 m, Y up. The root pivot is on the ground (Y = 0) at the base centre; root scale 1, rotation 0.
- Deliberate exceptions: Lattice_Panel frame starts 0.05 m above its pivot (the posts carry it); Pond_Water slab top is
  at 0.38 m with the pivot on the ground; Wisteria_Drape has its pivot on the top face (hang it under a beam, e.g. the
  pergola beam at 2.24 m); Pond_Edge pivot is at the middle of its inner face, Pond_Edge_Corner pivot at the inner
  corner, Edging_Brick_Curve pivot at the circle centre.
- Modular grids:
    Lattice screen  Lattice_Post on the 2 m grid nodes, Lattice_Panel in the middle of each span (node + 1 m).
    Stone wall      Wall_Pillar on the 2 m grid nodes (always on corners and free ends), Wall_Stone in each span.
                    Leave one span out for a 1.5 m opening (fits Arch_Iron).
    Brick edging    Edging_Brick on 1 m cells (cell centre), Edging_Brick_Curve on a node; 4 curves = a 2 m ring.
    Raised pond     N x M cells = N*M Pond_Water + 2*(N+M) Pond_Edge + 4 Pond_Edge_Corner, all on a 1 m grid.
    Pergola         Pergola_Bay at Pergola + (1.5, 0, 0) m, every next bay + 3.0 m along X.
    Flower beds     fill whole 1 m cells (2 x 1, L 2 x 2, round 2 m); neighbouring beds touch, never overlap.
- Plant attach points: empty objects Plant_L, Plant_R, Plant_Top on Arch_Wood (+ variants), Arch_Iron and Arbor_Bench.
  Put Rose_Climbing_Side on Plant_L / Plant_R and Rose_Climbing_Top on Plant_Top.
- Separate pivoted objects: Gate_Leaf on Arch_Wood_Gate (hinge axis Y, at the viewer's left post), Seat on Swing
  (top-beam axis X), Hanging basket / feeder on Shepherd_Hook (hang point; the hook points to -X).

ANIMATIONS
- 3 transform clips, each with its own Animator Controller on a separate prefab variant (Apply Root Motion off).
  The base prefabs have no Animator; there are no scripts.
    Arch_Wood_Gate_Animated  FMS_Garden_Gate_OpenClose            Gate_Leaf 0 -> 85 -> 0 degrees, 4.0 s loop
                                                                   (opens into the garden, +Z)
    Swing_Animated           FMS_Garden_Swing_SeatSwing           Seat +-18 degrees, 2.4 s loop
    Shepherd_Hook_Animated   FMS_Garden_Shepherd_Hook_BasketSway  Hanging +-6 degrees roll, +-2.5 degrees pitch, 3.0 s loop
- The colliders of Gate_Leaf, Seat and Hanging sit on those parts and move with the animation.

MATERIALS AND ATLASES
- 2 materials, Universal Render Pipeline/Lit, opaque, smoothness 0.15, GPU instancing on. Every model uses one of them.
- Atlas A (FMS_Garden_AtlasA): structures, furniture, stone, metal, water, gnome, sundial, insect hotel.
- Atlas F (FMS_Garden_AtlasF): plants, flower beds, topiary, urn, shepherd's hook.
- Each atlas is a 4 x 4 grid of flat colour cells, 256 x 256; every face uses one cell. Point filter, no mipmaps,
  uncompressed. Recolour a model by editing the atlas cells or by moving UVs to another cell.

LOD
- LOD Group with LOD0 + LOD1 on 9 prefabs: Gazebo, Pergola, Pergola_Bay, Arbor_Bench, Fountain_Tiered, Swing (also
  Swing_Animated) and the three _Planted flower beds. LOD1 parts are separate simplified meshes (*_Low1), 47-82% of the
  LOD0 triangles. LOD0 down to 25% screen height, LOD1 down to 1.5%, culled below. No LOD on the other prefabs.
- Triangles LOD0: 36 to 2,722 per model, 27,226 for the 42 models (47,678 for all 60 prefabs); LOD1 7,014 in total.

COLLIDERS
- 160 colliders (155 BoxCollider, 5 CapsuleCollider) on 48 of the 60 prefabs, shaped to the model: separate boxes
  for posts, frames, beams, kerbs, rails and roofs. The arch openings and the gazebo entrance stay free; flower beds
  have colliders on the kerbs only; topiaries have a thin capsule on the stem.
- No colliders on the 11 plant prefabs (roses, climbing roses, garlands, ivy, wisteria, hollyhocks) and on Pond_Water.
  Add your own if your game needs them.
- Compositions use the colliders of their nested prefabs.

URP SETUP
- The materials use Universal Render Pipeline/Lit. The project must use a URP pipeline asset.
- The demo scenes use a URP Volume (Demo/Settings/FMS_Garden_Look) for post-processing, a gradient sky and unlit
  clouds (Demo/Shaders). Post-processing must be enabled on the URP renderer / camera to see the grade.

DEMO SCENES (3)
- Demo_CottageGarden: all six compositions and free-standing items in one garden on a floating island. The gate,
  swing and hanging basket are the animated variants. The Main Camera plays the looping tour clip
  Demo/Animations/FMS_Garden_Demo_CameraTour (24 s) through an Animator; disable the Animator on the camera for a
  still view.
- Demo_Compositions: the 6 compositions and the 5 modular systems on island plinths in two rows.
- Demo_Catalog: all 60 prefabs in rows by category with ID labels (TextMesh).
- Each scene has one Main Camera. There is no camera controller.
- The island, path, clouds, plinths, sky and catalogue floor are demo-only: delete the Demo folder if you do not need it.

NOT INCLUDED
No scripts and no rigs. Water is opaque stylized geometry (no water shader or simulation); plants are static meshes
without wind. Blender files and build scripts are not included.

FARM SERIES
Same style, palette and scale as Farm Market, Farm Yard, Farm Nature, Farm Processing, Farm Machinery and Farm Animals.
Cottage Garden Decor repeats none of their models and works on its own.

SUPPORT
Contact us through the publisher profile on the Asset Store. Reviews are appreciated.
