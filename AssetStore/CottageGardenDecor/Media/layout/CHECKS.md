# Cottage Garden Decor — проверка медиа v2, Э12

Сборка из готовых Unity-рендеров [raw_v2](../raw_v2/MANIFEST.md) выполнена на Python 3 с Pillow 12.3.0. Запуск из корня репозитория.

```powershell
python AssetStore/CottageGardenDecor/Media/layout/build_media.py
```

## Финальные изображения

В [final](../final) лежат 18 непрозрачных PNG RGB, включая два мастера. Строки галереи 05–16 идут в порядке раздела Gallery order из манифеста. Технический рендер с исходным номером 09 завершает галерею под номером 16.

| Файл | Размер, пиксели | Источник в raw_v2 |
|---|---:|---|
| `01_Icon.png` | 160×160 | `IconSource.png`, кроп |
| `01_Icon_1024.png` | 1024×1024 | `IconSource.png`, мастер из того же кропа |
| `02_Card.png` | 420×280 | `Card.png`, плашки |
| `02_Card_1260x840.png` | 1260×840 | `Card.png`, мастер с плашками |
| `03_Cover.png` | 1950×1300 | `Cover.png`, плашки |
| `04_Social.png` | 1200×630 | `Social.png` |
| `05_Hero.png` | 2400×1600 | `05_Hero.png` |
| `06_DetailsA.png` | 2400×1600 | `06_DetailsA.png` |
| `07_Closeups.png` | 2400×1600 | `08_Closeup_*.png`, 2×2 |
| `08_DetailsB.png` | 2400×1600 | `07_DetailsB.png` |
| `09_Compositions.png` | 2400×1600 | `12_Compositions_*.png`, 3×2 |
| `10_Demo.png` | 2400×1600 | `10_Demo.png` |
| `11_Modules.png` | 2400×1600 | `13_Modules.png` |
| `12_VariantsA.png` | 2400×1600 | `11a_Variants.png` |
| `13_VariantsB.png` | 2400×1600 | `11b_Variants.png` |
| `14_CatalogA.png` | 2400×1600 | `14a_Catalog.png` |
| `15_CatalogB.png` | 2400×1600 | `14b_Catalog.png` |
| `16_Technical.png` | 2400×1600 | `09_Technical.png`, две метки LOD |

Плитки внутри коллажей перечислены слева направо, сверху вниз.

- Closeups: Swing, TopiaryUrn, InsectHotelBirdbath, IronArchPond. Промежутки 12 px по горизонтали и 8 px по вертикали взяты в цвете неба.
- Compositions: RoseArchEntrance, PergolaTerrace, GazeboRetreat, FountainParterre, WalledPondCorner, WildlifeLawn. Каждая плитка сохранена в исходном размере 800×800.

## Самопроверка

- Pillow подтвердил точный состав каталога, формат PNG RGB, размеры и декодирование всех 18 файлов. Social и девять одиночных кадров галереи побайтно совпадают с исходниками. Сравнение пикселей подтвердило порядок и содержимое плиток, сохранность рендера над плашками Card/Cover и расположение отличий на техническом кадре только в областях двух подписей.
- Все 18 финалов просмотрены по отдельности в исходном размере (STORE-24). На Card при 420×280 читаются название и слоган. Арка различима при 160×160 и [60×60](../../../../.work/pipeline/CottageGardenDecor/media_checks_v2/01_Icon_60_check.png). Островки на Card и Cover целиком выше плашек.
- На Card и Cover видны только `COTTAGE GARDEN DECOR` и `LOW POLY COTTAGE GARDEN`. Место слева под логотип свободно. На Icon, Social и обычных кадрах галереи текста нет. На техническом кадре две подписи непосредственно на фоне: `LOD0 · 2,314 tris` слева и `LOD1 · 1,122 tris` справа. Числа совпадают со строкой 49 для `STR/FMS_Garden_Gazebo` (STR-06) в [ImportReport_CottageGardenDecor.txt](../../../../.work/ImportReport_CottageGardenDecor.txt#L49).
- В принятом исходнике `06_DetailsA` верхняя граница срезает кончик шпиля фоновой беседки, а справа сцена продолжается за кадром. Главная арка и передние клумбы целиком в кадре. В трёх панелях Closeups исходные кадры местами срезают край подложки диорамы, при этом сами предметы целиком в кадре. В `08_DetailsB` деревянная арка частично перекрывает вход в беседку, как отмечено в [приёмке рендеров](../../../../planning/CottageGardenDecor/reviews/renders_v2.md).
- Изображения собраны из `raw_v2`. Генераций 0, отклонённых попыток 0. Проверка ограничена локальными PNG, видео и форма портала вне этой порции.

## Удалённые файлы v1

- `06_FullCollection.png`
- `06b_FullCollection.png`
- `08_VariantsAndModules.png`
- `09_Technical.png`
- `10_DemoAndVersion.png`
- `11_CategoryDetails.png`
- `12_Compositions.png`
- `13_Materials.png`
- `14_UnityAndComparison.png`

Обновлены на месте восемь одноимённых файлов v1: `01_Icon.png`, `01_Icon_1024.png`, `02_Card.png`, `02_Card_1260x840.png`, `03_Cover.png`, `04_Social.png`, `05_Hero.png`, `07_Closeups.png`.
