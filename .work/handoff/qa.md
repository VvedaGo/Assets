# QA handoff — Farm Processing 1.0.0, раунд 2 (2026-12-03, после исправлений)

Полный отчёт: `AssetStore/FarmProcessing/QA/Release/QA_REPORT_2.md`, доказательства в `QA/Release/round2/`.
Раунд 1 (`QA_REPORT.md`) — история; его экспорт перезаписан.

## Вердикт: RELEASE CANDIDATE — ДА

До отправки: лид — `<PACKAGE_SIZE>`, «Tested with», D7; владелец — 3.1.a, AI-вопросы, сайт (4.1.a), цена, категория, email, визуальная приёмка.

## Экспорт

`AssetStore/FarmProcessing/Release/FarmProcessing_1.0.0.unitypackage` — **3 888 611 байт**,
sha256 `1cca8332345253f16c8a0df5ffd995735b51c5b1b9753d4505e4b20f618e29fb`.
318 записей, всё в `Assets/FarmProcessing`, скриптов 0, только `Recurse`. `Release/` в `.gitignore`.
Tested with: Unity 6000.3.10f1 + URP 17.3.0, чистый импорт в пустой проект, Editor Play Mode на Windows.

## Файлы
Против раунда 1 изменён 31 файл, по содержимому только ожидаемое; LOD0, пивоты, материалы, атласы прежние. LOD1 19 848, BoxCollider 77. Все 16 клипов идентичны; двор без задеваний во всех клипах. Тексты и числа совпали; медиа 27/27, видео декодируется.

## Импорт/компиляция
Новый пустой проект: 0 ошибок и предупреждений пакета; 93 префаба и 3 сцены без missing и розового.

## Play Mode (не batchmode)
3 сцены и DoorOpen/DoorClose: 0 ошибок и предупреждений.

## Asset Store Validator
12.0.6, 3D: 37/37 Pass (`round2/asset_store_validator.txt`).

## Не проверено
Player build, Mobile RP, игровая физика, другие версии, живая форма портала, YouTube, подпись C2PA, пересборка с нуля, попиксельный перерендер кадров вне двора.

## Дефекты
D1, D2, D3, D4, D6 — закрыты. D5 — ждёт лида (размер и Tested with). D7 (minor, не блокирует, лид/publish) — обновить служебный текст карточки: подтверждение лида про Claude в п. 12 и пп. 1–2 «Не готово / не проверено».

## Editor
Основной (PID 32496) и временный (PID 37880) закрыты. Открыт только чужой Carswarnew (PID 10564). `Assets`/`ProjectSettings` моими действиями не изменены.
