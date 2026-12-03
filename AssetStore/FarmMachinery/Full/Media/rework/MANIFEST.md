# Farm Machinery Full — media manifest (rework, 2026-12-03)

Raw Unity renders after the Full model rework; the upload set in `../final/` is made from them by
`AssetStore/FarmMachinery/Media/layout/build_media_full.py`. Frames that contain Lite machines show their pilot state and
are re-rendered after the Lite rework is merged. No generated imagery.

Stills: `Unity -batchmode -quit -executeMethod FarmMachinery.Editor.FarmMachineryFullMedia.RenderStills`; each file is the
render of layout `planning/FarmMachinery/layouts/<layout>.txt`, camera = the shot named after the layout name.
Details: `FM_DETAILS=<dir> Unity ... -executeMethod FarmMachinery.Editor.FarmMachineryFullMedia.RenderDetails`; cameras
placed at machines of the shipped Demo_Harvest (scene not saved). No processing after Unity in `stills/` and `details/`.

| File | Source |
|---|---|
| stills/Card_Full_Card.png | layout Card_Full |
| stills/Catalog_06_Full_Sheet.png | layout Catalog_06_Full |
| stills/Catalog_08_ColourVariants_Sheet.png | layout Catalog_08_ColourVariants |
| stills/Catalog_08_Poses_Sheet.png | layout Catalog_08_Poses |
| stills/Catalog_09_Technical_Sheet.png | layout Catalog_09_Technical |
| stills/Catalog_11_Harvest_Sheet.png | layout Catalog_11_Harvest |
| stills/Catalog_12_Compositions_CMP_01.png | layout Catalog_12_Compositions |
| stills/Catalog_12_Compositions_CMP_02.png | layout Catalog_12_Compositions |
| stills/Catalog_12_Compositions_CMP_03.png | layout Catalog_12_Compositions |
| stills/Catalog_12_Compositions_CMP_04.png | layout Catalog_12_Compositions |
| stills/Catalog_12_Compositions_CMP_05.png | layout Catalog_12_Compositions |
| stills/Catalog_13_Materials_Close.png | layout Catalog_13_Materials |
| stills/Catalog_13_Materials_Models.png | layout Catalog_13_Materials |
| stills/Cover_Full_Cover.png | layout Cover_Full |
| stills/Hero_Full_Hero.png | layout Hero_Full |
| stills/Hero_Full_Social.png | layout Hero_Full |
| stills/Icon_Full_Icon.png | layout Icon_Full |
| details/baler.png | Demo_Harvest |
| details/beauty.png | Demo_Harvest |
| details/cab.png | Demo_Harvest |
| details/forage.png | Demo_Harvest |
| details/header.png | Demo_Harvest |
| details/overview.png | Demo_Harvest |

Video `FarmMachinery_Full_animations.mp4` (48 s, 1920×1080, 30 fps): the 12 animated Full prefabs one after another on the
field of Demo_HarvestPlay, posed only by their shipped clips (Work at normal speed, Cycle at double speed):
`FM_FRAMES=<dir> Unity -batchmode -quit -executeMethod FarmMachinery.Editor.FarmMachineryFullMedia.AnimationShowcase`,
encoded with the ffmpeg line below.

Video `FarmMachinery_Full_mechanisms.mp4` (40 s, 1920×1080, 30 fps): scripted Play Mode run of Demo_HarvestPlay and
Demo_FullYard, one JPG per frame:
`FM_FRAMES=<dir> Unity -batchmode -executeMethod FarmMachinery.Editor.FarmMachineryFullMedia.Video` (without -quit), then
`ffmpeg -framerate 30 -i <dir>/f%05d.jpg -c:v libx264 -pix_fmt yuv420p -crf 25 -preset slow -movflags +faststart <out>.mp4`.
Only H.264 encoding after Unity.
