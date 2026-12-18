# Bambu Covers

Сохраняет обложки моделей с принтера Bambu Lab (интеграция [ha-bambulab](https://github.com/greghesp/ha-bambulab)) и хранит последние N картинок, чтобы их можно было показывать в истории печати на дашборде.

Saves Bambu Lab model cover images (from the ha-bambulab integration) and keeps the last N of them for print-history dashboards.

## Возможности
- При каждой новой печати берёт обложку прямо из Home Assistant и сохраняет её в `/config/bambu_covers`.
- Хранит последние N картинок (по умолчанию 50), лишние удаляет. Число меняется в настройках интеграции.
- Датчик `sensor.bambu_covers`: в состоянии — число картинок, в атрибуте `covers` — «название задания → ссылка на картинку».
- Картинки доступны по адресу `/bambu_covers/...`.
- При удалении интеграции папка со всеми картинками стирается.

## Установка
**HACS / Marketplace:** добавьте этот репозиторий как пользовательский (тип «Integration») и установите Bambu Covers.

**Вручную:** скопируйте `custom_components/bambu_covers` в `/config/custom_components/`.

Затем перезапустите Home Assistant: Настройки → Устройства и службы → Добавить интеграцию → **Bambu Covers**, выберите:
- обложку модели (`image.<принтер>_cover_image`);
- название задания (`sensor.<принтер>_task_name`);
- сколько картинок хранить.

## Использование в карточке
```js
const covers = states['sensor.bambu_covers'].attributes.covers; // { "Lamp": "/bambu_covers/ab12cd34ef56ab78.png?v=1766000000" }
```

## Требования
Home Assistant 2026.3 или новее (значок интеграции хранится в папке `brand/`).
