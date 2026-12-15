# BMW 1 M Coupé × Winter R16

Два независимых рекламных концепта с украинскими титрами. Цены, пробег и характеристики лотов условны. По 30 секунд, 900 кадров, 1080 × 1350, 30 fps, BT.709, стерео 48 кГц.

| Фильм | Публикация | Монтаж в Blender | Мастер |
| --- | --- | --- | --- |
| A · BMW v5 | [Пробіг крутили?](https://youtube.com/shorts/SD8horpLoWY) | [Скачать ZIP, 95 МБ](https://github.com/kiku-jw/avtobrat-motion/releases/download/media-v1/Blender-BMW-1M.zip) | [MP4](https://github.com/kiku-jw/avtobrat-motion/releases/download/media-v1/01-BMW-1M-v5.mp4) |
| B · R16 v4 | [Брати, є зима?](https://youtube.com/shorts/mHkIA2jAYV8) | [Скачать ZIP, 107 МБ](https://github.com/kiku-jw/avtobrat-motion/releases/download/media-v1/Blender-Winter-R16.zip) | [MP4](https://github.com/kiku-jw/avtobrat-motion/releases/download/media-v1/02-Winter-R16-v4.mp4) |

<p><img src="artwork/01-BMW-1M-v5.jpg" width="36%" alt="BMW 1 M Coupé"> <img src="artwork/02-Winter-R16-v4.jpg" width="36%" alt="Колёса R16"></p>

## Быстрый монтаж

Распакуйте один из архивов выше и откройте файл `.blend` в Blender 5.1.2. Сохраните рядом папку `Media`. Кадры в Blender идут от 1 до 900, в исходном коде от 0 до 899. Проекты открываются на характерном кадре каждого фильма. Клавиша Shift + ← возвращает в начало.

- На третьей дорожке лежит картинка без наложенных титров, разрезанная по исходным склейкам. У BMW 14 планов, у R16 их 12.
- Четвёртая дорожка содержит анимированные титры с прозрачностью. Отдельные фразы можно двигать, скрывать или заменять. Для смены слов с исходной анимацией используйте `titles.json`.
- Первая дорожка воспроизводит утверждённый микс. Чтобы поменять музыку, отключите первую дорожку, включите вторую с шумами и добавьте свою музыку. Если включить обе сразу, шумы удвоятся.
- Для экспорта используйте Render → Render Animation. Результат попадёт в `Exports`. Задайте отдельное имя для следующей версии.

Это монтажные таймлайны. Исходные 3D-сцены написаны на Python и Metal. Для полной точности исходного рендера используйте сборку ниже. На корпусах и в приборной панели есть надписи, которые входят в геометрию или текстуру.

## Изменить цену, заголовок или финальную фразу

Нужны Python 3.12, FFmpeg с libx264 и ffprobe. Для автоматической загрузки нужен GitHub CLI с доступом к этому закрытому репозиторию. Для обычного монтажа в Blender этих зависимостей нет.

```sh
git clone https://github.com/kiku-jw/avtobrat-motion.git
cd avtobrat-motion
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python restore.py A
python edit.py A --frame 710
```

Измените в [titles.json](titles.json) поле `A.price` или `B.price`, а общий финал в разделе `CTA`. Для R16 обе цены меняются одним полем. Проверяйте длинные фразы на телефоне. Цвет, маски, межбуквенные интервалы, положения и анимация находятся в [src/lettering.py](src/lettering.py).

```sh
python edit.py A --frame 710
python edit.py A
python restore.py B
python edit.py B --frame 540
python edit.py B --frame 772
python edit.py B
```

Все новые файлы появляются в `out/`. Мастера остаются в `masters/`. Команда `python edit.py A --mode titles` создаёт независимый RGBA MOV. Чтобы перенести правку в Blender, замените одноимённый файл в **копии** папки Media и заново откройте проект. Для экспорта одних титров исходные кадры скачивать не нужно. Режим `--mode clean` выдаёт картинку без графического слоя с готовым звуком, `--mode mobile` создаёт лёгкую копию. Свой микс можно задать через `--audio mix.wav` длительностью ровно 30 секунд в стерео 48 кГц.

## Изменить сцену или звук

```sh
python restore.py scene audio
python scene.py A 710 --draft
python scene.py B 410 --draft
python scene.py A 710
python edit.py A --frame 710
```

- Для собственных 3D-кадров нужны macOS, Metal с поддержкой трассировки лучей, clang++, pkg-config и libpng. В `--draft` кадры пишутся в `out/draft/`. Полный рендер попадает в `overrides/A/` или `overrides/B/`. Такая замена автоматически участвует в следующем экспорте. Чтобы вернуться к оригиналу, перенесите замену из этой папки. Для диапазона задайте первый кадр и номер после последнего, например `python scene.py A 647 759`.
- У BMW базовые камера и сцена находятся в [src/filmA.py](src/filmA.py). Для кадров 0–11, 647–758 и 810–899 приоритет имеют [src/pickups](src/pickups). Там находятся обновлённое лаковое покрытие, окружение для отражений и финальная петля. Для R16 начните с [src/filmB.py](src/filmB.py), [контакта протектора](src/contacts.py) и [льда](src/coldground.inc).
- В `geometry.zip` входят подготовленные сценические данные, исходный OBJ автомобиля, освещение и процедурная геометрия. Запуск `scene.py` использует готовые сетки. Вспомогательные генераторы в `src/modelling/` сохранены для более глубоких правок. Для повторного моделирования боковины нужны локальные Akrobat Black и Unbounded Bold. Обычный рендер от них не зависит.
- Музыку можно оставить из утверждённого мастера. Для повторного сведения из исходных записей потребуются libsndfile и локальные MP3 с контрольными суммами из [A.json](references/A.json) и [B.json](references/B.json). Команды `python remix.py A /path/to/mk677.mp3` и `python remix.py B /path/to/mk318.mp3` создают в `out/` полный WAV, отдельные шумы и карту событий. Коды сведения находятся в [car_audio.py](src/car_audio.py) и [wheels_audio.py](src/wheels_audio.py).
- Для создания нового таймлайна заново соберите `clean` и `titles`, восстановите `audio`, затем выполните `blender -b --factory-startup --app-template Video_Editing --disable-autoexec --python-exit-code 1 --python tools/timeline.py -- A`. Результат появится в `out/assembly/`.

## Восстановление и контроль

В [закрытом релизе](https://github.com/kiku-jw/avtobrat-motion/releases/tag/media-v1) хранятся тяжёлые материалы, в Git лежат источники и [контрольные суммы](references/SHA256SUMS). Нужный пакет можно установить отдельно через `python restore.py A`, `B`, `scene`, `audio` или `blender`. Если файлы релиза скачаны вручную, добавьте `--from-dir /path/to/downloads`. Загрузчик сверяет SHA-256 архива и каждого файла, останавливается при несовпадении и сохраняет пользовательские правки.

```sh
python restore.py all
python restore.py all --check
python verify.py A B
python edit.py A
python edit.py B
python verify.py A B --full
```

Последняя команда рассчитана на неизменённые титры и пустые папки замен. Она сравнивает картинку по всем 900 кадрам и проверяет побайтное совпадение AAC. При повторном кодировании H.264 отдельные байты могут отличаться. Если нужен точно опубликованный файл, берите мастер из релиза.

## Источники и права

Оба фильма созданы для портфолио. Связи с производителем или реальной продажей нет. Звук мотора составной. [Модель BMW и источник спецификаций](references/BMW.txt), [освещение Poly Haven и 57 записей Freesound](references/sources.json). Лицензионные файлы шрифтов хранятся рядом с ними в [fonts](fonts).

В A звучит [Epical Drums 02, Grigoriy Nuzhny](https://mixkit.co/free-stock-music/cinematic/), в B — [Thunder, Arulo](https://mixkit.co/free-stock-music/hip-hop/). [Условия Mixkit](https://mixkit.co/license/modal/musicFree/) распространяются на эти записи. Исходные MP3 не включены. Аудио в монтажных архивах — сведение для соответствующего ролика. Для другого использования проверяйте права отдельно.
