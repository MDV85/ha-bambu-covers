<p align="center">
  <img src="https://raw.githubusercontent.com/MDV85/ha-bambu-covers/main/images/logo.png" width="120" alt="Bambu Covers logo">
</p>

<h1 align="center">Bambu Covers</h1>

<p align="center">
  <b>Обложки моделей Bambu Lab</b> · <b>Bambu Lab model covers</b>
</p>

<p align="center">
  <a href="https://www.home-assistant.io/"><img src="https://img.shields.io/badge/Marketplace-Custom-41BDF5.svg" alt="Marketplace Custom"></a>
  <a href="https://github.com/MDV85/ha-bambu-covers/releases"><img src="https://img.shields.io/github/v/release/MDV85/ha-bambu-covers" alt="Release"></a>
  <img src="https://img.shields.io/github/license/MDV85/ha-bambu-covers" alt="License">
</p>

<p align="center">
  Зберігає обкладинки моделей з принтера Bambu Lab, щоб показувати їх в історії друку.<br>
  Сохраняет обложки моделей с принтера Bambu Lab, чтобы показывать их в истории печати.<br>
  Saves model covers from your Bambu Lab printer to show them in the print history.
</p>

<p align="center">
  <img src="https://raw.githubusercontent.com/MDV85/ha-bambu-covers/main/images/made-in-ua.png" height="40" alt="Зроблено в Україні з любов’ю">
</p>

<p align="center">
  <a href="#ua"><img src="https://img.shields.io/badge/README-%D0%A3%D0%BA%D1%80%D0%B0%D1%97%D0%BD%D1%81%D1%8C%D0%BA%D0%B0-f9a825?style=for-the-badge" alt="README Українська"></a>
  &nbsp;
  <a href="#ru"><img src="https://img.shields.io/badge/README-%D0%A0%D1%83%D1%81%D1%81%D0%BA%D0%B8%D0%B9-c2185b?style=for-the-badge" alt="README Русский"></a>
  &nbsp;
  <a href="#en"><img src="https://img.shields.io/badge/README-English-1565c0?style=for-the-badge" alt="README English"></a>
</p>

---

<a id="ua"></a>
<h2 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-bambu-covers/main/images/heading-ua.png" height="45" alt="Українська · Ukrainian"></h2>

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-bambu-covers/main/images/h-ua-features.png" height="42" alt="Можливості"></h3>

- **Обкладинка кожного друку:** під час нового друку інтеграція бере картинку моделі прямо з Home Assistant і зберігає її.
- **Останні N картинок:** за замовчуванням 50, зайві видаляються самі. Кількість змінюється в налаштуваннях інтеграції.
- **Датчик `sensor.bambu_covers`:** у стані кількість картинок, в атрибуті `covers` список «назва завдання → посилання на картинку», а в атрибуті `latest` — посилання на найсвіжішу обкладинку.
- **Сервіс `bambu_covers.clear`:** видаляє всі збережені обкладинки з інтерфейсу.
- **Перенастроювання:** кнопка «Налаштувати» дозволяє змінити вибрані сутності без видалення інтеграції.
- **На всіх пристроях:** картинки лежать на сервері і доступні за адресою `/bambu_covers/...`.
- **Без зайвого:** не потрібні скрипти, автоматизації чи правки `configuration.yaml`.
- **Чисте видалення:** разом з інтеграцією стирається і папка з усіма картинками.
- **Окрема картинка для кожної пластини:** обкладинка запам’ятовується за назвою і вагою друку, тому пластини одного проєкту не плутаються.
- **Свій значок** для світлої і темної теми.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-bambu-covers/main/images/h-ua-market.png" height="42" alt="Встановлення через Marketplace"></h3>

1. Marketplace → ⋮ → **Користувацькі репозиторії**.
2. URL `https://github.com/MDV85/ha-bambu-covers`, категорія **Integration** → **Додати**.
3. Знайдіть **Bambu Covers** → **Завантажити**.
4. Перезапустіть Home Assistant.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-bambu-covers/main/images/h-ua-manual.png" height="42" alt="Ручне встановлення"></h3>

1. Завантажте останній [реліз](https://github.com/MDV85/ha-bambu-covers/releases).
2. Покладіть папку `custom_components/bambu_covers` у `/config/custom_components/`.
3. Перезапустіть Home Assistant.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-bambu-covers/main/images/h-ua-usage.png" height="42" alt="Використання"></h3>

1. Налаштування → Пристрої та служби → **Додати інтеграцію** → **Bambu Covers**.
2. Виберіть обкладинку моделі (`image.<принтер>_cover_image`) і назву завдання (`sensor.<принтер>_task_name`).
3. У картці беріть картинку за назвою завдання:

```js
const covers = states['sensor.bambu_covers'].attributes.covers;
// { "Lamp|73": "/bambu_covers/ab12cd34ef56ab78.png?v=1766000000",
//   "Lamp":    "/bambu_covers/ab12cd34ef56ab78.png?v=1766000000" }
const pic = covers[name + '|' + Math.round(weight)] || covers[name];
```

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-bambu-covers/main/images/h-ua-options.png" height="42" alt="Параметри"></h3>

| Параметр | Опис |
|---|---|
| Обкладинка моделі | Сутність `image` з інтеграції Bambu Lab |
| Назва завдання | Сутність `sensor` з назвою поточного друку |
| Вага друку | Сутність `sensor` з вагою друку (необов’язково, знаходиться сама) |
| Скільки зберігати | Скільки останніх картинок тримати (1–500, за замовчуванням 50) |

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-bambu-covers/main/images/h-ua-remove.png" height="42" alt="Видалення"></h3>

1. Налаштування → Пристрої та служби → **Bambu Covers** → ⋮ → **Видалити**.
2. Папка `/config/bambu_covers` з усіма картинками стирається автоматично.
3. За бажанням приберіть репозиторій з Marketplace: Marketplace → **Bambu Covers** → ⋮ → **Видалити**.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-bambu-covers/main/images/h-ua-limits.png" height="42" alt="Обмеження"></h3>

- Потрібен Home Assistant 2026.3 або новіший.
- Зберігаються тільки нові друки: старих картинок Home Assistant не зберігає.
- Друки з однаковою назвою і вагою мають одну спільну картинку.

---

<a id="ru"></a>
<h2 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-bambu-covers/main/images/heading-ru.png" height="45" alt="Русский · Russian"></h2>

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-bambu-covers/main/images/h-ru-features.png" height="42" alt="Возможности"></h3>

- **Обложка каждой печати:** при новой печати интеграция берёт картинку модели прямо из Home Assistant и сохраняет её.
- **Последние N картинок:** по умолчанию 50, лишние удаляются сами. Количество меняется в настройках интеграции.
- **Датчик `sensor.bambu_covers`:** в состоянии количество картинок, в атрибуте `covers` список «название задания → ссылка на картинку», а в атрибуте `latest` — ссылка на самую свежую обложку.
- **Сервис `bambu_covers.clear`:** удаляет все сохранённые обложки из интерфейса.
- **Перенастройка:** кнопка «Настроить» позволяет изменить выбранные сущности без удаления интеграции.
- **На всех устройствах:** картинки лежат на сервере и доступны по адресу `/bambu_covers/...`.
- **Без лишнего:** не нужны скрипты, автоматизации и правки `configuration.yaml`.
- **Чистое удаление:** вместе с интеграцией стирается и папка со всеми картинками.
- **Отдельная картинка для каждой пластины:** обложка запоминается по названию и весу печати, поэтому пластины одного проекта не путаются.
- **Свой значок** для светлой и тёмной темы.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-bambu-covers/main/images/h-ru-market.png" height="42" alt="Установка через Marketplace"></h3>

1. Marketplace → ⋮ → **Пользовательские репозитории**.
2. URL `https://github.com/MDV85/ha-bambu-covers`, категория **Integration** → **Добавить**.
3. Найдите **Bambu Covers** → **Скачать**.
4. Перезапустите Home Assistant.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-bambu-covers/main/images/h-ru-manual.png" height="42" alt="Ручная установка"></h3>

1. Скачайте последний [релиз](https://github.com/MDV85/ha-bambu-covers/releases).
2. Положите папку `custom_components/bambu_covers` в `/config/custom_components/`.
3. Перезапустите Home Assistant.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-bambu-covers/main/images/h-ru-usage.png" height="42" alt="Использование"></h3>

1. Настройки → Устройства и службы → **Добавить интеграцию** → **Bambu Covers**.
2. Выберите обложку модели (`image.<принтер>_cover_image`) и название задания (`sensor.<принтер>_task_name`).
3. В карточке берите картинку по названию задания:

```js
const covers = states['sensor.bambu_covers'].attributes.covers;
// { "Lamp|73": "/bambu_covers/ab12cd34ef56ab78.png?v=1766000000",
//   "Lamp":    "/bambu_covers/ab12cd34ef56ab78.png?v=1766000000" }
const pic = covers[name + '|' + Math.round(weight)] || covers[name];
```

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-bambu-covers/main/images/h-ru-options.png" height="42" alt="Параметры"></h3>

| Параметр | Описание |
|---|---|
| Обложка модели | Сущность `image` из интеграции Bambu Lab |
| Название задания | Сущность `sensor` с названием текущей печати |
| Вес печати | Сущность `sensor` с весом печати (необязательно, находится сама) |
| Сколько хранить | Сколько последних картинок держать (1–500, по умолчанию 50) |

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-bambu-covers/main/images/h-ru-remove.png" height="42" alt="Удаление"></h3>

1. Настройки → Устройства и службы → **Bambu Covers** → ⋮ → **Удалить**.
2. Папка `/config/bambu_covers` со всеми картинками стирается автоматически.
3. При желании уберите репозиторий из Marketplace: Marketplace → **Bambu Covers** → ⋮ → **Удалить**.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-bambu-covers/main/images/h-ru-limits.png" height="42" alt="Ограничения"></h3>

- Нужен Home Assistant 2026.3 или новее.
- Сохраняются только новые печати: старые картинки Home Assistant не хранит.
- Печати с одинаковым названием и весом делят одну картинку.

---

<a id="en"></a>
<h2 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-bambu-covers/main/images/heading-en.png" height="45" alt="English · Английский"></h2>

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-bambu-covers/main/images/h-en-features.png" height="42" alt="Features"></h3>

- **A cover for every print:** on each new print the integration takes the model picture straight from Home Assistant and saves it.
- **Last N pictures:** 50 by default, older ones are removed automatically. The number can be changed in the integration options.
- **`sensor.bambu_covers`:** the state is the number of pictures, the `covers` attribute maps task name → picture URL, and the `latest` attribute links to the newest cover.
- **`bambu_covers.clear` service:** deletes all saved covers from the UI.
- **Reconfigure:** the "Configure" button lets you change the selected entities without removing the integration.
- **On every device:** pictures are stored on the server and served at `/bambu_covers/...`.
- **Nothing extra:** no scripts, automations or `configuration.yaml` edits.
- **Clean removal:** deleting the integration also deletes the folder with all pictures.
- **A separate picture for every plate:** the cover is stored by print name and weight, so plates of one project don't get mixed up.
- **Own icon** for light and dark themes.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-bambu-covers/main/images/h-en-market.png" height="42" alt="Installation via Marketplace"></h3>

1. Marketplace → ⋮ → **Custom repositories**.
2. URL `https://github.com/MDV85/ha-bambu-covers`, category **Integration** → **Add**.
3. Find **Bambu Covers** → **Download**.
4. Restart Home Assistant.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-bambu-covers/main/images/h-en-manual.png" height="42" alt="Manual installation"></h3>

1. Download the latest [release](https://github.com/MDV85/ha-bambu-covers/releases).
2. Put the `custom_components/bambu_covers` folder into `/config/custom_components/`.
3. Restart Home Assistant.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-bambu-covers/main/images/h-en-usage.png" height="42" alt="Usage"></h3>

1. Settings → Devices & services → **Add integration** → **Bambu Covers**.
2. Pick the model cover (`image.<printer>_cover_image`) and the task name (`sensor.<printer>_task_name`).
3. In your card, look the picture up by task name:

```js
const covers = states['sensor.bambu_covers'].attributes.covers;
// { "Lamp|73": "/bambu_covers/ab12cd34ef56ab78.png?v=1766000000",
//   "Lamp":    "/bambu_covers/ab12cd34ef56ab78.png?v=1766000000" }
const pic = covers[name + '|' + Math.round(weight)] || covers[name];
```

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-bambu-covers/main/images/h-en-options.png" height="42" alt="Options"></h3>

| Option | Description |
|---|---|
| Model cover | The `image` entity from the Bambu Lab integration |
| Task name | The `sensor` entity with the current print name |
| Print weight | The `sensor` entity with the print weight (optional, found automatically) |
| How many to keep | How many recent pictures to keep (1–500, default 50) |

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-bambu-covers/main/images/h-en-remove.png" height="42" alt="Removal"></h3>

1. Settings → Devices & Services → **Bambu Covers** → ⋮ → **Delete**.
2. The `/config/bambu_covers` folder with all pictures is deleted automatically.
3. Optionally remove the repository from Marketplace: Marketplace → **Bambu Covers** → ⋮ → **Remove**.

<h3 align="center"><img src="https://raw.githubusercontent.com/MDV85/ha-bambu-covers/main/images/h-en-limits.png" height="42" alt="Limitations"></h3>

- Requires Home Assistant 2026.3 or newer.
- Only new prints are saved: Home Assistant does not keep older pictures.
- Prints with the same name and weight share one picture.

---

## Ліцензія · Лицензия · License

[MIT](LICENSE) · Зроблено в Україні з любов’ю
