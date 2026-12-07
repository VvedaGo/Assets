# Cottage Garden Decor — доработка STORE, порция 3 (Unity)

Дата: 2026-12-04 · Ветка `VvedaGo/CottageGardenDecor` · Живой Editor этого проекта (один агент, STORE-19) · Бриф: `specs/spec_R7_unity.md`.
Запись только в `Assets/CottageGardenDecor/**`, `Assets/Editor/CottageGardenDecor/**`, `.work/ImportReport_CottageGardenDecor.txt` и этот файл.
`art/`, `Tools/`, `Assets/Editor/PackTools/` не менялись; git-записей нет; медиа магазина не перерендеривались (рендеры проверки — только в `%TEMP%` и scratchpad).

## Итог

| Шаг | Результат | Доказательство |
|---|---|---|
| 1. Переимпорт | 22 изменённых FBX скопированы на место (GUID/.meta те же), Refresh отдельным вызовом, префабы пересобраны | 9 LODGroup, 9 из 9 пар `_Low1` ↔ часть, 0 непарных, 0 null; CMP и сцены: 0 override без цели |
| 2. Коллайдеры | Пост-проход «удалить все коллайдеры» заменён наборами по ID, добавляемыми ДО первого сохранения префаба | 60 префабов: 160 коллайдеров (46 с коллайдерами, 14 растений/вода без них по решению) |
| 3. Идемпотентность (U-FIX-01) | Две сборки подряд ничего не меняют | 366 файлов `Assets/CottageGardenDecor` побайтно равны до/после двух прогонов; CMP: 0 изменений к HEAD, `m_RemovedComponents` 0 |
| 4. Анимированные варианты | 3 prefab variant + 3 клипа + 3 controller, база без Animator, без скриптов | Play Mode (не batchmode): ошибка угла ≤ 0,001°, шов цикла гладкий, пересечений 0 |
| 5. U-FIX-02…05 | Решётка на полу, Compositions в 2 ряда и крупнее, каталог темнее/холоднее + читаемые подписи, Cloud_E в сцене | висящих 0; неиспользуемых файлов 0 из 166; рендеры осмотрены |
| 6. Демо (STORE-08) | Калитка, качели, крюк в Demo_CottageGarden — анимированные; тур камеры 24 с (Animator, без скриптов) | Play Mode: 1 включённая Main Camera, шов тура 0,0001 м / 0°, касаний коллайдеров 0 |
| 7. Аудит + ImportReport | Расстановка, tris по включённым, лишние файлы пересчитаны; отчёт пишет сам билдер | см. ниже |

Блокеров нет. Замечания для оркестратора — в конце.

## 1. Переимпорт

- Хеши `art/CottageGardenDecor/Meshes/*.fbx` против `Assets/CottageGardenDecor/Art/Models/*/*.fbx`: 60/60 сопоставлены, изменено 22
  (Arbor_Bench, Arch_Wood_Gate, Bed_Corner, Bed_Corner_Planted, Bed_Round_Planted, Bed_Straight, Bed_Straight_Planted, Fountain_Tiered, Gazebo,
  Insect_Hotel, Pergola, Pergola_Bay, Pond_Edge, Pond_Edge_Corner, Rose_Bush ×3, Rose_Climbing_Top ×2, Swing, Topiary_Standard_Rose, Urn_Planted).
  Скопированы поверх (байты файла; `.meta` не трогались), затем `AssetDatabase.Refresh(ForceUpdate)` отдельным вызовом, затем Build Prefabs.
- LODGroup (проверка по префабам: LOD1-рендерер `<part>_Low1` — дочерний к `<part>`, и `<part>` в LOD0):

| Префаб | LOD0 частей | LOD1 | пары | LOD0 / LOD1 tris |
|---|---|---|---|---|
| FLB Bed_Corner_Planted | 8 | 8 | 8 | 1798 / 1080 |
| FLB Bed_Round_Planted | 7 | 7 | 7 | 1794 / 1030 |
| FLB Bed_Straight_Planted | 7 | 7 | 7 | 1456 / 976 |
| FUR Swing | 4 | 4 | 4 | 580 / 436 |
| STR Arbor_Bench | 3 | 3 | 3 | 1276 / 1044 |
| STR Gazebo | 5 | 5 | 5 | 2314 / 1122 |
| STR Pergola | 3 | 3 | 3 | 332 / 156 |
| STR Pergola_Bay | 3 | 3 | 3 | 248 / 120 |
| WTR Fountain_Tiered | 6 | 6 | 6 | 1482 / 1050 |

  Непарных `_Low1` 0 (билдер теперь пишет issue «LOD1 without part», если имя части изменилось), null-рендереров в LOD 0.
  Fountain_Tiered: новые узлы StreamTop/StreamUpper/StreamLower спарены; старых имён нет ни в префабе, ни в ссылках.
  CMP (6) и сцены (3): `GetPropertyModifications` с отсутствующей целью — 0; `IsPrefabAssetMissing` — 0.
- Числа совпадают с ревью порции 2 (Swing 580/436, Pergola 332/156, Pergola_Bay 248/120, Arbor_Bench 1276/1044, Gazebo 2314/1122, Fountain 1482/1050).

## 2. Коллайдеры (STORE-03 / 10 / 21, TECH-05)

Код: `Assets/Editor/CottageGardenDecor/CottageGardenDecorColliders.cs` (таблица по имени модели) и `CottageGardenDecorPrefabBuilder.cs` —
копия логики общего `PackPrefabBuilder` внутри обёртки с одним отличием: вместо авто-BoxCollider по bounds вызывается набор коллайдеров
до `SaveAsPrefabAsset` (идея `PackConfig.BeforeSave` из ветки Farm-Machinery; общий PackTools не правился). `RemoveColliders` удалён.
Размеры сняты с мешей (острова частей и срезы вершин, 2026-12-04); подвижные части получают коллайдер на своём пивоте (Gate_Leaf, Seat,
Hanging) и двигаются с анимацией. Повёрнутые боксы — на дочерних `Col_<метка>`. Полная таблица (центр/размер каждого бокса в координатах
модели) — в `.work/ImportReport_CottageGardenDecor.txt`, раздел `--- colliders`.

| Группа | Набор | Число |
|---|---|---|
| STR-01 Arch_Wood / _White | 2 боковые рамы (стойки + решётка) + верхняя балка; проём x ±0,60 = **1,20 × 2,10** свободен | 3 |
| STR-01_Gate | как арка + полотно на `Gate_Leaf` в **закрытом** положении (как смоделировано) | 4 |
| STR-02 Arch_Iron | 2 боковые дуги + 2 «плеча» дуги + венец; проём **1,20** шириной, свободная высота 2,25 (у плеч 1,87) | 5 |
| STR-03 Arbor_Bench | 2 боковины + задняя решётка + сиденье + верхние балки | 5 |
| STR-04 Pergola / STR-05 Pergola_Bay | 4 / 2 стойки 0,18 + один слой балок и стропил (y 2,24–2,62) | 5 / 3 |
| STR-06 Gazebo | помост (шестигранник из 3 боксов), 2 ступени, 6 стоек 0,18, 5 перил (вход −x открыт: **1,27 × 2,10** между стойками), 3 скамьи, кровля ступенями (3 шестигранника) | 28 |
| STR-07 Obelisk / _White | низ + верх | 2 |
| FLB-01/02/03 (+_Planted) | только бортики (прямоугольник 4, Г-образная 6, круг 8 сегментов); **грунт и цветы без коллайдера** — клумба не для ходьбы, персонаж упирается в бортик | 4 / 6 / 8 |
| FUR-01 Swing | 2 торцевые A-рамы + верхняя балка; сиденье и спинка на дочернем `Seat` (качается вместе с ним) | 5 |
| FUR-02 Hammock | 2 торца + ложе + нижний брус | 4 |
| FUR-03/04/05 (+варианты) | стол: столешница + опора; стул: сиденье + спинка; шезлонг: основание + спинка | 2 |
| MOD | Lattice_Panel 1, Lattice_Post 1, Wall_Stone 2 (тело + карниз), Wall_Pillar 2, Edging_Brick 1, Edging_Brick_Curve 3 (дуга), Pond_Edge 1, Pond_Edge_Corner 1; **Pond_Water 0** (вода) | — |
| ORN | Gnome / Insect_Hotel / Sundial / Urn / Urn_Planted — 1 бокс; Shepherd_Hook / _Feeder — стойка + корзина/кормушка на дочернем `Hanging` | 1 / 2 |
| WTR | Fountain_Tiered: бассейн (шестигранник) + пьедестал + нижняя чаша (шестигранник) + стебель + верхняя чаша (шестигранник) + навершие; Birdbath: ножка + чаша; Fountain_Wall: стенка + чаша; струи без коллайдеров | 12 / 2 / 2 |
| TOP | тонкая капсула на стволе/сердцевине: Standard и Standard_Rose r 0,05 h 1,10; Cone, Spiral, Tiered r 0,08 h 1,40 | 1 |
| PLT (11) | нет: кусты, мальвы, плющ, плетистые розы-гирлянды, глициния | 0 |

Итого 60 префабов: 160 коллайдеров; без коллайдеров 12 (11 PLT + Pond_Water). CMP получают коллайдеры от вложенных префабов без override:
FountainParterre 72, GazeboRetreat 43, PergolaTerrace 21, RoseArchEntrance 17, WalledPondCorner 38, WildlifeLawn 32.

## 3. Идемпотентность (STORE-11, U-FIX-01)

- Причина старого дефекта (аудит, п. 4) устранена в корне: коллайдеры больше не снимаются пост-проходом, а ставятся до первого сохранения;
  `RemoveColliders` и его обход CMP удалены. Анимированные варианты, клипы и controller создаются один раз и пересохраняются, только если
  настройки отличаются; ключи клипов округлены, поэтому их YAML не меняется.
- Доказательство (финальный код, после пересборки сцен): sha256 всех 366 файлов `Assets/CottageGardenDecor` (включая .meta) — снимок A,
  Build Prefabs → снимок B, ещё раз Build Prefabs → снимок C: **A = B = C** побайтно; `git status --short -- Assets/CottageGardenDecor`
  после B и C одинаковый; ImportReport после B и C одинаковый. `git status -- Assets/CottageGardenDecor/Art/Prefabs/CMP` — **0 файлов**
  (CMP не изменились относительно HEAD), removed components во всех 125 вложенных экземплярах — 0.
- Изменения в рабочем дереве относительно HEAD — только результат этой порции (FBX, префабы с коллайдерами, новые Animated/, сцены, материал пола).
  Пример диффа базового префаба (Gnome): +1 компонент `BoxCollider`, остальные file ID без изменений.

## 4. Анимированные варианты (STORE-07)

Код: `CottageGardenDecorAnimated.cs`, вызывается из Build Prefabs. Папка `Assets/CottageGardenDecor/Art/Prefabs/Animated/` (+ `Animations/`).

| Вариант (база) | Клип / controller | Движение |
|---|---|---|
| FMS_Garden_Arch_Wood_Gate_Animated (STR/Arch_Wood_Gate) | FMS_Garden_Gate_OpenClose / FMS_Garden_Arch_Wood_Gate_Animated | Gate_Leaf yaw 0 → 85° → 0, 4 с: закрыта 0–0,4, открывается 0,4–1,6, открыта 1,6–2,4, закрывается 2,4–3,6 (smoothstep); открывается внутрь сада (+z) |
| FMS_Garden_Swing_Animated (FUR/Swing) | FMS_Garden_Swing_SeatSwing / FMS_Garden_Swing_Animated | Seat pitch ±18° по синусу, 2,4 с; Seat_Low1 — дочерний к Seat |
| FMS_Garden_Shepherd_Hook_Animated (ORN/Shepherd_Hook) | FMS_Garden_Shepherd_Hook_BasketSway / FMS_Garden_Shepherd_Hook_Animated | Hanging roll ±6° по синусу + pitch ±2,5° со сдвигом в четверть периода, 3 с |

- Animator: controller свой у каждого, `applyRootMotion` off, `CullUpdateTransforms`; скриптов нет. Базовые 60 префабов: Animator 0.
- Ключи PrefabNames: `STR-01_Gate_Animated`, `FUR-01_Animated`, `ORN-05_Animated`. Внимание: общий `PackConfig.PrefabPath` берёт папку из
  категории ID (STR/…), поэтому эти ключи разрешает `CottageGardenDecorAnimated.PathOf`, а не layout-строки PackSceneBuilder.
- **Play Mode** (временная несохранённая сцена, `isPlaying=True`, `isBatchMode=False`), Animator шагался вручную по 49 фазам за 2 цикла:

| Вариант | max |угол − расчёт| | max шаг (за 1/24 двух циклов) | шов (t=T и 2T против 0) | scale / active | LOD1 следует | Пересечения по фазам |
|---|---|---|---|---|---|---|
| Gate | 0,001° | 17,25° (= пиковая скорость 106°/с, без скачка) | 0,0° | без изменений | — (у калитки нет LOD1) | полотно до коробов стоек и решётки ≥ **0,022 м**, вершин внутри 0; вершин арки внутри бокса полотна вне 3 см от оси петель — 0 (24 — штыри петель на оси); низ полотна 0,05 м над землёй |
| Swing | 0,000° | 4,66° | 0,0° | без изменений | ошибка 0,0000 | до A-рам и балки ≥ **0,145 м** (верх подвесов у крюков исключён — касание по конструкции); низ сиденья ≥ **0,321 м** над землёй |
| Hook | 0,000° | 1,55° | 0,0° | без изменений | — | корзина до стойки ≥ **0,090 м** (бокс), до вершин крюка ≥ **0,187 м** (верх цепочек у крюка исключён) |

  Фазы (из лога): Gate t0 0° / t1 42,5° / t2 85° / t3 42,5° / t4 0°; Swing t0,6 +18° / t1,8 −18°; Hook t0,75 +6° / t2,25 −6°.
  Реальное время: три последовательных чтения в Play Mode с интервалом ~1,3 с дали разные углы у всех трёх (анимация идёт сама).

## 5. U-FIX-02…05

- **U-FIX-02 Lattice_Panel**: каталог-билдер ставит каждый одиночный предмет на пол по нижней вершине меша (`RestOnFloor`); Lattice_Panel
  опущена на 0,050 м. Повторный аудит: висящих предметов **0** (было 1).
- **U-FIX-03 Demo_Compositions**: `SceneFinalize` раскладывает постаменты в 2 ряда (CMP-01…04 сзади; CMP-05, CMP-06 и модули спереди),
  2 м между постаментами, Main Camera подгоняется по вершинам мешей (16:9, поле 4 %, 40° вниз, −10° от фронта): контент занимает
  ~4–96 % ширины кадра (было ~30 % высоты одной полосой).
- **U-FIX-04 Demo_Catalog**: пол сцены темнее и холоднее (`DemoFloorColor` 0,62/0,67/0,76, фон 0,58/0,63/0,72; был 0,84/0,85/0,90) —
  Bistro *_White, белые арки, решётка и обелиск читаются контуром. Медиа-рендеры каталога сохраняют прежний светлый пол через отдельный
  материал вне пака (`Assets/Editor/CottageGardenDecor/MediaOnly/FMS_Garden_Media_CatalogFloor.mat`, создастся при следующем рендере медиа).
  Подписи: две строки (ID / вариант), `characterSize` 0,045 (было 0,035), размещение без наложений и без перекрытия более высоким предметом
  при взгляде Main Camera (впереди 64, сдвинуто 1, позади низкого предмета 1). Main Camera кадрирует 60 предметов с подписями (фронт, 58° вниз):
  на рендере 1920×1080 все подписи читаются. Шесть композиций — ряд перед сеткой, вне кадра Main Camera (они же — тема Demo_Compositions).
- **U-FIX-05 Cloud_E**: не удалено (его использует медиа-кадр AltView) — поставлено в небо Hero сцены Demo_CottageGarden (`Clouds_Hero`).
  Неиспользуемых файлов в паке **0** из 166.

## 6. Demo_CottageGarden (STORE-08)

Код: `CottageGardenDecorDemoTour.cs`, вызывается из `SceneFinalize.Finalize("Demo_CottageGarden")` (то есть и из Build Demo Scene).
- Замена в экземплярах композиций (CMP-ассеты остаются статичными): Comp_RoseArchEntrance — калитка-арка → Arch_Wood_Gate_Animated
  (−5,90; 0; −4,70), Comp_WildlifeLawn — качели → Swing_Animated (2,70; 0; −3,70), пастуший крюк → Shepherd_Hook_Animated (5,50; 0; −4,80).
  В сцене: 3 removed + 3 added GameObject override, остальные override с целью (0 «висячих»).
- Тур камеры: `Demo/Animations/FMS_Garden_Demo_CameraTour.anim` + `.controller`, Animator на Main Camera (`AlwaysAnimate`), 24 с цикл,
  9 точек (Catmull-Rom), ключи каждые 0,25 с; Hero → подлёт к розовой арке → калитка на уровне глаз → над аркой → беседка → качели спереди
  и сбоку → над фонтаном → Hero. Камера делает один оборот по рысканию; шов цикла задан тем же положением и наклоном касательной.
- Play Mode (192 фазы за 2 цикла): включённых камер **1** (Main Camera, тег MainCamera, 1 AudioListener); шов t=24 против t=0
  **0,0001 м / 0,000°**; макс. шаг 1,96 м / 12,7° за 0,25 с; минимальная высота камеры 1,90 м; касаний коллайдеров пака сферой 0,4 м — **0**;
  камера внутри bounds рендереров — **0**; ближе всего в кадре калитка на 7,3 с (3,6 м) и качели на 16,5 с (4,8 м). Осмотрены 7 кадров тура.
- Все три сцены (edit mode): камер 1, включённых 1, Main Camera 1, AudioListener 1, неактивных объектов 0, отсутствующих префабов 0.
  Компоненты MonoBehaviour в сценах — только URP Additional*Data и Volume.

## 7. Повторный аудит (копии скриптов аудита, вывод в scratchpad)

- Расстановка по мешам (622 экземпляра в 6 CMP + 3 сценах): висящих > 0,01 м **0**, утопленных > 0,03 м **0** (макс. 0,010 — неровность острова);
  пар AABB > 0,05 — 186; глубже 0,05 м — те же 2 ожидаемых случая из аудита (гирлянда Rose_Climbing_Top_Pink обвивает балку перголы 0,141;
  соседние кисти Wisteria 0,070), повторены в 4 контекстах.
- Tris по включённым рендерерам с учётом всей цепочки родителей (STORE-22), то же правило в билдере (`ImportChecks.Summary`):

| Набор | LOD0 | LOD1 |
|---|---|---|
| 60 одиночных префабов (min 36 Lattice_Post, max 2 722 Arch_Iron; 9 LODGroup) | **47 678** | **7 014** |
| 3 анимированных варианта (Gate 1 264/0, Hook 600/0, Swing 580/436) | 2 444 | 436 |
| Все 63 предметных префаба | **50 122** | **7 450** |
| CMP FountainParterre / GazeboRetreat / PergolaTerrace / RoseArchEntrance / WalledPondCorner / WildlifeLawn | 14 890 / 15 808 / 11 664 / 13 378 / 9 102 / 7 808 | 5 370 / 2 152 / 276 / 1 952 / 0 / 1 480 |

  Было (аудит): 47 604 / 6 256. Выключенных объектов и рендереров 0, поэтому «включённые» = «все».
- Неиспользуемые файлы: корни 74 (69 префабов + 3 сцены + 2 документа), файлов 166, неиспользуемых **0**; внешние зависимости — пакет URP.
- `.work/ImportReport_CottageGardenDecor.txt` пишет Build Prefabs: строки префабов (+ `colliders N`, число пар LOD1, issue при непарном `_Low1`),
  строки вариантов, итоги STORE-22 и таблица коллайдеров. Issues остаются те же 3 по конструкции: Lattice_Panel min Y 0,050, Pond_Water 0,340,
  Wisteria_Drape −0,856.

## Изменённые и новые файлы

- Код обёртки: новые `CottageGardenDecorPrefabBuilder.cs`, `CottageGardenDecorColliders.cs`, `CottageGardenDecorAnimated.cs`,
  `CottageGardenDecorDemoTour.cs`; изменены `CottageGardenDecorPackBuilder.cs` (Build, ключи PrefabNames, без RemoveColliders),
  `CottageGardenDecorCatalogScene.cs` (пол, подписи, RestOnFloor), `CottageGardenDecorSceneFinalize.cs` (2 ряда, Fit, каталог, тур),
  `CottageGardenDecorImportChecks.cs` (Summary).
- Пак: 22 FBX, 60 префабов (коллайдеры), `Art/Prefabs/Animated/` (3 варианта, 3 клипа, 3 controller), `Demo/Animations/` (клип + controller тура),
  3 сцены, материал `FMS_Garden_Demo_CatalogFloor.mat`.

## Замечания для оркестратора

1. Общий `PackConfig.PrefabPath` не умеет папку `Animated/` — для layout-строк с `*_Animated` нужен параметр папки в общем PackTools
   (на master, отдельно), пока путь даёт `CottageGardenDecorAnimated.PathOf`.
2. `CottageGardenDecorPrefabBuilder` — копия общего билдера; после переноса `BeforeSave` из Farm-Machinery на master заменить вызовом
   `PackPrefabBuilder.Build` с `Config.BeforeSave` (урок для master: STORE-21).
3. Медиа магазина в этой порции не обновлялись: на старых кадрах калитка/качели статичны, Demo_Catalog и Compositions выглядят иначе;
   для видео (STORE-24) теперь есть клипы калитки, качелей и корзины и тур камеры.
4. Необязательно (из аудита, не менялось): раздвинуть кисти Wisteria на ~0,07 м в PergolaTerrace.
5. Вне пака без изменений с моей стороны: неотслеживаемый `Assets/Resources/` (BillingMode.json) — не коммитить (U-FIX-06).
