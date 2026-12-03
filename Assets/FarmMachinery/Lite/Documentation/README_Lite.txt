FARM MACHINERY LITE - DOCUMENTATION  (v1.0.0)
Low poly farm machinery you can drive: 13 machines with moving parts, scripts for driving and coupling, animation clips.

REQUIREMENTS
- Unity 6000.3 (built with 6000.3.10f1).
- Universal Render Pipeline (URP) 17.3. Built-in Render Pipeline and HDRP are not supported.
- Demo controls use the Input System package when it is installed and enabled, otherwise the built-in Input Manager.
  No other packages and no other Asset Store products are needed.

QUICK START
1. Open Demo/Scenes/Demo_Playground.unity and press Play.
2. W A S D or arrows drive, Space brakes.
   E couples the implement or trailer in reach (or uncouples the last one)
   R raises / lowers the rear linkage       F runs the implement mechanism
   G opens the cab door                     C changes the camera (chase, side, cab)
   Tab switches tractor                     H hides the key help
   The reversible plough turns over only with the linkage up: F raises it first by itself.
3. Back the tractor up to a mounted implement (plough, seeder, mower, cultivator, quick hitch) or to a trailer eye,
   then press E. The articulated tractor also takes the front ballast: drive up to it nose first.

DEMO SCENES (each has one Main Camera)
Demo_Playground     drivable demo on a farm island: 3 tractors, 13 implements and trailers
Demo_Animations     the 13 animated prefabs looping, with a camera tour
Demo_FieldWork      static farm scene with the compositions, with a camera tour
Demo_Catalog_Lite   the 22 item prefabs in rows on a neutral background

FOLDERS  (everything is in Assets/FarmMachinery/Lite)
Art/Models            13 FBX, one per machine (LOD0 and LOD1 meshes inside)
Art/Textures          3 colour atlases, 256 x 256 PNG (Red, Green, Blue)
Art/Materials         3 URP/Lit atlas materials and 1 transparent URP/Lit glass material for the cabs
Art/Prefabs/<CAT>     22 plain prefabs without scripts and without Animator
Art/Prefabs/CMP       3 compositions built from the plain prefabs
Art/Prefabs/Playable  19 prefabs with the runtime components (6 drivable tractors, 13 couplable implements and trailers)
Art/Prefabs/Animated  13 prefabs with an Animator, for use without any script
Art/Animations        26 animation clips and 13 Animator Controllers
Scripts               runtime C# (assembly FarmMachinery.Runtime)
Documentation         this file and the changelog
Demo                  demo scenes and demo-only assets (island ground, fields, road, grass, clouds, sky, volume,
                      2 small shaders, camera tour clips). Not counted as product models. Safe to delete.

PREFABS  (FMS_Mach_<Name>, variants FMS_Mach_<Name>_<Variant>)
TRC Tractors (2)     Tractor_Cab, Tractor_Large (articulated, dual wheels)      each in Red, _Green, _Blue
IMP Implements (6)   Plough (reversible), Seeder, Sprayer, Mower, DiscHarrow, Cultivator
                     + Sprayer_Work, Mower_Work, DiscHarrow_Work (fixed work poses)
TRL Trailers (3)     Trailer_Tipper, Trailer_Flatbed, Trailer_Tank
                     + Trailer_Tipper_Grain (grain load), Trailer_Flatbed_Cargo (crates, sacks, barrels)
ATT Attachments (2)  QuickHitch, FrontWeight
CMP Compositions (3) CMP_01_Ploughing, CMP_02_GrainHaul, CMP_03_MachineYard

USING THE SCRIPTS
Everything is driven from code; there is no Rigidbody or WheelCollider physics.
- FarmVehicle        drives a tractor (bicycle-model steering, wheels, steering wheel, beacon, collision box test).
                     Call Tick(input, engineOn, deltaTime) each frame; FarmDemoController shows how.
- FarmLinkage        rear three-point linkage with lift struts and top link
- FarmHitch          couples one linkage implement or a train of trailers, and the front linkage of the large tractor
- FarmImplement      mount type, coupling point, rolling parts, power driven rotors, parking leg
- FarmMechanism      two-state mechanisms (doors, booms, wings, tipping body, turnover); Toggle() or Pose(0..1)
- FarmTelescope      telescopic hydraulic rams
To make your own drivable copy, duplicate a Playable prefab.

USING THE ANIMATIONS
Drag a prefab from Art/Prefabs/Animated into a scene. Its controller plays the first clip of the machine; the other
clips are states of the same controller (animator.Play("<state name>")). All clips loop. Examples:
Tractor: _Drive, _Steer, _Linkage, _Door      Plough: _TurnOver      Sprayer: _Booms      Tipper: _TipBody
Mower: _CutterBar, _Cutting                   Disc harrow: _Wings    Seeder: _MarkersLid  Front weight: _BallastSlabs

MODEL CONTRACT
- 1 unit = 1 m, Y up, machines face +Z. Root pivot on the ground at the centre of the footprint, scale 1, rotation 0.
  QuickHitch, FrontWeight are modelled at their mounted height and float above Y = 0 when placed alone.
- Wheels are separate objects with the pivot at the wheel centre, spin axis local X. On the cab tractor the front
  wheels are children of Steer_FL / Steer_FR (steer about local Y); the large tractor steers by bending at Frame_Front.
- Attach points are empty objects (+Z forward, +Y up): Hitch_Front / Hitch_Rear (drawbar), Link3P_Front / Link3P_Rear
  (three-point linkage), PTO_Front / PTO_Rear, Seat. Standard rest heights: hitch 0.55 m, link 0.60 m, PTO 0.70 m.
- The cab panes are separate renderers with the glass material; keep it on them when you recolour a tractor.

COLOURS
Green and Blue differ from Red only in the body-colour cells of the atlas. Tractors ship in all three colours; assign
M_FarmMachinery_Green or M_FarmMachinery_Blue to the renderers of an implement or trailer (not to glass) to recolour it.

LOD AND COLLIDERS
- LOD Group with LOD0 and LOD1 on all 13 machines. LOD1 meshes are authored by the model scripts (simplified parts,
  no automatic decimation) and sit under their moving parts, so they follow them.
- Box Colliders on every plain prefab; the tractors, trailers, sprayer, disc harrow and plough use two or three boxes.
  They do not follow moving parts.

LIMITATIONS
Art pack with demo-level scripts: no physics simulation, no terrain following, no soil, crop or fluid simulation,
no inventory, economy or saving, no characters, no sound. The cabs have a simple interior.

FULL VERSION
Farm Machinery (Full) adds harvesting machines and grain handling. Full contains this Lite folder (same file names
and GUIDs), so importing Full over Lite updates it in place.

SUPPORT
Contact us through the publisher profile on the Asset Store.
