# Farm Machinery Full — media manifest (rework, 2026-12-03)

Raw Unity renders of the merged project (Full rework + Lite rework a97243d); the upload set in `../final/` is made from
them by `AssetStore/FarmMachinery/Media/layout/build_media_full.py`. No generated imagery.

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
| stills/Icon_Full_Icon.png | `FarmMachineryFullMedia.RenderIcon` (Demo_Catalog lighting, backdrop #173C45) |
| details/baler.png | Demo_Harvest |
| details/beauty.png | Demo_Harvest |
| details/cab.png | Demo_Harvest |
| details/forage.png | Demo_Harvest |
| details/header.png | Demo_Harvest |
| details/overview.png | Demo_Harvest |

## Video (`../video/`, 1920×1080, 30 fps)

Frames: `FM_FRAMES=<show> Unity -batchmode -quit -executeMethod FarmMachinery.Editor.FarmMachineryFullMedia.AnimationShowcase`
(16 animated prefabs, 12 Full and 4 Lite, on the field of Demo_HarvestPlay, posed only by their shipped clips, 2.9 s each);
`FM_FRAMES=<intro> Unity -batchmode -executeMethod ...FarmMachineryFullMedia.Intro` (without -quit; Play Mode: header
pick-up, then the view from the combine cab while driving); `...FarmMachineryFullMedia.Video` the same way for the
mechanisms video (Demo_HarvestPlay and Demo_FullYard).

`python ../../Media/layout/build_video_full.py <show> <intro> ../video/FarmMachinery_Full_mechanisms.mp4` makes
`FarmMachinery_Full_video.mp4` (59 s: 4.8 s montage cut from the showcase frames, 8 s opening, 46 s showcase; product name
and tagline on the first two seconds) and the two `_upload.mp4` copies under 9 MB for the portal.
The mechanisms master was encoded from its frames with
`ffmpeg -framerate 30 -i <dir>/f%05d.jpg -c:v libx264 -pix_fmt yuv420p -crf 25 -preset slow -movflags +faststart <out>.mp4`.
