# Farm Machinery Lite — карточка для Asset Store (Publisher Portal), v2

**Единственная актуальная карточка Lite.** Обновлено: 2026-12-03, после отказа 2026-12-02 (§1.1.a «Package is too
simple», §1.6.a «Generated content»). Числа сверены с файлом `.work/export/FarmMachinery_Lite_1.0.0.unitypackage`
(sha256 `418bb3459ea22be017c896654a24545191b505805f4f828ccc547f0e9e29ba39`). Прежняя карточка (2026-11-26) — в git
(`94e3ffb`). Блоки «КОПИРОВАТЬ» вставляются в портал; поля с ⚠ сверить с живой формой.

**Перед отправкой обязательно:** владелец лично читает и редактирует Description, AI description и Submission notes
(§3.1.a: чисто AI-описания могут отклонить). Все три черновика написаны AI.

---

## 1. Package name — КОПИРОВАТЬ

```
Farm Machinery Lite - Animated Tractors
```

39 символов: поле портала обрезало прежнее название «…Drivable Low Poly Tractors» (48 символов).

## 2. Category — ⚠ выбрать в живой форме

`3D / Vehicles / Land` (решение владельца 2026-11-25).

## 3. Keywords — КОПИРОВАТЬ (⚠ лимит)

```
low poly, farm, tractor, trailer, plough, agriculture, vehicles, drivable, animated, machinery, hitch, stylized, LOD, URP
```

## 4. Summary — КОПИРОВАТЬ (⚠ лимит)

```
Animated, drivable low poly farm machinery: 26 animation clips, 2 tractors, 6 implements, 3 trailers, 2 attachments, coupling scripts and LODs. URP.
```

## 5. Description — КОПИРОВАТЬ (после правки владельцем)

```
Animated low poly farm machinery that works: drive a tractor, back up to an implement, couple it, lift it and run it.

26 ANIMATION CLIPS, READY WITHOUT CODE
13 animated prefabs with Animator Controllers, all clips loop:
- Both tractors: driving wheels and beacon, steering, rear linkage, cab door
- Reversible plough turning over; seeder markers and seed bin lid; sprayer booms folding
- Disc mower: cutter bar folding and discs spinning; disc harrow wings on telescopic rams
- Tipping trailer raising its body; tank trailer hatch and outlet lever
- Quick hitch latches; front ballast slabs being taken off
- Rolling loops for the plough, seeder, sprayer, harrow, cultivator and the three trailers
An animation showcase scene with a camera tour is included.

TRACTORS (2)
- Cab tractor with a seat, steering wheel and dashboard behind transparent glass, steering front wheels, opening door, three-point linkage with hydraulic struts
- Articulated four-wheel tractor on dual wheels with steering rams, front and rear linkage

IMPLEMENTS (6)
Reversible plough with a turnover beam, seeder with folding markers and an opening seed bin, sprayer with folding booms, disc mower with a folding cutter bar and five spinning discs, disc harrow with folding wings and spinning disc gangs, cultivator with a cage roller and depth wheels.

TRAILERS (3) AND ATTACHMENTS (2)
Tipping trailer with a telescopic ram, flatbed with removable cargo, tank trailer with opening hatch and outlet, quick hitch with latches, front ballast with removable slabs.

PLAYABLE DEMO AND SCRIPTS
Demo_Playground lets you drive three tractors with the keyboard, couple implements and trains of trailers, raise the linkage, turn the plough over, tip a load, fold booms and wings. The C# scripts are included: driving without rigidbody physics, linkage, coupling, mechanisms, telescopic rams and a demo controller. Controls use the Input System if the project has it, otherwise the built-in Input Manager.

ALSO INCLUDED
- Red, Green and Blue prefabs of both tractors; work poses of the sprayer, mower and harrow; grain load and cargo load variants
- 3 composition prefabs
- 4 demo scenes: playable demo, animation showcase with a camera tour, farm field with a camera tour, catalogue

TECHNICAL DETAILS
- 13 unique machines (13 FBX), 22 item prefabs, 3 compositions, 19 playable prefabs, 13 animated prefabs
- Triangles (LOD0): 892 to 10,564 per machine, 65,872 for the 13 machines; the grain and cargo loads add 44 and 1,920
- LOD Group with LOD0 and LOD1 on all 13 machines (LOD1 33,892 triangles in total)
- 3 colour atlases 256x256, point filtering; 3 URP Lit atlas materials and 1 transparent URP Lit glass material
- Box Colliders: 24 on the 13 machine prefabs (two or three on the long machines)
- Scale 1 unit = 1 metre, Y up
- Made in Unity 6000.3.10f1 with URP 17.3. Built-in Render Pipeline and HDRP are not supported
- Demo-only assets (island ground, fields, road, grass, clouds, sky, 2 small shaders) are not counted as products

LIMITATIONS
The scripts are meant for demos and prototypes: there is no wheel physics, terrain following, soil or crop simulation, inventory, saving, characters or sound. Colliders do not follow moving parts. The cab interiors are simple.

No other Asset Store package is required.
```

## 6. Key features (если есть поле) — КОПИРОВАТЬ

```
- 26 animation clips on 13 animated prefabs, usable without code
- Drivable demo: couple implements and trailer trains, lift the linkage, run the mechanisms
- Reversible plough, telescopic tipping ram, folding booms and wings, spinning discs
- Cabs with interior behind transparent glass; an articulated tractor on dual wheels
- LOD1 and compound box colliders
- C# scripts included, Unity 6000.3, URP
```

## 7. Technical details — поля формы

| Поле | Значение | Как проверено 2026-12-03 |
|---|---|---|
| Unique assets | 13 машин, 13 FBX | `.work/ImportCheck_FarmMachinery.md`, список пакета |
| Prefabs | 22 товарных (13 базовых + 4 цвета + 3 позы + 2 груза), 3 CMP, 19 Playable, 13 Animated; плюс 11 демо-префабов; всего 68 `.prefab` | список пакета |
| Triangles LOD0 | 892 (ATT-01) … 10 564 (TRC-02); сумма 65 872; средняя 5 067; грузы +44 и +1 920 | сумма по LODGroup в Unity |
| LOD | 13 из 13; LOD1 33 892 (51 %), без грузов, стекло кабин входит в оба уровня; LOD1 строится build-скриптами без Decimate | LODGroup в Unity; `build.py` |
| Textures | 3 PNG 256×256 + 3 демо | файлы пакета |
| Materials | 3 атласных + 1 стекло (URP/Lit); 5 демо | файлы пакета |
| Colliders | 24 BoxCollider на 13 базовых префабах | Unity |
| Animation | 26 клипов машин + 2 тура камеры; 15 контроллеров | `FarmMachineryPlayQA.Clips()`: шов 0,00, пропавших путей 0 |
| Scripts | 10 C# + 1 asmdef (`FarmMachinery.Runtime`) | пакет |
| Shaders | 2, только демо (небо, облака) | пакет |
| Scenes | 4, в каждой одна включённая камера | `RenderScene`, Play Mode |
| Package | 3 705 330 байт, 165 файлов, всё внутри `Assets/FarmMachinery`; экспорт `ExportPackage` без `IncludeDependencies` | распаковка архива |
| Asset Store Validator | 12.0.6, 3D, UnityPackage, `Assets/FarmMachinery/Lite`: 37 Pass, 0 Warning, 0 Fail | `.work/export/qa/validator_lite.txt` (проект разработки) |
| Dependencies | только URP (core, universal) | `CheckShippedDependencies` |
| Clean import (с Input System) | 165 файлов, 68/68 префабов, 4 сцены, ошибок 0, missing scripts 0, розовых 0 | `.work/export/qa/FM_Lite/check.txt` |
| Clean import (без Input System, старый Input Manager) | ошибок компиляции и проверки 0 | `.work/export/qa/FM_NoInputSystem/check.txt` |
| Play Mode (обычный редактор, чистый проект) | 4 сцены, по одной камере, magenta 0; в Playground плуг сцеплен, ошибка 0,0 мм. В логе 4 исключения `UnityEditor.Search` (индексация редактора, не пакет) | `.work/export/qa/FM_Lite/play.txt`, `qa/logs/FM_Lite_play.log` |

## 8. Price

`Free` (решение владельца 2026-11-25).

## 9. Version / Release notes — КОПИРОВАТЬ

`1.0.0` (пакет не публиковался).

```
Version 1.0.0 - first release.
- 13 low poly farm machines with moving parts: 2 tractors, 6 implements, 3 trailers, 2 attachments
- Playable demo with C# scripts for driving, coupling and mechanisms
- 13 animated prefabs with 26 animation clips
- LOD1 and box colliders on all machines
- 4 demo scenes
- Unity 6000.3.10f1, URP 17.3
```

## 10. Compatibility — КОПИРОВАТЬ

```
Made in Unity 6000.3.10f1. Requires the Universal Render Pipeline (URP) 17.3. Built-in Render Pipeline and HDRP are not supported.
Tested with Unity 6000.3.10f1 and URP 17.3.0: clean import of the final package into a new URP project with the Input System (demo scenes in Editor Play Mode on Windows) and into one without it (compiles, scenes open and render).
```

## 11. Support / Publisher — ⚠ владелец

Поддержка — через профиль издателя; документация `Assets/FarmMachinery/Lite/Documentation/README_Lite.txt`.
§4.1.a требует действующий e-mail и поддерживаемый сайт издателя: сайта в репозитории нет.

## 12. Created with AI: да. AI description — КОПИРОВАТЬ (после правки владельцем; ⚠ лимит поля)

```
AI tools used and what they produced:
- OpenAI image generation (ChatGPT / gpt-image, run through OpenAI Codex): one reference image for 12 of the 13 machines (the disc harrow was built from a written specification) and concept images for the demo scene layouts. These images guided shapes, proportions and colours. They are not included in the package and are not used as store images.
- Anthropic Claude (Claude Code agents): wrote the Blender Python scripts that build all 3D models and palette textures, the Unity editor scripts that build prefabs, animation clips and demo scenes, and the runtime C# scripts included in the package; rendered the store images and video in Unity; drafted this listing and the documentation. AI agents also compared model renders with the references and reviewed the package.
- No AI image-to-3D or text-to-3D generator was used.

What was done beyond the generated reference images:
- Every machine is a separate 3D mesh built by a script at metre scale, with defined pivots and a flat-colour palette texture. The generated images are not used as geometry or textures.
- In this revision all 13 machines were rebuilt or extended. The large tractor is now an articulated tractor on dual wheels and the plough is now a reversible plough; these two no longer follow their reference images. The mower, quick hitch and front ballast were rebuilt; the other machines got new working parts and details, and both cabs got an interior behind transparent glass.
- Moving parts have their own pivots: steering, linkages, hydraulic struts, telescopic rams, folding booms and wings, a tipping body, rotors and disc gangs, parking legs.
- Ten C# scripts make the machines drivable and couplable; 26 animation clips and 13 animated prefabs work without code.
- A second level of detail for all 13 machines is authored by the model scripts without automatic decimation; compound box colliders, composition prefabs and four demo scenes were assembled.

Store images and video: rendered in the Unity Editor from the included prefabs and demo scenes. Changes after rendering: resizing; the title on the card; the title and a short tagline on the cover and in the first two seconds of the video; triangle count labels on the two level of detail images; the icon is cropped, brightened by 6% and has "3D" and "LITE" labels. No generative AI was applied to these renders.
```

Доказательства (не для портала): C2PA-метаданные «ChatGPT / gpt-image» в 24 PNG `planning/FarmMachinery/references/` и
8 PNG `scenes/` (подпись криптографически не проверялась); у IMP-05 референса нет; роль Codex — `PIPELINE_STATE.md`
(журнал Э6, Э9); Blender-скрипты — `.work/models/FarmMachinery/*/notes.md` и сессия доработки 2026-12-03 (Claude);
runtime и editor C# — коммиты `e29f0a0` и `a97243d`; медиа — `FarmMachineryMedia.cs`, `Media/tools/compose_media.py`.

## 13. Media — `Media/final_v2/` (старый `Media/final` — исторический, не использовать)

| Поле портала | Файл | Размер |
|---|---|---|
| Icon | `01_Icon_160x160.png` (мастер `01_Icon_1024.png`) | 160×160, бейджи `3D` и `LITE` (решение владельца 2026-12-03, исключение из STORE-12) |
| Card | `02_Card_420x280.png` (мастер `02_Card_1260x840.png`) | только название |
| Cover | `03_Cover_1950x1300.png` | название + tagline |
| Social | `04_Social_1200x630.png` | без текста |
| Видео (первым) | `Media/alt/V1_Mechanisms_upload.mp4` (мастер `V1_Mechanisms.mp4`, в портал не грузить) | 1920×1080, 30 fps, 50 с, H.264 yuv420p, 8,5 МБ. Проверено владельцем 2026-12-03: 8,8 МБ загружается, 20,5 МБ — «Upload failed» на 99 % |
| Скриншоты, в этом порядке | `05_FieldWork`, `06_Articulated`, `07_Cab`, `08_PloughTurnover`, `09_Tipping`, `10_Spraying`, `11_Mowing`, `12_DiscHarrow`, `13_Seeder`, `14_Trailers`, `15_Implements`, `16_Fleet`, `18_Colours`, `19_Catalog` | 2400×1600, без текста |
| | `20_LOD_CabTractor`, `21_LOD_LargeTractor` (только метки треугольников) | 2400×1600 |

Всего 16 скриншотов. ⚠ Если портал ограничит число слотов, выпадают по очереди: 19, 21, 15, 10. Реестр
`Media/media-manifest_v2.json`, обзор `Media/FINAL_CONTACT_SHEET_v2.jpg`. Воспроизведение: Play Mode на
Demo_Playground — `FarmMachineryMedia.RenderStills`, `.RenderSegment(0…17)`; Edit Mode — `.RenderNeutral`; затем
`python Media/tools/compose_media.py` и `… video <папка кадров>`.

## 14. Submission notes (команде проверки) — КОПИРОВАТЬ (после правки владельцем)

```
Changes since the previous submission (rejected 2026-12-02):
- Added ten runtime scripts and a playable demo scene: drive three tractors, couple implements and trailer trains, use the linkage and all mechanisms.
- Rebuilt or extended all 13 machines: cab interiors behind transparent glass, an articulated tractor on dual wheels, a reversible plough, new mower, quick hitch and front ballast, working hydraulics, folding and rotating parts.
- Added 13 animated prefabs with 26 animation clips, an animation demo scene and camera tours.
- LOD1 on all 13 machines, authored without automatic decimation; compound box colliders.
- Replaced all store images with renders made in the Unity Editor, removed feature text, feature badges and the generated icon artwork (the icon carries only the "3D" and "LITE" labels), and added a video of the mechanisms.
- Rewrote the AI description to name the tools, the generated content and the work added on top.
```

---

# Вопросы владельцу (не вставлять в портал)

1. Через какой продукт шла генерация изображений: ChatGPT, встроенный генератор Codex или API? Метаданные называют
   ChatGPT / gpt-image.
2. Подавались ли в генератор чужие изображения? В манифестах таких входов нет.
3. Проверял или правил ли кто-то из людей модели, текстуры, сцены или код лично? Сейчас ничего о ручной работе не
   заявлено.
4. Использовались ли AI-инструменты вне репозитория (апскейл, обработка картинок, перевод)?
5. Называть ли версии моделей Claude?
6. Лично отредактируете Description, AI description и Submission notes?
7. Сайт и публичный e-mail издателя (§4.1.a).
8. Личная приёмка нового вида моделей, управления в демо и ролика.

# Не готово / не проверено

1. Управление клавиатурой руками не проверялось: Play Mode проверки вызывают те же компоненты из кода.
2. Независимое QA новой сессией (STORE-18) не проводилось: этот цикл делала и проверяла одна сессия.
3. Player build, другие версии Unity и URP.
4. Живая форма Publisher Portal: лимиты текстов и числа скриншотов.
5. Решение ревьюера по §1.1.a / §1.6.a не прогнозируется.
