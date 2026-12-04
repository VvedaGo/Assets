# Farm Animals — Asset Store package metadata

Updated: 2026-12-04. Scope: Assets/FarmAnimals on branch Farm-Animals (rework after the rejection of 2026-12-02; not committed yet). Status: text fields rewritten from the new measurements; the owner must read and edit Description and AI Disclosure before submitting. Store images and video re-made on 2026-12-04 from the reworked models. Clean-project import and Asset Store Validator not run.

Copy-ready English fields are below and, one file per field, in [Copy_Fields](Copy_Fields). Measured facts: [PACKAGE_AUDIT.txt](PACKAGE_AUDIT.txt).

Title length: 37 characters. Summary length: 150 characters. Tags: 15.

## Title

```text
Farm Animals - Low Poly Animated Pack
```

## Category

```text
3D / Characters / Animals
```

## Price

```text
14.99 USD
```

## Version

```text
1.0.0
```

## Support

```text
For questions and support, contact sergvved@gmail.com. Please include your Unity version, render pipeline version and a description of the issue.
```

## Support Email

```text
sergvved@gmail.com
```

## Tags

```text
low poly, stylized, farm, animals, livestock, poultry, pets, rigged, animated, cow, horse, sheep, chicken, dog, URP
```

## Summary

```text
35 rigged low-poly farm animals with 255 animation clips, 21 colour variants, Animator Controllers, animation events, 8 groups and 2 demo scenes. URP.
```

## Description

```text
Bring your farm to life.

Farm Animals is a colorful low-poly pack of 35 rigged and animated animals for farm games, cozy countryside scenes and stylized worlds. Every animal is a ready prefab with its own Animator Controller: drop it into a scene and drive it with a Speed value and a few bool parameters.

KEY FEATURES

- 35 animals, each one skinned mesh with a Generic rig (17-30 bones) and a valid Generic avatar.
- 255 in-place animation clips at 30 fps.
- Farm mammals and pets walk and run; most animals also look around, call (bleat, moo, neigh, bark, meow, cluck, quack...) and react to a hit.
- Sheep, ram, lamb, goat, kid, pig and piglet can lie down, rest, sleep and stand up again, with the transitions set up in their controllers.
- 311 animation events (footsteps, calls, pecks, wing flaps...) received by a small FarmAnimalEvents component and re-raised as C# events for your sounds and effects.
- 21 colour variants as ready prefabs: three each for sheep, ram, lamb, goat, kid, pig and piglet.
- 8 composition prefabs: Pasture, Stable, Sheep Flock, Pigsty, Barnyard, Pond, Garden, Orchard.
- 2 demo scenes on floating islands with a demo script that cycles the clips or lets the animals wander.

WHAT'S INSIDE

Livestock (13): cow, calf, bull, horse, foal, donkey, sheep, lamb, ram, goat, kid, pig, piglet.
Birds (10): hen, rooster, chick, turkey, duck, duckling, goose, pigeon, sparrow, crow.
Pets (4): dog, puppy, cat, kitten.
Small animals (5): fox, rabbit, hedgehog, mouse, frog.
Insects (3): bee, butterfly, ladybug (shown larger than life so they read on a game camera).

SCOPE

This is an animated art pack, not a farming system: AI, needs, economy, breeding, sounds and riding are not included. Clips are in place (no root motion). Lie down / stand up transitions exist only for the seven animals listed above; the dog has a sitting loop without a transition. Rabbit, hedgehog, mouse, frog and the insects have only two or three clips each. Only the sheep has a second level of detail. Source models are supplied as FBX; Blender files are not included. Supplied materials target URP.
```

## Technical Details

```text
ASSETS AND PREFABS
35 FBX models (one animal each), 35 animal prefabs, 21 colour variant prefabs and 8 composition prefabs that reuse the animal prefabs (Art/Prefabs/CMP). 64 prefabs in total.

POLYGON COUNT
406-2,424 triangles per animal, mean 1,438, total 50,330 across the 35 models at full detail (each counted once). Measured from the imported Unity meshes.
Livestock: 13 models, 1,504-2,424 triangles, 25,372 total.
Birds: 10 models, 406-1,442 triangles, 9,670 total.
Pets: 4 models, 1,406-1,924 triangles, 6,578 total.
Small animals: 5 models, 906-1,720 triangles, 5,936 total.
Insects: 3 models, 842-1,028 triangles, 2,774 total.

MESHES AND RENDERERS
Each animal is a single skinned mesh with one material. The mesh is assembled from intersecting low-poly parts.

LODS
Sheep only: LOD1 with 1,998 triangles (LOD0 2,366), set up as a LODGroup. The other animals have no LODs.

TEXTURES
56 PNG Base Color palette atlases, 256 x 256, RGB: one per animal plus 21 colour variants. Point filtering, no mipmaps, uncompressed. No normal, metallic, roughness, occlusion or emission maps.

MATERIALS AND SHADERS
56 materials using Universal Render Pipeline/Lit (GPU instancing enabled).
Demo only: 5 materials (4 URP/Lit and 1 sky material using the included URP shader FarmAnimals/Demo/URP Gradient Sky), 14 generated mesh assets (islands, cloud) and 1 URP Volume profile.

UVS
One UV channel per mesh, laid out on the palette atlas. No lightmap UVs.

RIGGING AND ANIMATIONS
Generic rig and Generic avatar per animal, 17-30 bones; bones stay visible in the hierarchy for attachments. The animals that sleep, and several others, have eye bones used to close the eyes.
255 animation clips (179 looping, 76 one-shot), 30 fps, in place, stored inside the FBX files:
Cow (10): Idle, Walk, Run, Drink, Eat, Graze, Hit_React, Idle_Look, Moo, Tail_Swish.
Calf (6): Idle, Walk, Run, Hit_React, Idle_Look, Moo.
Bull (7): Idle, Walk, Run, Bellow, Hit_React, Idle_Look, Paw_Ground.
Horse (7): Idle, Walk, Run, Graze, Hit_React, Idle_Look, Neigh.
Foal (7): Idle, Walk, Run, Hit_React, Idle_Look, Neigh, Trot.
Donkey (7): Idle, Walk, Run, Bray, Graze, Hit_React, Idle_Look.
Sheep (11): Idle, Walk, Run, Lie_Down, Lie_Idle, Stand_Up, Sleep, Bleat, Graze, Hit_React, Idle_Look.
Lamb (11): Idle, Walk, Run, Lie_Down, Lie_Idle, Stand_Up, Sleep, Bleat, Hit_React, Idle_Look, Play_Hop.
Ram (11): Idle, Walk, Run, Lie_Down, Lie_Idle, Stand_Up, Sleep, Bleat, Graze, Hit_React, Idle_Look.
Goat (11): Idle, Walk, Run, Lie_Down, Lie_Idle, Stand_Up, Sleep, Bleat, Browse, Hit_React, Idle_Look.
Kid (11): Idle, Walk, Run, Lie_Down, Lie_Idle, Stand_Up, Sleep, Bleat, Hit_React, Idle_Look, Play_Hop.
Pig (11): Idle, Walk, Run, Lie_Down, Lie_Idle, Stand_Up, Sleep, Hit_React, Idle_Look, Oink, Root.
Piglet (11): Idle, Walk, Run, Lie_Down, Lie_Idle, Stand_Up, Sleep, Hit_React, Idle_Look, Oink, Root.
Hen (9): Idle, Walk, Run, Cluck, Flap, Hit_React, Idle_Look, Peck, Sleep.
Rooster (8): Idle, Walk, Run, Crow, Flap, Hit_React, Idle_Look, Sleep.
Chick (9): Idle, Walk, Run, Flap, Hit_React, Idle_Look, Peck, Peep, Sleep.
Turkey (9): Idle, Walk, Run, Display, Flap, Gobble, Hit_React, Idle_Look, Sleep.
Duck (9): Idle, Walk, Run, Flap, Hit_React, Idle_Look, Quack, Sleep, Swim.
Duckling (9): Idle, Walk, Run, Flap, Hit_React, Idle_Look, Peep, Sleep, Swim.
Goose (9): Idle, Walk, Run, Flap, Graze, Hit_React, Honk, Idle_Look, Sleep.
Pigeon (7): Idle, Coo, Fly, Hit_React, Idle_Look, Peck, Sleep.
Sparrow (7): Idle, Hop, Chirp, Fly, Hit_React, Idle_Look, Sleep.
Crow (7): Idle, Walk, Caw, Fly, Hit_React, Idle_Look, Sleep.
Dog (7): Idle, Walk, Run, Bark, Hit_React, Idle_Look, Sit_Idle.
Puppy (7): Idle, Run, Bark, Hit_React, Idle_Look, Play_Bow, Trot.
Cat (6): Idle, Walk, Run, Hit_React, Idle_Look, Meow.
Kitten (7): Idle, Walk, Run, Hit_React, Idle_Look, Meow, Pounce.
Fox (6): Idle, Walk, Run, Hit_React, Idle_Look, Yip.
Rabbit (3): Idle, Hop, Nibble.
Hedgehog (3): Idle, Walk, Curl_Up.
Mouse (3): Idle, Scurry, Nibble.
Frog (2): Idle, Jump.
Bee (2): Fly, On_Flower.
Butterfly (2): Fly, Perch_Idle.
Ladybug (3): Idle, Crawl, Fly.
311 animation events in the clips; FarmAnimalEvents receives them.
35 Animator Controllers: Locomotion blend tree by the float "Speed" for animals that walk or run, plus one bool parameter per extra clip. Lie_Idle and Sleep go through Lie_Down and Stand_Up where these exist.

COLLIDERS
One CapsuleCollider per animal prefab, fitted to the rest pose; it does not follow the animation.

SCALE AND SETUP
1 unit = 1 m, Y up, the animals face +Z, pivot on the ground. Proportions are stylized (big heads). Insects are enlarged. Prefab names use the FMS_ prefix.

DEMO AND SCRIPTS
Demo_FarmAnimals_Showcase.unity and Demo_FarmAnimals_Compositions.unity (Demo/Scenes); press Play to see the animations.
FarmAnimalEvents (runtime, assembly FarmAnimals.Runtime): receives the clip events and raises C# events.
FarmAnimalDemo (demo only, assembly FarmAnimals.Demo): cycles the clips, wanders or patrols. Not needed in a game.

COMPATIBILITY AND DEPENDENCIES
Created in Unity 6000.3.10f1 with Universal Render Pipeline 17.3.0. URP is required for the supplied materials. No other packages. Other Unity versions, Built-in and HDRP are not supported or tested; player builds and mobile performance have not been tested.

PACKAGE SIZE
Test export of Assets/FarmAnimals: 13,099,951 bytes (12.5 MiB).
```

## Release Notes

```text
Version 1.0.0:
- 35 rigged low-poly animals with 35 prefabs and 21 colour variant prefabs.
- 255 in-place animation clips, 311 animation events, 35 Animator Controllers.
- FarmAnimalEvents component for clip events.
- 8 composition prefabs and 2 demo scenes.
```

## Changelog

```text
1.0.0
- First release: 35 rigged and animated animals, 255 clips, 21 colour variants, 35 Animator Controllers, 8 compositions, 2 demo scenes, FarmAnimalEvents.
```

## Compatibility

```text
Unity 6000.3.10f1, Universal Render Pipeline 17.3.0. URP is required. Built-in and HDRP are not supported. Other Unity versions and player builds have not been tested.
```

## Dependencies

```text
Universal Render Pipeline (com.unity.render-pipelines.universal 17.3.0 in the authoring project) for the supplied materials and the demo post-processing. No other packages, no third-party assets. The animal prefabs need only the FarmAnimalEvents script included in the pack; the demo script is optional.
```

## AI Disclosure

```text
AI tools were used to create content of this package.
- Anthropic Claude (Claude Code) wrote the Python scripts that build the 3D models, rigs, animation clips, palette textures and colour variants in Blender, the C# scripts (FarmAnimalEvents, FarmAnimalDemo), the demo sky shader and the Unity import and scene tooling.
- Concept reference images for the models were made with an AI image generator. They are not included.
- OpenAI Codex made one sitting-dog reference model that is not included.
- The store icon, screenshots and video are renders of the included models in Unity; Claude wrote the scripts that capture them and add the title to the card and cover.
Changes after generation: the publisher reviewed renders and animation previews over several rounds and asked for corrections, which were made in the scripts: poses and walk cycles were reworked, floating and ground penetration were measured and fixed, weak clips were removed, animals were merged into single skinned meshes, and colour variants and lie-down transitions were added.
```

## Third-Party Content

```text
None. The package contains no third-party models, textures, code, fonts or audio.
```

## Submission Notes

```text
This is a resubmission after the rejection for "too simple" and "generated content". Changes since that submission:
- animation clips raised from 113 to 255; run, look-around, call and hit-reaction clips added to most animals, and lie down / sleep / stand up added to seven animals;
- every animal is now a single skinned mesh (before, 29 of them were made of 16-33 separate renderers);
- 21 colour variant prefabs added; the sheep has an LOD1;
- walk cycles and many poses reworked, ground contact checked on every clip;
- weaker lying poses removed;
- AI usage is described in detail in the AI disclosure.
The prefabs carry one small runtime component, FarmAnimalEvents, which receives the clips' animation events.
```

## Media

Re-made on 2026-12-04 from the reworked models; the file list is in Media/README.md. Screenshots carry no text, the icon and social image carry no text, card and cover carry only the title and one tagline (STORE-12). Video: 60 s trailer and a copy under 9 MB for the portal. Not uploaded to the portal; not independently reviewed.

## Publication fields still awaiting publisher data

Price confirmation (14.99 USD proposed), publisher website and documentation link, publisher logo, the owner's own edit of Description and AI Disclosure. Clean-project import, Asset Store Validator and the final .unitypackage are still to be done. See PUBLISHER_NOTES.md.
