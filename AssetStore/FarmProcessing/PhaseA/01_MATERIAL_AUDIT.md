> **АРХИВ (фаза A, коммит `eb7f94b`).** После фазы B: 44 текстуры, 44 модельных материала + 2 демо; действующие числа — `../PACKAGE_METADATA.md`.

# Фаза A: аудит материалов и файлов `Assets/FarmProcessing`

2026-12-03. Статический анализ файлов (GUID в `.mat`, `.prefab`, `.unity`, `.fbx.meta`, `.asset`, `ProjectSettings`). Unity не запускался. Состояние репозитория: коммит `eb7f94b`, до интеграции переделанных прессов и анимаций.

## 1. Итог: 78 материалов, а не 73

| Группа | Файлов `.mat` | Используются | Где |
|---|---:|---:|---|
| Материалы моделей, `Art/Materials` | 73 | 73 | каждый назначен ровно в своём одиночном префабе; remap в FBX нет |
| Демо-фоны, `Demo/Materials` | 5 | 4 | по одному на сцену |
| **Всего** | **78** | **77** | |

Цифра «73» в старой карточке и документации считает только материалы моделей. Верная формулировка: `73 model materials + demo materials (отдельно)`.

### Демо-материалы

| Материал | Ссылки |
|---|---|
| `M_Demo_Backdrop_Demo_Catalog.mat` | `Demo_Catalog.unity` |
| `M_Demo_Backdrop_Demo_Compositions.mat` | `Demo_Compositions.unity` |
| `M_Demo_Backdrop_Demo_Media.mat` | `Demo_Media.unity` |
| `M_Demo_Backdrop_Demo_WorkshopCourtyard.mat` | `Demo_WorkshopCourtyard.unity` |
| **`M_Demo_Backdrop.mat`** (guid `c70032ccc66937a45b0eab785e1cfea8`) | **нет ни одной** |

## 2. Для Unity-роли (в `Assets/` ничего не менялось)

1. **Неиспользуемый файл:** `Assets/FarmProcessing/Demo/Materials/M_Demo_Backdrop.mat`. `PackSceneBuilder.BuildBackdrop` создаёт только имена с суффиксом сцены, ссылок по GUID нет. Это наследие первой версии, кандидат на удаление вместе с `.meta`.
2. **Дубли (риск по правилу 2.1.c «Packages do not contain any duplicate, unusable, or redundant files»).** 73 PNG-атласа дают только **43 уникальных по байтам**; 73 материала дают только **43 различных по настройкам** (сравнение без имени, с заменой GUID текстуры на хэш файла и без служебного блока URP `AssetVersion`). Лишних: 30 материалов и 30 текстур.

| Размер группы | Предметы с одинаковым атласом и материалом |
|---:|---|
| 26 | FUR03 FUR04 FUR06 FUR07 FUR11 FUR12 MOD01 MOD07 MOD09 MOD11 MOD12 PRD01 TOL01 TOL02 TOL03 TOL04 TOL05 TOL06 TOL07 TOL09 TOL11 TOL12 TOL13 TOL14 TOL15 TOL16 |
| 3 | FUR01 FUR09 MOD10 |
| 3 | MOD03 MOD04 MOD05 |
| 2 | STA05 STA10 (оба в переделке, группа может измениться) |

   Решение за Unity-ролью и лидом: свести к 43 (или меньше) общим материалам. Если сведут, меняются числа в карточке, документации и кадре Materials, а также фраза «one material per item».

3. **Камеры в демо-сценах:** компонентов `Camera` — Courtyard 4, Catalog 5, Media 7, Compositions 8. Это съёмочные камеры; при Play покупатель увидит только одну из них. Проверить в Editor: оставить одну главную или добавить переключение. Документация сейчас говорит «Open a scene and press Play».
4. **Ось «вперёд» (риск по 2.4.d «Meshes have their positive Z axis facing forward»).** Комментарий в `FarmProcessingCourtyard.txt`: камера стоит на −Z, а `rot 0` = модель смотрит в камеру; `Tools/README.md`: «−Z forward baked». Похоже, фронт моделей направлен в **−Z**. Это вывод из текста, в Editor не проверено.
5. `Demo_Media.unity` — съёмочная сцена. Решить, входит ли она в поставку.

## 3. Прочие подтверждённые цифры (устареют после переделки STA-02/05/10)

| Параметр | Значение | Как проверено |
|---|---|---|
| FBX | 73 | счёт файлов |
| Префабы | 81 = 73 одиночных + 8 CMP | счёт файлов |
| Текстуры | 73 PNG, 43 уникальных; в каждой 13–16 цветов; filter mode Point (73/73) | PIL, md5, `.meta` |
| BoxCollider | на всех 73 одиночных префабах; MeshCollider 0 | текст префабов |
| LOD Group | 12 префабов (станции) | текст префабов |
| Animator / Animation / MonoBehaviour в одиночных префабах | 0 / 0 / 0 | текст префабов |
| Треугольники LOD0 | сумма 63 924; min 28 (MOD_06); max 3 384 (STA_10) | `.work/ImportReport_FarmProcessing.txt`, пересчитано |
| Скриптов в `Assets/FarmProcessing` | 0 | поиск `*.cs` |
| Размер папки | 5 626 462 байт | `du -sb` (не размер `.unitypackage`) |
| C2PA-метки в 73 PNG пакета | нет | поиск чанка `caBX` |

Воспроизведение: временные скрипты лежат в scratchpad сессии и в репозиторий не добавлялись.
