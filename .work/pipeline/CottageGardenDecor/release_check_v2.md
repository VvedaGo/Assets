# Cottage Garden Decor 1.0.0 — независимая проверка релиза (Э14, QA v2)

Дата: 2026-12-04. Проверяла отдельная QA-сессия: пак она не строила, карточку не писала (STORE-18). Правок в паке, моделях и медиа нет.
Заменяет [release_check.md](release_check.md) (v1, 2026-11-26, исторический документ). Файлы v1 в `.work/release/` (`clean_DemoCottageGarden.png`, `clean_check/`, `logs/`) остались от v1. `CottageGardenDecor_1.0.0_files.txt` и `Validator_CottageGardenDecor.txt` перезаписаны данными v2.

Итог: **пакет готов к загрузке.** Экспорт чистый, импорт и Play Mode без ошибок, Validator 37/37 Pass, все числа в описаниях совпали с файлом. Остались текстовые расхождения в карточке (таблица Media, формулировка «60 models»). Это не портальные числа пака. Они правятся до заполнения портала, новый экспорт для них не нужен.

## 1. Экспорт

| Что | Результат |
|---|---|
| Команда | `AssetDatabase.ExportPackage(new[]{"Assets/CottageGardenDecor"}, ".work/release/CottageGardenDecor_1.0.0.unitypackage", ExportPackageOptions.Recurse)`. Только `Recurse`, без `IncludeDependencies`. Запуск из открытого Editor этого worktree (6000.3.10f1) после `AssetDatabase.Refresh()`, 2026-12-04 19:45 |
| Размер | **2 584 801 байт** (2,46 МиБ ≈ 2,6 МБ). Без сжатия в ассетах 4 743 587 байт. `gzip -t` OK |
| sha256 | `154949bc2e2a0ff879640f8bd8082ed8e96bde97d542159f52cb73ebb6db5d8d` → `.work/release/CottageGardenDecor_1.0.0.sha256` |
| Записи | 919 членов tar, 201 GUID-запись: 166 файлов + 35 папок. **Вне `Assets/CottageGardenDecor`: 0.** `.cs`: 0, `.dll`: 0 |
| Состав | .fbx 63, .prefab 76, .mat 8, .png 3, .anim 4, .controller 4, .unity 3, .shader 2, .asset 1, .txt 2 |
| Файл = диск | Список файлов пакета совпадает с `find Assets/CottageGardenDecor` (166 = 166) |
| Списки | `.work/release/CottageGardenDecor_1.0.0_files.txt` (GUID и путь), `.work/release/qa/package_listing.txt` (с размерами) |

⚠ Пак в git **не закоммичен**: в `Assets/CottageGardenDecor` изменены FBX и другие файлы рабочей копии. Экспорт снят с рабочей копии. После коммита sha256 останется прежним только при неизменных файлах. Любая правка внутри пака требует нового экспорта и нового круга QA.

## 2. Чистый импорт и Play Mode

Проект: `C:/Users/Sergv/AppData/Local/Temp/claude/7a0e116d5fa480c3/062772ef-7982-4023-bd79-41b214500eba/scratchpad/CGD_QA_2026-12-04`.
Создан командой `unity projects create`, Unity 6000.3.10f1, шаблон `com.unity.template.urp-blank`, URP 17.3.0, плюс `com.unity.pipeline` 1.0.1 для CLI. Открыт в обычном (не batch) Editor. Импорт — `AssetDatabase.ImportPackage(<этот файл>, false)`.
Скрипт проверки `Assets/QA_Only/Editor/CGDQA.cs` есть только в QA-проекте, вне папки пака. Asset Store Tools 12.0.6 скопированы туда в `Packages/` уже после проверки импорта.

| Проверка | Результат | Доказательство |
|---|---|---|
| Console от пака | **0 ошибок, 0 предупреждений** при импорте, открытии сцен, Play Mode и Validator | `qa/console_*.json` |
| Шум шаблона, отдельно | Было ещё до импорта: 7 ошибок (URP `Host type is not matching any asset type` для `AutodeskInteractiveTransparent.shadergraph` и `TraceVirtualOffset.urtshader`; VisualScripting `DirectoryNotFoundException` для YamlDotNet по длинному пути PackageCache). Повторяются после каждой перезагрузки домена. Ещё: curl offline (`cdp.cloud.unity3d.com`), `ObjectDisposedException` сервера CLI при перезагрузке домена, 2 предупреждения CS0184/CS0219 из QA-скрипта | `qa/console_before_import.json` |
| Компиляция | `scriptCompilationFailed = False`. Скриптов в паке нет | |
| Файлы после импорта | 166 файлов + 200 .meta в `Assets/CottageGardenDecor` | |
| Префабы | **76 из 76 загружаются** (`PrefabUtility.LoadPrefabContents`): 60 одиночных (STR 10, MOD 9, FLB 6, WTR 3, ORN 8, FUR 8, PLT 11, TOP 5), 3 Animated, 6 CMP, 7 Demo | `qa/prefabs.tsv` |
| Missing scripts / missing prefab / MonoBehaviour | 0 / 0 / 0 во всех префабах | |
| Материалы | Розовых 0, неподдерживаемых шейдеров 0, пустых слотов 0. У предметов только URP/Lit (`FMS_Garden_AtlasA` у 34 префабов, `AtlasF` у 26). Демо-шейдеры `CottageGardenDecor/Demo/Cloud` и `Gradient Sky`: supported, без ошибок | `qa/assets.txt` |
| Коллайдеры (STORE-22: включённые, активная иерархия) | 60 одиночных: **160** (155 Box, 5 Capsule, 0 Sphere, 0 Mesh) на **48** префабах. Без коллайдеров 12: 11 PLT и Pond_Water. Свои коллайдеры у подвижных частей: Gate_Leaf 1, Seat 2, Hanging 1. Проём деревянной арки между стойками 1,20 м, кованой — 1,21 м | `qa/prefabs_summary.txt` |
| LODGroup | **9** на одиночных префабах + 1 на Swing_Animated. Переходы 25 % / 1,5 % | |
| Animator | 0 на базовых префабах. 3 на Animated (root motion off, controller назначен) | |
| Корни префабов | Все 76 в identity | |
| Сцены | Demo_Catalog: 805 GO, 66 экземпляров (60 + 6 CMP), 66 меток TextMesh. Demo_Compositions: 592 GO, 6 CMP + модули. Demo_CottageGarden: 555 GO, 6 CMP + 3 Animated. В каждой: missing scripts 0, missing prefab 0, missing object refs 0 (обход SerializedProperty), розовых 0, **ровно 1 включённая камера с тегом MainCamera**, глобальный Volume `FMS_Garden_Look` | `qa/scene_*.txt` |
| Play Mode (не batch), Demo_CottageGarden | Тур камеры идёт: позиция (2.52, 17.41, −21.97) → (−1.10, 12.54, −19.14) → (−5.67, 2.54, −11.37) → (1.51, 3.59, 0.98) → (8.39, 13.68, −17.92) при t = 0 / 1.75 / 5.48 / 15.07 / 22.68 с. Gate_Leaf Y 0 → 85 → 82.8 → 35.6 → 73.2°. Seat X 0.9 → −17.8 → 17.6 → 17.7 → 5.5°. Hanging (анимированный) (2.5, 0, 0.3) → (−2.2, 0, −3.0) → (1.2, 0, −5.3)°. Console от пака 0 | `qa/playmode_samples.txt` |
| Кадры Game view | `qa/play_A.png` (t ≈ 15 с: качели, гамак, топиарии, клумбы) и `qa/play_B.png` (t ≈ 22 с: весь остров). **Просмотрены:** розовых нет, пост-обработка и небо работают, всё на месте, ничего не висит и не пропадает | |

## 3. Asset Store Validator

Asset Store Publishing Tools **12.0.6**, встроенный пакет в QA-проекте. Вызван тот же `CurrentProjectValidator`, что и в окне. Категория **3D**, путь `Assets/CottageGardenDecor`, тип UnityPackage (тесты Generic + UnityPackage).
**37 тестов: 37 Pass, 0 Warning, 0 Fail**, RanToCompletion, `HadCompilationErrors = False`. Это полный список: в пакете инструментов 33 Generic + 4 UnityPackage определения. Сообщения каждого теста — в [`.work/release/qa/Validator_full.txt`](../../release/qa/Validator_full.txt) (копия в `.work/release/Validator_CottageGardenDecor.txt`).
Оговорка: «Check Colliders» смотрит только статичные префабы, поэтому его Pass ничего не говорит о наличии коллайдеров. Коллайдеры подтверждены своим замером (§2).
Актуальность версии 12.0.6 не проверена: в QA-проекте нет сети.

## 4. Сверка чисел и утверждений (STORE-15, 22, 23)

Проверено по замерам в QA-проекте и в самом файле: карточка, `README.txt` и `Changelog.txt` из экспорта.

### Совпадает

| Утверждение | Замер |
|---|---|
| Title `Cottage Garden Decor - Arches & Gazebo` ≤ 40 | 38 символов ✅. Summary 194 ✅. Тегов 15 |
| 42 модели, 60 префабов = 42 + 18 вариантов (11 цветовых + 7 меш), 3 анимированных, 6 CMP, всего 69 | 60 одиночных: 42 базовых + 18 вариантов, 3 + 6 ✅. Цветовые пары совпадают по tris; меш-варианты: Gate, 3 × Planted, Urn_Planted, Feeder, Standard_Rose |
| По категориям: STR 7, MOD 9, FLB 3, WTR 3, ORN 5, FUR 5, PLT 6, TOP 4 | ✅ |
| Tris LOD0, 42 базовые: min 36, max 2 722, среднее 648, сумма 27 226 | 36 (Lattice_Post, Pond_Water) / 2 722 (Arch_Iron) / 648 / 27 226 ✅ |
| 60 префабов: 47 678, среднее 795, крупнейший вариант 1 988 | ✅ |
| Диапазоны и суммы по категориям (7 940 / 1 524 / 786 / 2 246 / 2 862 / 3 844 / 6 698 / 1 326; посаженные клумбы 1 456…1 798) | ✅ все |
| Animated используют меши базовых: 1 264 / 580 / 600 | ✅ |
| LOD на 9 префабах, пары LOD0/LOD1 (2 314/1 122, 332/156, 248/120, 1 276/1 044, 1 482/1 050, 580/436, 1 456/976, 1 798/1 080, 1 794/1 030); 47–82 %; LOD1 всего 7 014; переходы 25 % / 1,5 % | ✅ (47 / 48 / 48 / 82 / 71 / 75 / 67 / 60 / 57 %) |
| 160 коллайдеров (155 Box, 5 Capsule), 48 префабов, без MeshCollider; без коллайдеров 11 PLT + Pond_Water; капсулы у топиариев; у подвижных частей свои коллайдеры; проём арки 1,20 м | ✅ |
| CMP: 13 / 17 / 14 / 33 / 33 / 15 экземпляров | ✅ (RoseArch 13, Pergola 17, Gazebo 14, Fountain 33, Pond 33, Lawn 15) |
| 2 атласа 256 × 256 RGB без альфы, сетка 4 × 4 = 16 цветов; Point, без mipmaps, Uncompressed, sRGB | ✅ (по 16 уникальных цветов). Состав атласов A и F по префабам совпал с README |
| 2 материала URP/Lit, opaque, smoothness 0,15, metallic 0, instancing on; у каждой модели один из двух | ✅ |
| Один UV-канал, без UV2, Generate Lightmap UVs off | ✅ (0 из 154 мешей с UV1, generateSecondaryUV 0) |
| Клипы: `FMS_Garden_Gate_OpenClose` 4,0 с, Gate_Leaf 0→85→0°; `FMS_Garden_Swing_SeatSwing` 2,4 с, ±18°; `FMS_Garden_Shepherd_Hook_BasketSway` 3,0 с, крен ±6°, тангаж ±2,5°; все loop; у каждого свой controller | ✅ |
| Тур `FMS_Garden_Demo_CameraTour` 24 с, loop, через Animator | ✅ |
| 3 сцены, в каждой одна Main Camera; Demo_CottageGarden — все 6 композиций + gate / swing / basket | ✅ |
| Только демо: 3 FBX, 7 префабов (остров, дорожка, 5 облаков), 6 материалов, 1 текстура, 2 шейдера, 1 Volume profile, 1 клип + controller | ✅ |
| Размеры: беседка 3,58 × 3,58 × 4,00; фонтан 2,40 × 2,40 × 2,42; гном 0,24 × 0,23 × 0,45; панель решётки от 0,05 м; плита воды 0,34–0,38 м, пивот на земле; пивот глицинии на верхней грани | ✅ |
| Точки Plant_L / R / Top на Arch_Wood (+ White, Gate), Arch_Iron, Arbor_Bench | ✅ |
| Нет скриптов; все файлы внутри `Assets/CottageGardenDecor` | ✅ |
| Unity 6000.3, URP 17.3 | QA-проект 6000.3.10f1 / URP 17.3.0 ✅ |
| README / Changelog: те же числа, папки, имена префабов, клипов и путей (`Art/Prefabs/Animated/Animations`, `Demo/Settings/FMS_Garden_Look`, `Demo/Animations/…`) | ✅. Невыпущенных версий не описывают (STORE-23) ✅ |
| Медиа: 18 финалов — имена, размеры, RGB совпадают с `Media/layout/CHECKS.md` | ✅ 18 из 18 |
| Метки на 16_Technical: `LOD0 · 2,314 tris`, `LOD1 · 1,122 tris` | = ImportReport, строка 49, и замер QA ✅ |
| Card / Cover: только `COTTAGE GARDEN DECOR` и `LOW POLY COTTAGE GARDEN` | ✅ (просмотрен `02_Card_1260x840.png`) |
| Видео для портала: 8 805 368 байт, 1920 × 1080, 30 fps, 45 с, H.264 High yuv420p TV-диапазон, тихий AAC (−91 дБ), +faststart; мастер 90,4 МБ | ffprobe ✅ (moov перед mdat; мастер 90 435 242 байт) |

### Расхождения

| # | Где | Что | Кто правит |
|---|---|---|---|
| M1 | Карточка → Media, таблица и порядок галереи | Имена взяты из raw_v2 и не совпадают с финалами. В карточке: `06_DetailsA, 07_DetailsB, 08_Closeups, 09_Technical, 11a/11b_Variants, 12_Compositions, 13_Modules, 14a/14b_Catalog`. В `Media/final` и CHECKS.md: `06_DetailsA, 07_Closeups, 08_DetailsB, 09_Compositions, 10_Demo, 11_Modules, 12_VariantsA, 13_VariantsB, 14_CatalogA, 15_CatalogB, 16_Technical`. Строку «Gallery upload order» перевести на финальные имена; сам порядок уже совпадает с нумерацией 05→16. «labels on 09» → на **16**. Статусы «final — Codex (portion 5)» и фраза «v1 finals still in that folder are obsolete» устарели | Текст Э13 |
| M2 | Карточка → AI description и Submission Notes | «All 60 models were built…» противоречит «42 models in 60 prefabs» в остальной карточке. Точнее: «all 42 models and their 18 variants (60 FBX meshes)» | Текст Э13 (владелец редактирует сам, STORE-16) |
| M3 | Шапка карточки и строка «Sources of numbers» | «Status: draft … final export, clean import and Validator are portion 7», «before the final export» — устарели после этого QA | Текст Э13 |
| M4 | Карточка → Notes, не для портала | «Description 3 709» — замер 3 735 символов | Текст Э13 (мелочь) |
| N1 | Description / Technical Details / README: «Demo_Catalog (all 60 prefabs with ID labels)» | Правда, но неполно: в сцене 66 экземпляров и 66 меток (+ 6 композиций CMP-01…06). В карточке можно дописать «and the 6 compositions». **README не трогать:** правка README требует нового экспорта, а ошибки нет | Текст Э13, по желанию |

В паке ошибок для Э7 (модели), Э10 (префабы и сцены) и Э12 (изображения) не найдено. README и Changelog менять не нужно. В README «made with 6000.3.10f1», «tested with» не написано — это допустимо: «Tested with» стоит в карточке (Compatibility и Technical Details).

## 5. Внесено в карточку

Только два разрешённых места в `AssetStore/CottageGardenDecor/PACKAGE_METADATA.md`:
- таблица «Release check (not for the portal)»: размер, sha256, проект и дата чистого импорта, Play Mode, Validator 12.0.6 37/37 Pass, «verified by QA session 2026-12-04»;
- «Tested with Unity 6000.3.10f1 and URP 17.3.0» — в блоке Compatibility и в строке Technical Details → Compatibility / Dependencies. В той же таблице Technical Details заполнена строка **Package Size**: `2.6 MB (2,584,801 bytes)`, вместо заглушки «filled from the final export».

## 6. REQUIREMENTS §8 по пунктам

| # | Пункт | Статус | Основание |
|---|---|---|---|
| 1 | Состав утверждён, фактический реестр, варианты и композиции посчитаны отдельно | ✅ | 42 + 18 + 3 + 6 (+ 7 демо) — замер §2 и §4 |
| 2 | Визуальная и техническая проверка по спецификации | ✅ (техническая — здесь; визуальная — по ревью store_rework / renders_v2, здесь выборочно 2 кадра Play Mode и 16_Technical / Card) | §2, §4 |
| 3 | Экспорт проверен в чистом проекте во всех заявленных конфигурациях; нет блокеров, missing scripts, розовых | ✅ | Заявлена одна конфигурация, Unity 6000.3 + URP 17.3; проверено на 6000.3.10f1 / 17.3.0 |
| 4 | README, Changelog, описание магазина и технические данные согласованы с экспортом | ✅ для чисел; ⚠ M1–M3 — текст карточки | §4 |
| 5 | Отдельная карточка по 7.1–7.3; поля готовы к переносу | ⚠ после M1–M3 и ответов владельца на Owner questions 1–8 (сайт издателя, личная правка Description и AI description) | карточка |
| 6 | Медиа показывают релиз; обязательные файлы портала есть | ✅ Icon 160 (+1024), Card 420×280, Cover 1950×1300, Social 1200×630, 12 скриншотов 2400×1600, видео < 9 МБ | §4 |
| 7 | Реестр изображений и приёмка 7.4–7.8 | ✅ CHECKS.md = финалы; ⚠ таблица Media в карточке устарела (M1) | §4 |
| 8 | Зависимости, происхождение ресурсов, раскрытия | ✅ зависимостей нет кроме URP; пакет без сторонних файлов; AI description есть (⚠ M2) | §1, карточка |
| 9 | Версия, дата, размер, Validator, ограничения | ✅ 1.0.0, 2026-12-04, 2 584 801 байт, Validator 12.0.6 37/37 Pass; ограничения — в Description и README | §1, §3 |
| 10 | Независимое QA финального `.unitypackage` в новом пустом проекте | ✅ эта сессия. После любой правки внутри пака — новый экспорт и новый круг | §2 |
| 11 | Описания сверены с финальным экспортом; устаревшие документы помечены историческими | ✅ числа; `release_check.md` (v1) помечен историческим ещё в порции 6 | §4 |

## 7. Файлы

- `.work/release/CottageGardenDecor_1.0.0.unitypackage` (в .gitignore), `.sha256`, `_files.txt`, `Validator_CottageGardenDecor.txt`
- `.work/release/qa/`: `package_listing.txt`, `prefabs.tsv`, `prefabs_summary.txt`, `assets.txt`, `scene_Demo_*.txt`, `playmode_samples.txt`, `play_A.png`, `play_B.png`, `Validator_full.txt`, `console_before_import.json`, `console_after_import.json`, `console_playmode.json`
- QA-проект (вне репозитория): путь в §2. Скрипт проверки есть только там: `Assets/QA_Only/Editor/CGDQA.cs`.
