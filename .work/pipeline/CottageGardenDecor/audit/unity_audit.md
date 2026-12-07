# Cottage Garden Decor — аудит Unity по STORE (порция 1)

Дата: 2026-12-04 · Ветка `VvedaGo/CottageGardenDecor` (HEAD `ecdeb0c`, база master `0c280f4`) · Живой Editor этого проекта.
Только чтение: префабы, сцены, материалы и билдер не менялись. Единственная запись — пересборка из п. 4; её изменения откатаны,
`git status -- Assets/CottageGardenDecor` чистый, в Editor после Refresh у CMP 0 removed-components.

Скрипты и сырые данные: `audit/unity/` (`s1_placement.cs` + `s1_instances.tsv` / `s1_pairs.tsv`, `s2_tris.cs` + `s2_tris.tsv`,
`s3_unused.cs` + `s3_unused.txt`, `s4_rebuild.diff` + `s4_rebuild_stat.txt`, `s5_scenes.cs` + `s5_scenes.txt`, `run_job.sh`).
Рендеры: `audit/scenes/`.

## Итог

| # | Правило | Результат | Числа |
|---|---|---|---|
| 1 | STORE-10 расстановка | 1 висящий предмет, 0 утопленных; 2 вида пересечений > 0,05 м (одно ожидаемое) | 622 экземпляра, 186 пар AABB > 0,05, 12 пар сетка-в-сетку > 0,05 |
| 2 | STORE-22 подсчёт | выключенных объектов и рендереров нет; расхождений с ImportReport нет | 73 префаба; LOD0 47 604, LOD1 6 256 tris (60 предметов) |
| 3 | STORE-09 лишнее | 1 неиспользуемый файл, 0 побайтных дублей | 155 файлов |
| 4 | STORE-11 идемпотентность | **НЕ идемпотентно**: изменены 6 CMP-префабов | +125 висящих `m_RemovedComponents`; откатано |
| 5 | STORE-08 демо | камеры в порядке; пересвета нет; в Compositions и Catalog предметы теряются | по 1 Main Camera; белые пиксели в насыщении ≤ 0,01 % |
| 6 | STORE-11 мусор в ветке | 21 файл MobileDependencyResolver, ProjectSettings, неотслеживаемый Assets/Resources | только отчёт |

## 1. STORE-10 — расстановка по мешам

Метод (`s1_placement.cs`): для каждого листового экземпляра пак-префаба (не CMP, только включённые рендереры LOD0) берутся вершины
меша в мировых координатах. На время проверки создаются невидимые MeshCollider с `DontSave` на земле (Island / Path / Plinth / Catalog_Floor;
для CMP — плоскость y = 0) и на мешах всех экземпляров; после проверки удаляются, сцены остаются чистыми (`isDirty = False`).
- `groundGap` = min(v.y − высота земли под вершиной; луч вниз по коллайдерам земли); `sink` = max(высота земли − v.y);
  `boundsGap` = bounds.min.y − высота земли под центром bounds.
- `contact` = минимальная дистанция луча (6 осей, 0,5 м) от вершин до любого ДРУГОГО меша (земли или соседа). Висит = contact > 0,01.
- Пары: пересечение AABB > 0,05 по всем трём осям, затем глубина «сетка-в-сетке»: вершины A внутри замкнутого меша B
  (лучи вверх и вниз оба попадают в обратные грани B), глубина = минимум расстояний до поверхности B по 6 осям.
  Ограничение: у незамкнутых мешей (листовые карточки) проникновение может быть занижено.

Охват: CMP FountainParterre 33, GazeboRetreat 14, PergolaTerrace 17, RoseArchEntrance 13, WalledPondCorner 33, WildlifeLawn 15
(итого 125); Demo_CottageGarden 143, Demo_Compositions 169, Demo_Catalog 185. Всего 622 экземпляра.

### Висящие и утопленные (порог: висит > 0,01 м, утоплен > 0,03 м)

| Сцена / композиция | Экземпляр | Проблема | Значение |
|---|---|---|---|
| Demo_Catalog | FMS_Garden_Lattice_Panel#10 (отдельный предмет каталога) | **висит** над полом, касаний нет | 0,053 м (меш, bounds и луч совпадают) |
| CMP RoseArchEntrance (и в 3 сценах) | Rose_Climbing_Top#3 на Arch_Wood_Gate | на пороге: ближайший меш на 1 см | contact 0,010 м — не висит по правилу, отметка для осмотра |

- Утопленных > 0,03 м нет. Максимум — 0,010 м (Demo_CottageGarden: Bed_Straight_Planted#7, все 4 предмета Comp_GazeboRetreat — неровность острова).
- Предметы каталога стоят на 0,003 м над полом (весь пол на −0,003) — в допуске.
- Поднятые над землёй по конструкции, с касанием опоры (contact ≤ 0,001): Pond_Water (0,34 м, лежит в Pond_Edge),
  Lattice_Panel между Lattice_Post (0,05 м), Wisteria_Drape (1,38 м) и Rose_Climbing_Top_Pink (2,46 м) на перголах. Это нормально.
- Lattice_Panel: в каталоге поднят на свои 0,05 м (нижняя точка модели), хотя Pond_Water, Wisteria и Rose_Climbing_Top в каталоге
  опущены на пол. Исправление в раскладке каталога: опустить на −0,05 или поставить между двумя столбами.

### Пересечения сеток глубже 0,05 м

Пар с AABB > 0,05 м: 186 (CMP 16/5/14/4/5/0, Demo_CottageGarden 45, Demo_Compositions 55, Demo_Catalog 42). В 174 из них
сетка входит в сетку не глубже 0,05 м, в большинстве — не входит совсем (стулья под перголой, топиарии в клумбах, бордюры у клумб,
лианы у арок — касание, а не проникновение).
Глубже 0,05 м — 12 строк, это 2 случая, повторённых в CMP и в трёх сценах:

| Сцена / композиция | Экземпляр A | Экземпляр B | Глубина | Оценка |
|---|---|---|---|---|
| CMP PergolaTerrace; Demo_CottageGarden, Demo_Compositions, Demo_Catalog (через CMP) | Pergola#0 | Rose_Climbing_Top_Pink#6 | 0,138 м (36 вершин перголы в розе) | **ожидаемо**: гирлянда обвивает балку |
| то же, 4 контекста × 2 пары | Wisteria_Drape#2 | Wisteria_Drape#3 | 0,070 м | соседние кисти глицинии входят друг в друга; растение в растение, на рендерах не видно. Можно раздвинуть на ~0,07 м |
| то же | Wisteria_Drape#4 | Wisteria_Drape#5 | 0,070 м | как выше |

Почти на пороге (не проблема): Wall_Stone в Wall_Pillar 0,042–0,046 м (модульный стык, торец стены прячется в столб, ожидаемо;
WalledPondCorner ×4 и Group_Modules ×4); Wisteria в Pergola, Group_Modules: 0,017 м; Wisteria × Wisteria, Group_Modules: 0,008 м.

## 2. STORE-22 — треугольники только по включённым объектам

`s2_tris.cs`: `LoadPrefabContents` для каждого префаба; tris = сумма по `MeshRenderer.enabled && activeInHierarchy`, отдельно LOD0 и `_Low1`.
- 73 префаба (60 предметов, 6 CMP, 7 демо). Выключенных GameObject: 0. Выключенных рендереров: 0.
- 60 предметов: LOD0 из включённых = LOD0 из всех; сумма **47 604** (min 36 Lattice_Post, max 2 722 Arch_Iron); LOD1 **6 256** (9 префабов с LODGroup).
- Сверка с `.work/ImportReport_CottageGardenDecor.txt` (копия до пересборки: `unity/ImportReport_before.txt`): 60/60 совпадают по LOD0 и LOD1,
  расхождений нет. После пересборки отчёт побайтно такой же.
- CMP (LOD0/LOD1 из включённых): FountainParterre 15 570 / 5 340, GazeboRetreat 15 796 / 2 164, PergolaTerrace 11 680 / 342,
  RoseArchEntrance 13 418 / 1 660, WalledPondCorner 8 758 / 0, WildlifeLawn 7 804 / 994.
- Коллайдеров 0 и Animator 0 во всех 73 префабах (решение 2026-11-26 «без коллайдеров» в силе; см. п. 4).

## 3. STORE-09 — неиспользуемые файлы и дубли

`s3_unused.cs`: корни = 66 префабов `Art/Prefabs` + 3 сцены + 2 файла `Documentation`; `AssetDatabase.GetDependencies(recursive)`.
- Файлов в `Assets/CottageGardenDecor` (без .meta): 155. Не достижимы из корней: **1** — `Demo/Prefabs/FMS_Garden_Demo_Cloud_E.prefab`
  (облако E ни в одной сцене; его меш остаётся нужен, потому что входит в общий `FMS_Garden_Demo_Clouds.fbx`). Удалить или поставить в сцену.
- Побайтные дубли (sha256 по всем 155 файлам): **0**.
- Внешние зависимости — только пакет URP (Lit.shader, Volume / overrides, Additional*Data). `Packages/.../Lit.mat` появляется
  только как зависимость импортёра FBX (материал по умолчанию у ModelImporter), в экспорт не попадает.

## 4. STORE-11 — идемпотентность пересборки

Запуск: `CottageGardenDecorPackBuilder.Build()` (= меню Tools/Cottage Garden Decor/Build Prefabs) один раз на чистом дереве.
В логе: `[CottageGardenDecor] 60 prefabs, 3 with issues`, `colliders removed: 185 in 66 prefabs`.

Результат `git status --short -- Assets/CottageGardenDecor`: **изменены 6 файлов** (+250 / −125 строк, `unity/s4_rebuild.diff`):

| Префаб | Добавлено `m_RemovedComponents` |
|---|---|
| CMP/FMS_Garden_Comp_FountainParterre.prefab | 33 |
| CMP/FMS_Garden_Comp_GazeboRetreat.prefab | 14 |
| CMP/FMS_Garden_Comp_PergolaTerrace.prefab | 17 |
| CMP/FMS_Garden_Comp_RoseArchEntrance.prefab | 13 |
| CMP/FMS_Garden_Comp_WalledPondCorner.prefab | 33 |
| CMP/FMS_Garden_Comp_WildlifeLawn.prefab | 15 |

60 базовых префабов, 3 сцены и ImportReport не изменились.
Причина: `PackPrefabBuilder.Build` заново добавляет BoxCollider в 60 базовых префабов, затем `RemoveColliders()` обходит префабы
в порядке `FindAssets`, где папка `CMP` идёт первой. Когда обрабатываются CMP, у базовых префабов коллайдеры ещё есть.
`DestroyImmediate` на коллайдере вложенного экземпляра записывает override «компонент удалён» (125 = все вложенные экземпляры).
Потом коллайдеры снимаются и с базовых префабов, и в CMP остаются 125 ссылок на fileID, которых больше нет.
Итог: 185 = 60 базовых + 125 вложенных.

Откат: `git checkout -- Assets/CottageGardenDecor/Art/Prefabs/CMP/`, затем `AssetDatabase.Refresh(ForceUpdate)`. Проверено:
дерево чистое, в Editor `GetRemovedComponents` = 0 по всем 125 вложенным экземплярам.
Исправление для порции 3: в `RemoveColliders` пропускать компоненты внутри вложенных экземпляров
(`PrefabUtility.IsPartOfPrefabInstance(c)`) или обрабатывать CMP после базовых. Лучше не добавлять коллайдеры вовсе (хук `BeforeSave`,
STORE-21), если коллайдеры так и не вернутся. После правки — две пересборки подряд и пустой `git status`.

## 5. STORE-08 — демо-сцены

`s5_scenes.cs` (сцены открывались только для чтения, `isDirty = False`). Рендер с Main Camera, 1920×1080, HDR-цель, настройки URP проекта
без look-надбавок (MSAA 1, без суперсэмплинга): `audit/scenes/<Scene>_1920x1080.png`; кропы `crop_catalog_items.png`, `crop_compositions.png`.

| Сцена | Включённых камер / MainCamera | AudioListener | Неактивных объектов | Объекты съёмки | Белое в насыщении / средняя яркость |
|---|---|---|---|---|---|
| Demo_CottageGarden | 1 / 1 | 1 | 0 из 491 | нет | 0,00 % / 158 |
| Demo_Compositions | 1 / 1 | 1 | 0 из 530 | нет | 0,00 % / 234 |
| Demo_Catalog | 1 / 1 | 1 | 0 из 714 | `ID_Labels` (66 TextMesh) — подписи сцены по замыслу билдера, не съёмочный объект | 0,01 % / 228 |

Компоненты в сценах: только Camera, Light ×2, Volume, LODGroup, MeshFilter/Renderer, TextMesh (каталог), URP Additional*Data; скриптов нет.

Что видно на рендерах:
- **Demo_CottageGarden** — в порядке: остров заполняет кадр, пересвета нет, предметы читаются.
- **Demo_Compositions** — пересвета нет, но камера снимает все 7 постаментов издалека одной диагональю. Контент занимает полосу ~30 %
  высоты кадра, около 75 % кадра — пустой светлый фон. Белые решётки и арки на маленьких постаментах почти не читаются. FIX: подвести
  Main Camera (или разложить постаменты сеткой 4+3), чтобы группа заполняла кадр.
- **Demo_Catalog** — пересвета нет, но белые предметы на почти белом полу теряются: Bistro_Chair_White почти не виден,
  Bistro_Table_White, Lattice_Panel, Lattice_Post, Obelisk_White, Arch_Wood_White и Arbor_Bench малоконтрастны. Подписи ID с такого
  расстояния не читаются. Раскладка смещена: верхний левый угол пустой, сетка предметов вверху справа, композиции внизу.
  FIX: пол темнее или теплее (или подложка под белыми предметами), камера ближе или кадр по центру; подписи крупнее или убрать.

## 6. STORE-11 — в ветке, но не для коммита и экспорта (только отчёт)

Сравнение `0c280f4` (origin/master) .. HEAD и рабочее дерево:
- `Assets/MobileDependencyResolver/**` + `Assets/MobileDependencyResolver.meta` — **21 файл** в истории ветки (коммит `642b902`).
  Его добавляет Editor из `com.unity.ads` 4.16.4 (есть и в master manifest). Убрать из ветки.
- `ProjectSettings/PackageManagerSettings.asset` — churn Editor (+15/−12, тот же `642b902`). Вернуть как в master.
  Других изменений ProjectSettings в истории нет, рабочее дерево ProjectSettings чистое.
- `Assets/Resources/BillingMode.json` + `Assets/Resources.meta` + `BillingMode.json.meta` — неотслеживаемые, не в `.gitignore`
  (создаёт `com.unity.purchasing`, содержимое `{"androidStore":"GooglePlay"}`). Не коммитить; можно добавить в ignore.
- Не мусор, но вне пака: `Assets/Editor/PackTools/PackConfig.cs` (+`PrefabNames`, общий инструмент) и `Tools/README.md` (+1 строка).
  Это намеренная доработка общего кода; решить, переносить ли её на master отдельным коммитом. В экспорт не входит.
- Экспорт (`Assets/CottageGardenDecor`) ничего из перечисленного не затрагивает.

## FIX-список для следующих порций

1. U-FIX-01 (STORE-11, порция 3): `RemoveColliders` не должен писать removed-component overrides в CMP; проверка — две пересборки подряд дают пустой diff.
2. U-FIX-02 (STORE-10): Lattice_Panel в Demo_Catalog висит на 0,053 м — опустить на пол или поставить между столбами.
3. U-FIX-03 (STORE-08/14): Demo_Compositions — Main Camera слишком далеко (~75 % кадра пустой фон).
4. U-FIX-04 (STORE-08): Demo_Catalog — белые предметы теряются на светлом полу; подписи не читаются; кадр смещён.
5. U-FIX-05 (STORE-09): `Demo/Prefabs/FMS_Garden_Demo_Cloud_E.prefab` не используется — удалить или поставить в сцену.
6. U-FIX-06 (STORE-11, оркестратор): убрать из ветки MobileDependencyResolver (21) и PackageManagerSettings; не коммитить Assets/Resources.
7. Необязательно: Wisteria_Drape × Wisteria_Drape 0,07 м в PergolaTerrace — раздвинуть кисти; Rose_Climbing_Top над аркой 0,010 м — осмотреть.
