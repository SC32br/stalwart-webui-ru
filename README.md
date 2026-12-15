# Stalwart WebUI на русском языке

[English version](README.en.md)

Неофициальный русский перевод веб-интерфейса [Stalwart Mail Server](https://stalw.art) — админки, портала самообслуживания и страниц учётной записи.

- Основа: **Stalwart WebUI v2.2.0** (для сервера **Stalwart ≥ 1.2.4**).
- Версия перевода: **2.2.0-ru.11**.
- Переведено: все 721 статических ключа интерфейса (в русском файле 759 ключей с формами множественного числа) и 100 % подписей схемы сервера — 7 533 строки (названия разделов, полей, описаний, списков, перечислений). Из них 283 оставлены как в оригинале намеренно: имена протоколов, алгоритмов и продуктов (SMTP, DKIM, HMAC-SHA256, FoundationDB…).
- Часовые пояса и названия языков показывает сам браузер через `Intl` («Europe/Moscow — Москва, стандартное время (GMT+3)»).
- Язык задаётся при сборке (`VITE_FORCE_LOCALE=ru`) и не зависит от браузера и языка учётной записи. Формат дат и чисел — ru-RU, единицы размера — Б/КБ/МБ/ГБ/ТБ.

По-английски остаются данные, которые сервер хранит в базе и не отдаёт через схему (кроме типовых значений из `storedText.ts`), тексты ошибок сервера и выражения конфигурации.

> Это неофициальный перевод, не связанный со Stalwart Labs LLC.

## Лицензия

Stalwart WebUI распространяется под **AGPL-3.0-only OR LicenseRef-SEL**. Этот перевод и изменения кода — производная работа и распространяются на условиях **AGPL-3.0-only** (полный текст в [LICENSE](LICENSE)). Если вы раздаёте собранный zip или даёте к нему доступ по сети, вы обязаны предоставить получателям исходный код этой сборки (этот репозиторий + upstream v2.2.0) на условиях AGPL. Авторство и сторонние источники — в [NOTICE.md](NOTICE.md).

## Состав

| Путь | Что это |
|---|---|
| `ru.patch` | патч кода относительно webui v2.2.0: подключение русского языка, перевод схемы, перевод хранимых текстов, единицы размера, суффикс версии |
| `i18n/part1.py`, `i18n/part2.py` | перевод статических строк интерфейса (ключ → текст) |
| `i18n/dict_*.py`, `i18n/full/tr_*.tsv` | перевод подписей схемы сервера |
| `i18n/full/queue_frozen.json` | очередь строк схемы, на которую ссылаются номера в `tr_*.tsv` |
| `i18n/gen_ru.py`, `i18n/gen_schema_dict.py` | собирают `ru.json` и `schema-ru.json` из словарей и проверяют ключи и плейсхолдеры |
| `upstream-schema/` | схемы Stalwart v1.2.4 (`resources/schema/*.json.gz` из исходников сервера), нужны генератору словаря схемы |
| `build-ru.sh` | сборка `out/webui-ru.zip` |
| `tools/mkzip.py` | воспроизводимая упаковка (фиксированное время файлов) |
| `tools/coverage.py` | проверка покрытия перевода схемы |
| `tools/check_generated.py` | сверка словарей с `ru.patch` |
| `glossary.md` | глоссарий и правила перевода |

Готовый zip в репозиторий не входит; его можно выложить файлом к GitHub Release.

## Сборка

Нужны: Node.js (проверено на 24.x) с npm, Python 3, `git`, `patch`, `unzip`.

```sh
git clone <адрес этого репозитория> stalwart-webui-ru
cd stalwart-webui-ru
./build-ru.sh -ru.11
```

Скрипт:
1. берёт исходники webui v2.2.0: клонирует `https://github.com/stalwartlabs/webui.git` (тег v2.2.0) в `.work/`, либо использует локальную копию, если задать `WEBUI_SRC=/путь/к/webui` (git-клон или распакованный архив тега);
2. накладывает `ru.patch`;
3. заново собирает `ru.json` и `schema-ru.json` из словарей `i18n/` и сверяет их с патчем;
4. собирает интерфейс (`npm ci`, `npm run build`) и упаковывает `out/webui-ru.zip`, `out/webui-ru-<хеш>.zip` и `out/webui-ru.zip.sha256`.

Вручную, без скрипта:

```sh
git clone --depth 1 --branch v2.2.0 https://github.com/stalwartlabs/webui.git webui
cd webui && patch -p1 < ../ru.patch
WEBUI_DIR="$PWD" python3 ../i18n/gen_ru.py
WEBUI_DIR="$PWD" python3 ../i18n/gen_schema_dict.py
npm ci && VITE_FORCE_LOCALE=ru VITE_BUILD_SUFFIX=-ru.11 npm run build
cd dist && zip -r ../../webui-ru.zip .
```

Проверка покрытия перевода:

```sh
python3 tools/coverage.py                                   # по схеме Stalwart v1.2.4 из upstream-schema/
python3 tools/coverage.py --schema schema.json              # по схеме вашего сервера (ответ /api/schema)
cd i18n/full && python3 check_tr.py                         # ошибки в переводах схемы (плейсхолдеры, коды)
```

## Установка на Stalwart

Stalwart хранит веб-интерфейс как объект реестра `Application` с полем `resourceUrl`. Туда можно указать `file://`-путь к zip внутри контейнера или на сервере. Подпись архива не проверяется, проверяется только `stalwart-app.json` (id `webui`, major 2, `minServerVersion`).

Имя файла с хешем (`webui-ru-<хеш>.zip`) нужно потому, что сервер кеширует загруженный бандл: новый zip с тем же именем может не подхватиться. Для каждой новой сборки — новое имя.

### Docker

1. Скопируйте zip на хост, например в `./webui/webui-ru-<хеш>.zip`.
2. Смонтируйте каталог в контейнер только для чтения. В `docker-compose.yml`:

   ```yaml
   services:
     stalwart:
       volumes:
         - ./webui:/opt/stalwart-webui:ro
   ```

   и пересоздайте контейнер: `docker compose up -d --no-deps stalwart`.
3. Укажите `resourceUrl`. Через CLI Stalwart (`stalwart-cli`, вход администратором):

   ```sh
   stalwart-cli query Application
   stalwart-cli update application <id> --field resourceUrl=file:///opt/stalwart-webui/webui-ru-<хеш>.zip --field autoUpdateInterval=315360000000
   docker restart stalwart
   ```

   То же можно сделать через JMAP-метод `x:Application/set`:

   ```json
   {"update": {"<id>": {"resourceUrl": "file:///opt/stalwart-webui/webui-ru-<хеш>.zip", "autoUpdateInterval": 315360000000}}}
   ```

   Большой `autoUpdateInterval` (около 10 лет) нужен, чтобы сервер не заменил русский интерфейс официальным английским с GitHub.
4. Проверьте: `curl -s http://127.0.0.1:8080/admin/ | grep -o 'assets/index-[^"]*js'` — имя файла должно совпасть с тем, что лежит в zip (`unzip -l webui-ru-<хеш>.zip | grep 'assets/index-'`).

### Без Docker

Положите zip, например, в `/opt/stalwart/webui/webui-ru-<хеш>.zip` (файл должен быть доступен на чтение пользователю, от которого работает Stalwart), задайте `resourceUrl=file:///opt/stalwart/webui/webui-ru-<хеш>.zip` и перезапустите службу (`systemctl restart stalwart`).

Перезапуск Stalwart занимает около 10 секунд; на это время почта недоступна.

## Откат

Вернуть официальный английский интерфейс:

```sh
stalwart-cli update application <id> --field resourceUrl=https://github.com/stalwartlabs/webui/releases/download/v2/webui.zip --field autoUpdateInterval=7776000000
docker restart stalwart     # или systemctl restart stalwart
```

Вернуться к предыдущей русской сборке: то же самое, но `resourceUrl=file:///opt/stalwart-webui/webui-ru-<старый хеш>.zip`. Поэтому старые zip лучше хранить рядом.

## Обновление под новую версию Stalwart / webui

1. Узнайте, какая версия webui идёт с новым сервером, и возьмите её тег.
2. Попробуйте наложить `ru.patch` на новый тег: `patch -p1 --dry-run < ru.patch`. Конфликты правьте вручную.
3. Пересоберите словари и проверьте ключи: `gen_ru.py` печатает `MISSING` / `EXTRA` для статических строк; новые ключи добавьте в `i18n/part1.py` или `part2.py`.
4. Положите схемы нового сервера (`resources/schema/schema.json.gz`, `schema_oss.json.gz`) в `upstream-schema/` и запустите `tools/coverage.py`. Непереведённые строки попадут в `out/untranslated.txt`; переведите их и добавьте в новый `i18n/full/tr_NNN.tsv` (формат `id<TAB>перевод`, номера — из очереди; `next_chunk.py` печатает непереведённые строки).
5. Обновите `ru.patch` (`git diff` относительно нового тега), поменяйте версию в README и соберите с новым суффиксом, например `-ru.12`.
