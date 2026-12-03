# Farm Processing — карточка для Asset Store (Publisher Portal), v2

**Единственная актуальная карточка пака.** Обновлено: 2026-12-03, после повторного независимого QA (вердикт: release candidate), по финальному экспорту `AssetStore/FarmProcessing/Release/FarmProcessing_1.0.0.unitypackage` (ветка Farm-Processing, коммит `191094f`). Числа сверены лидом с содержимым этого файла. Блоки «КОПИРОВАТЬ» вставляются в портал. Поля с ⚠ сверить с живой формой. Прежняя версия карточки (2026-11-23) — в git (`eb7f94b`).

**Перед отправкой обязательно:** по 3.1.a («Submissions with purely AI-generated descriptions can be rejected») владелец лично читает и редактирует Description и AI description — оба черновика написаны AI.

---

## 1. Package name — КОПИРОВАТЬ

```
Farm Processing - Low Poly Workshops & Production Props
```

## 2. Category — ⚠ выбрать в живой форме

`3D > Props > Interior` (предложение).

## 3. Keywords — КОПИРОВАТЬ (⚠ лимит)

```
low poly, farm, workshop, food processing, production, press, cheese, juice, bakery, props, animated, modular, stylized, URP
```

## 4. Summary — КОПИРОВАТЬ (⚠ лимит)

```
Low poly farm workshop kit: 12 animated production stations, 18 tools, 18 food products, 12 furniture and 12 modular pieces, 8 composition prefabs. URP.
```

## 5. Description — КОПИРОВАТЬ (после правки владельцем)

```
A low poly kit for farm food-processing workshops: cheese and butter, juice, flour, jam and dried fruit, bread, seed oil, smoked food and honey.

PRODUCTION STATIONS (12)
Cheese vat, lever cheese press, butter churn, fruit crusher, basket juice press, millstone mill, jam kettle, drying rack, bread oven, auger oil press, smoker, honey extractor.
The three presses are different machines: the cheese press works with a lever and a hanging stone, the juice press with a nut screwed down a central rod, the oil press with a horizontal screw and a flywheel.

ANIMATIONS
12 animated station prefabs and 16 animation clips: stirring, pressing, grinding, churning, sliding trays and racks, oven and smoker doors (with separate open and close clips), the honey extractor. Moving parts are separate objects. No runtime scripts are needed.

ALSO INCLUDED
- 18 processing tools
- 18 processed products and ingredients
- 12 furniture pieces
- 12 modular workshop pieces: floors, walls, window and door walls, door, posts, beam, roof panel, partition, shelf (plus a plain floor version)
- 8 composition prefabs: dairy, juice, grain, jam and drying, bakery, seed oil, smokehouse, honey
- 3 demo scenes with a camera tour in Play mode: assembled workshop, compositions, catalogue

TECHNICAL DETAILS
- 72 unique items; 73 FBX files; 93 prefabs (73 item prefabs, 12 animated stations, 8 compositions)
- Triangles (LOD0): 28 to 3,992 per item, 65,544 for all 73 item prefabs, 898 on average
- Stations 1,448 to 3,992; tools 164 to 1,996; products 160 to 1,504; furniture 412 to 1,244; modular pieces 28 to 784
- LOD Group with LOD0 and LOD1 on the 12 stations (LOD1 19,848 triangles in total, about 66% of their LOD0)
- 44 Base Color palette textures, 256x256 PNG, point filtering; no other texture maps
- 44 URP Lit model materials and 2 demo backdrop materials
- UV0 only; no rigs or skinned meshes
- 77 Box Colliders on the 73 item prefabs: one on most, four on the lever cheese press, two on the smoker (one of them on its door, following the animation). The other colliders do not follow moving parts
- No scripts and no custom shaders
- Scale 1 unit = 1 metre, Y up
- Made in Unity 6000.3.10f1 with URP 17.3. Built-in Render Pipeline and HDRP are not supported

LIMITATIONS
This is an art pack. It has no production logic, inventory, recipes, economy, saving, characters or fluid simulation. Liquids in the animations are simple meshes that are switched on and off.

No other Asset Store package is required.
```

## 6. Key features (если есть поле) — КОПИРОВАТЬ

```
- 12 processing stations with separate moving parts, LOD1 and 16 animation clips
- Three distinct presses: lever, basket screw and horizontal auger
- 18 tools, 18 products, 12 furniture pieces, 12 modular pieces
- 8 composition prefabs and 3 demo scenes
- 256x256 palette textures, URP Lit materials, no scripts
```

## 7. Technical details — поля формы

| Поле | Значение | Как проверено 2026-12-03 |
|---|---|---|
| Unique assets | 72 (+1 вариант пола `MOD_02_Plain`) | `.work/ImportReport_FarmProcessing.txt` |
| FBX | 73 | счёт файлов |
| Prefabs | 93 = 73 + 12 Animated + 8 CMP | счёт файлов |
| Triangles LOD0 | 28 (MOD_06) – 3 992 (STA_05); сумма по 73 префабам 65 544; среднее 898 | пересчёт по ImportReport; STA_05 совпал с мешами в Unity |
| LOD | 12 LOD Group; LOD1 19 848 из 29 914 (≈66 %; по станциям 56–87 %); 0.25 / 0.015; Decimate не используется ни на одной станции (STA_02/05/10/11 — авторские части в build-скриптах, 8 остальных — `_common/build_lod1_clean.py` + `lod1_clean.py`, снятие фасок) | ImportReport; суммы по мешам LODGroup в Unity: 29 914 / 19 848 |
| Textures | 44 PNG 256×256, point, все уникальны по байтам | md5, `.meta` |
| Materials | 44 модельных + 2 демо; шейдер только URP/Lit | файлы + Unity |
| UV / skins | 175 мешей: UV0 175, UV1 0, skinned 0 | Unity |
| Colliders | 77 BoxCollider на 73 префабах: STA_02 — 4 на корне; STA_11 — 0.906×1.800×0.829 на корне и 0.674×0.670×0.139 на дочернем объекте двери (следует анимации); остальные по одному; MeshCollider 0 | текст префабов + Unity |
| Animation | 16 клипов станций (12 loop, 4 once), 12 контроллеров; 3 тура камер + 3 контроллера | файлы + Unity |
| Scripts / shaders / asmdef | 0 / 0 / 0 | счёт файлов |
| Scenes | 3: Demo_Catalog, Demo_Compositions, Demo_WorkshopCourtyard; по одной MainCamera | Unity + Play |
| Dependencies | только URP (AssetDatabase.GetDependencies: 4 файла пакета URP вне папки) | Unity |
| Unity / URP | 6000.3.10f1 / 17.3.0 | проект |
| Package size | `.unitypackage` 3 888 611 байт (3,89 МБ), 318 записей, sha256 `1cca8332345253f16c8a0df5ffd995735b51c5b1b9753d4505e4b20f618e29fb`. Экспорт только `Recurse`, без Include Dependencies (иначе тянет файлы пакета URP). Папка на диске 9 222 328 байт | финальный экспорт QA, sha256 перепроверен лидом |
| Asset Store Validator | 12.0.6, 3D, UnityPackage: 37 Pass, 0 Warning, 0 Fail | `QA/Release/QA_REPORT_2.md`, чистый проект |
| Bounds, изменённые по QA | TOL_15 0.066×0.186×0.078 м; PRD_16 0.132×0.400×0.064; FUR_10 1.370×1.500×0.460, MOD_09 0.960×2.020×0.185, PRD_17 0.205×0.402×0.156 — размеры без изменений | `.work/handoff/unity.md`, ImportReport |
| Длиннейший путь | 82 символа | экспорт QA (лимит 150) |

## 8. Price — ⚠ решение владельца

Прежнее предложение: USD 19.99.

## 9. Version / Release notes — КОПИРОВАТЬ

`1.0.0` (пакет не публиковался).

```
Version 1.0.0 - first release.
- 72 low poly farm processing items as prefabs, plus a plain floor version
- 12 stations with LOD1, 12 animated station prefabs and 16 animation clips
- 8 composition prefabs
- 3 demo scenes with camera tours
- Unity 6000.3.10f1, URP 17.3.0
```

## 10. Compatibility — КОПИРОВАТЬ

```
Made in Unity 6000.3.10f1. Requires the Universal Render Pipeline (URP) 17.3. Built-in Render Pipeline and HDRP are not supported.
Tested with Unity 6000.3.10f1 and URP 17.3.0: clean import into an empty URP project, demo scenes in Editor Play Mode on Windows.
```

«Tested with» основано на чистом импорте финального файла (`QA/Release/QA_REPORT_2.md`). Player build и другие версии Unity не проверялись и не заявляются.

## 11. Support / Publisher — ⚠ владелец

Email `sergvved@gmail.com` (подтвердить, что публичный). 4.1.a: «Publishers have an active email address and an actively maintained website that shows relevant work and skill sets» — сайта в репозитории нет.

## 12. Created with AI: да. AI description — КОПИРОВАТЬ (после правки владельцем; ⚠ лимит поля)

```
AI tools used and what they produced:
- OpenAI image generation (ChatGPT, gpt-image): one reference image for each of the 72 items, plus concept images for the workshop layout and the store page layout. These images guided shape, proportions and colours. They are not included in the package and are not used as store images.
- OpenAI Codex: wrote and revised Python scripts that build part of the 3D models in Blender, and the script code that brightens the store icon.
- Anthropic Claude: wrote Blender (Python) and Unity Editor (C#) scripts that build models, textures, prefabs, animation clips and demo scenes. In this revision Claude agents rebuilt the cheese press, juice press and oil press, corrected the smoker and other models, rebuilt the second level of detail, wrote the animation and video capture code, rendered the store images and video from Unity, and drafted the listing text and documentation.
- AI agents compared model renders with the reference images, reviewed the exported package and revised the scripts.
- No AI image-to-3D or text-to-3D generator was used.

What was done beyond the generated reference images:
- Each item is a separate 3D mesh built by a script at metre scale, with a defined pivot and a flat-colour palette texture. The generated images are not used as geometry or textures.
- The cheese press, juice press and oil press were rebuilt as three different mechanisms: a lever with a hanging weight, a basket with a central screw, and a horizontal auger with a flywheel. These three models no longer follow their generated reference images.
- The smoker door, handle, hinges and rack clearance were corrected, and its collider was split into a body box and a box that moves with the door.
- The brace of the modular door was corrected so that it lies flat in the door.
- The loops of the smoked fish and ham, the eye of the hook and the rail of the hook stand were corrected so that the items rest on the rail.
- The lever cheese press has four colliders fitted to its parts.
- The 12 stations have separate moving parts with their own pivots, 16 animation clips and 12 animated prefabs.
- The 12 stations have a second level of detail set up in LOD Groups. It is built by scripts without automatic decimation: for four stations the model scripts define separate simplified parts, for the other eight a script removes bevels.
- Item prefabs have URP materials and Box Colliders. Identical palette textures and materials were merged.
- Modular pieces, 8 composition prefabs and 3 demo scenes with camera tours were assembled from the items.

Store images and video: rendered in the Unity Editor from the included prefabs. Changes after rendering: resizing, brightness and colour adjustment with a soft radial lightening and slight reframing of the icon, the "3D" badge on the icon, the title on the card, cover and first two seconds of the video, stacking renders into one image, and triangle count labels on the level of detail image. No generative AI was applied to these renders.
```

Круг исправлений после QA (дверь, LOD1, подвесы, коллайдеры): факты — `.work/handoff/modeler.md` («QA FIX READY») и `unity.md`. Все роли этого цикла (лид, моделлер, Unity, медиа/тексты, QA) — агенты Anthropic Claude (Claude Code), подтверждено лидом по записям оркестрации.

Основания: C2PA в 72 референсах, концепте двора и 7 концептах кадров (ChatGPT / gpt-image; подпись криптографически не проверялась); `.work/models/Farm_Processing/_codex/`, `REVIEW_2026-11-14.md`; трейлеры коммитов; `.work/handoff/modeler.md` («Blender-скрипты написаны AI (Claude) в этой сессии»); задание координатора на этот цикл (кто переделывал прессы, писал анимационный код); медиа и тексты фазы B сделаны Claude. Подробный реестр фазы A: `PhaseA/02_AI_FACTS.md`.

## 13. Media — `Media/Final_v2/` (новые файлы; `Media/Final` не использовать)

| Поле портала | Файл | Размер |
|---|---|---|
| Icon | `01_Icon_160x160.png` | 160×160, осветлён кодом поверх Unity-рендера (`compose_media.py`, без генератора изображений), плашка `3D` в правом верхнем углу (решение владельца; статья поддержки об иконке: «should not contain text»). Вариант без плашки: `Media/alt/01_Icon_160x160_no_badge.png` |
| Card | `02_Card_420x280.png` | 420×280, только название |
| Cover | `03_Cover_1950x1300.png` | 1950×1300, название + tagline |
| Social | `04_Social_1200x630.png` | 1200×630, без текста |
| Видео (первым) | `V1_Mechanisms.mp4` | 1920×1080, 30 fps, 39 с, H.264, 46,9 МБ, без звука. Если портал отвечает «Upload failed» — совместимая копия `Media/alt/V1_Mechanisms_upload.mp4` (19,8 МБ, H.264 level 4.0, bt709, беззвучная AAC) |
| Скриншоты, в этом порядке | `05_Workshop` · `06_ThreePresses` · `07/08/09_Detail_*` · `10_JuiceCorner` · `11_DairyCorner` · `12_BakeryCorner` · `13_SmokeAndOil` | 2400×1600 |
| | `14_MovingParts_Presses` · `15_MovingParts_DoorsTrays` | 2400×1808 |
| | `16_LOD_JuicePress` (единственный кадр с метками) | 2400×1800 |
| | `17_Compositions` | 2418×1006 |
| | `18_ModularPieces` · `19_ModularBay` · `20–24_Catalog_*` · `25_FullCollection` · `26_Materials` | 2400×1600 |

Всего 22 скриншота. ⚠ Если портал ограничит число слотов, выпадают по очереди: 26, 25, 13, 09, 15, 18.

Все 27 файлов пересняты после исправлений по QA. Реестр: `Media/media-manifest_v2.json`; обзор: `Media/FINAL_CONTACT_SHEET_v2.jpg`. Видео можно загрузить файлом (mp4 ≤ 500 МБ по статье поддержки) или ссылкой YouTube/Vimeo.

Воспроизведение: Unity, меню `Tools/Farm Processing/Build All Scenes`, затем `FarmProcessingMediaCapture.Stills("")` и `.Video(0, 1170)` (раскладки `Assets/Editor/FarmProcessing/FarmProcessingShots.txt`, `FarmProcessingVideo.txt`); затем `python Media/tools/compose_media.py video <папка кадров>` и `python Media/tools/compose_media.py`. `Media/raw_v2/` — чистые рендеры без текста.

## 14. Submission notes (команде проверки) — КОПИРОВАТЬ (после правки владельцем)

Прежний отказ 2026-12-02: §1.1.a «Package is too simple», §1.6.a «Generated content».

```
Changes since the previous submission:
- Rebuilt the cheese press, juice press and oil press as three different machines and corrected the smoker.
- Added 12 animated station prefabs with 16 animation clips and camera tours in the demo scenes.
- Rebuilt the second level of detail of eight stations without automatic decimation.
- Corrected the modular door, the hanging items on the hook rail, and the colliders of the lever press and the smoker.
- Merged identical textures and materials (73 to 44 of each), removed an unused material and moved the media setup scene out of the package (3 demo scenes).
- Reworked the demo scene lighting and layouts.
- Replaced all store images with renders made in the Unity Editor and added a video of the mechanisms.
- Rewrote the AI description to name the tools, the generated content and the work added on top.
```

---

# Вопросы владельцу (не вставлять в портал)

1. Через какой продукт шла генерация изображений (ChatGPT, встроенный image_gen в Codex, API)? Метаданные называют ChatGPT / gpt-image.
2. Подавались ли в генератор чужие изображения? В манифестах таких входов нет.
3. Правил или проверял ли кто-то из людей модели, текстуры или сцены лично? Сейчас ничего о ручной проверке не заявлено.
4. Использовались ли AI-инструменты вне репозитория (апскейл, обработка картинок, перевод)?
5. Называть ли версии моделей (в трейлерах коммитов — Claude Opus 5.5 / Sonnet 5.5; версия Codex неизвестна)?
6. Лично отредактируете Description, AI description и Submission notes (3.1.a)?
7. Цена, категория, публичный email и сайт издателя (4.1.a).
8. Согласны ли на вид с переделанными прессами, анимациями и роликом? Лид принял их по рендерам и листам кадров, независимое QA проверило технически; ваша личная приёмка ещё не проведена.

# Не готово / не проверено

1. Живая форма Publisher Portal: лимиты текстов, ключевых слов, числа скриншотов, категория, требования к видео. Длины блоков сейчас: Summary 152 знака, Description ≈2 500, AI description ≈2 850.
2. Player build; другие версии Unity / URP; Mobile RP asset; игровая физика коллайдеров STA_02 и двери STA_11.
3. Решение ревьюера по §1.1.a / §1.6.a не прогнозируется.
4. При повторном экспорте брать только `Assets/FarmProcessing`: `Assets/MobileDependencyResolver`, `Assets/Resources`, `Assets/Editor` в пакет не должны попасть. Любая правка внутри пакета (включая документацию) требует нового экспорта, sha256 и чистого импорта.
5. Git: пак и тексты цикла закоммичены и запушены (`191094f`). Только локально: картинки и ролики доказательств QA, `Media/raw_v2/`, `Release/` (игнорируется git). `ProjectSettings/PackageManagerSettings.asset` переписан самим Editor — не коммитить.
