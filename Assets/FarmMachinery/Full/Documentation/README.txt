FARM MACHINERY - ANIMATED HARVESTERS  (v1.0.0)
Stylized low poly farm machinery for URP: 26 models of tractors, implements, trailers, harvesters, headers and grain
yard equipment, with moving parts, named attach points, LOD1, colliders, animation clips and playable demo scenes.

REQUIREMENTS
- Unity 6000.3 (built with 6000.3.10f1).
- Universal Render Pipeline (URP) 17.3. Built-in Render Pipeline and HDRP are not supported.
- Scripts are plain C# (assemblies FarmMachinery.Runtime and FarmMachinery.Full.Runtime). The keyboard demo uses the
  Input System package when it is installed and enabled, otherwise the built-in Input Manager.

FOLDERS
Assets/FarmMachinery/Lite   13 tractor, implement and trailer models, shared materials and atlases, the base scripts and
                            the Lite demo scenes. See Lite/Documentation/README_Lite.txt.
Assets/FarmMachinery/Full   harvesters, headers, round baler, hay rake, grain cart, bale and header trailers, grain yard,
                            windrow. Full prefabs and scenes use the materials, scripts and tractors from Lite: keep both.
Inside Full:
  Art/Models               13 FBX, one per model, LOD0 and LOD1 parts inside
  Art/Prefabs/<Category>   base prefabs and colour / pose / load variants, compositions in CMP
  Art/Prefabs/Playable     18 Prefab Variants with the runtime components
  Art/Prefabs/Animated     17 Prefab Variants with an Animator
  Art/Animations           12 controllers, 23 clips
  Scripts                  FarmHarvester, FarmHeader, FarmWorkingParts, FarmRams, FarmHarvestDemo
  Demo                     demo scenes and demo-only environment

THE 13 FULL MODELS (triangles LOD0 / LOD1; the loads of GrainCart_Full and Trailer_Bale_Loaded are not included)
HRV Combine 10520 / 4552          HRV ForageHarvester 10544 / 4196     HRV Baler_Round 7288 / 2636
ATT Header_Grain 4776 / 1924      ATT Header_Corn 5428 / 1776          ATT Header_Pickup 2572 / 1088
TRL GrainCart 4540 / 2164         TRL Trailer_Bale 5888 / 2804         TRL Trailer_Header 5532 / 2624
EQP GrainAuger 3984 / 2020        EQP GrainBin 3596 / 2652             IMP HayRake 5244 / 2280
PRP Windrow 1234 / 330

VARIANTS AND COMPOSITIONS
Combine and ForageHarvester: Red, Green, Blue. HayRake_Work (arms down), Baler_Round_Open (tailgate up),
GrainCart_Full (grain on), Trailer_Bale_Loaded (round bales on). CMP_04_Harvest and CMP_05_Haymaking.

HIERARCHY
- Scale 1 unit = 1 m, Y up, machines face +Z, root on the ground at the centre of the footprint (grain bin: on its axis).
- Wheels and moving parts are separate objects with the pivot on their axis. Rest pose = transport / closed (the combine
  grain tank covers rest open). LOD1 meshes are children of their parts, so both levels move together.
- Attach points are empty objects: Feeder_Front (harvester) <-> Feeder_Rear (header), Hitch_Front <-> Hitch_Rear,
  PTO_Front <-> PTO_Rear, Header_Rest (header trailer), plus Seat, Auger_Out, Spout_Out, Bale_Out.
- Cab glass is a separate transparent material; combine and forage harvester have a modelled cab interior.

PLAYABLE PREFABS (Art/Prefabs/Playable)
- Combine / ForageHarvester _Drivable: FarmHarvester. Rear-wheel steering without rigidbody physics, rolling wheels,
  lifting feeder, header pick-up, unloading auger or spout, covers and side panels, door.
- Headers _Attachable: FarmHeader with rotating working organs and one adjustable part (reel, divider hoods, wind guard).
- Trailers and implements _Hitchable: FarmImplement (Lite), towed by the Lite tractor prefabs; one mechanism each
  (unload auger, tailgate, rake arms, racks and stakes, latches and boards, parking stand).
- GrainBin _Operable: door, roof hatch and level marker mechanism, running fan and roof vent.
Call Toggle() on FarmMechanism, ToggleHeader / ToggleLift / ToggleWork on FarmHarvester, or drive with FarmHarvester.Tick.

ANIMATED PREFABS (Art/Prefabs/Animated; the Lite machines have their own in Lite/Art/Prefabs/Animated)
Each controller has up to two states without transitions: Work (2 s loop of the rotating and sliding parts, default
where present) and Cycle (8 s loop that opens and closes the mechanisms). Switch with Animator.Play("Cycle").
No runtime scripts are needed.

DEMO SCENES (Full/Demo/Scenes)
- Demo_HarvestPlay (playable): W A S D drive, Space brake, E attach / drop header, R raise feeder, F start / stop work,
  U unload auger or spout, T covers and panels, G door, Tab next harvester, C camera, H help.
- Demo_FullYard (playable): two tractors and the Full trailers and implements. W A S D drive, E couple / uncouple,
  F mechanism of the coupled machine, Tab next tractor, C camera.
- Demo_Harvest: static harvest and haymaking farm. Demo_Catalog: all 43 prefabs in rows (13 Lite and 13 Full models
  with their colour, pose and load variants).
Each scene has one active camera.

LIMITATIONS
No Rigidbody or WheelCollider physics, no skinned rigs, no sound, no crop cutting, grain flow or bale spawning logic.
Box colliders only. Drive shafts are partly modelled. Blender files and build scripts are not included.

SUPPORT
Contact us through the publisher profile on the Asset Store.
