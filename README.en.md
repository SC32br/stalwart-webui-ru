# Stalwart WebUI in Russian

[Русская версия](README.md)

Unofficial Russian translation of the [Stalwart Mail Server](https://stalw.art) web interface (admin UI, self-service portal and account pages).

- Based on **Stalwart WebUI v2.2.0** (for **Stalwart server ≥ 1.2.4**).
- Translation version: **2.2.0-ru.11**.
- Coverage: all 721 static UI keys (759 keys in the Russian file, including plural forms) and 100% of the server schema labels — 7,533 strings. 283 of them are intentionally kept as in the original: protocol, algorithm and product names (SMTP, DKIM, HMAC-SHA256, FoundationDB…).
- Time zones and language names are rendered by the browser via `Intl`.
- The language is fixed at build time (`VITE_FORCE_LOCALE=ru`) and does not depend on the browser or the account locale. Dates and numbers use the ru-RU format.

> This is an unofficial translation, not affiliated with Stalwart Labs LLC.

## License

Stalwart WebUI is licensed under **AGPL-3.0-only OR LicenseRef-SEL**. This translation and the code changes are a derivative work distributed under **AGPL-3.0-only** (full text in [LICENSE](LICENSE)). If you distribute the built zip or make it available over a network, you must provide the corresponding source (this repository + upstream v2.2.0) under the AGPL. Attribution and third-party references: [NOTICE.md](NOTICE.md).

## Layout

| Path | Purpose |
|---|---|
| `ru.patch` | code patch against webui v2.2.0 (Russian locale wiring, schema translation, stored-text translation, size units, version suffix) |
| `i18n/part1.py`, `i18n/part2.py` | static UI strings (key → text) |
| `i18n/dict_*.py`, `i18n/full/tr_*.tsv` | server schema labels |
| `i18n/full/queue_frozen.json` | schema string queue referenced by ids in `tr_*.tsv` |
| `i18n/gen_ru.py`, `i18n/gen_schema_dict.py` | build `ru.json` and `schema-ru.json` from the dictionaries and check keys and placeholders |
| `upstream-schema/` | Stalwart v1.2.4 schemas (`resources/schema/*.json.gz` from the server sources), needed by the schema dictionary generator |
| `build-ru.sh` | builds `out/webui-ru.zip` |
| `tools/` | reproducible packaging, schema coverage check, dictionary/patch consistency check |
| `glossary.md` | glossary and translation rules (Russian) |

The built zip is not stored in the repository; it can be attached to a GitHub Release.

## Build

Requirements: Node.js (tested on 24.x) with npm, Python 3, `git`, `patch`, `unzip`.

```sh
git clone <this repository URL> stalwart-webui-ru
cd stalwart-webui-ru
./build-ru.sh -ru.11
```

The script clones `https://github.com/stalwartlabs/webui.git` at tag v2.2.0 into `.work/` (or uses a local copy if `WEBUI_SRC=/path/to/webui` is set), applies `ru.patch`, regenerates the dictionaries and checks them against the patch, builds the UI and writes `out/webui-ru.zip`, `out/webui-ru-<hash>.zip` and `out/webui-ru.zip.sha256`.

Manual build:

```sh
git clone --depth 1 --branch v2.2.0 https://github.com/stalwartlabs/webui.git webui
cd webui && patch -p1 < ../ru.patch
WEBUI_DIR="$PWD" python3 ../i18n/gen_ru.py
WEBUI_DIR="$PWD" python3 ../i18n/gen_schema_dict.py
npm ci && VITE_FORCE_LOCALE=ru VITE_BUILD_SUFFIX=-ru.11 npm run build
cd dist && zip -r ../../webui-ru.zip .
```

Checks:

```sh
python3 tools/coverage.py                          # against the Stalwart v1.2.4 schema in upstream-schema/
python3 tools/coverage.py --schema schema.json     # against your server's /api/schema
cd i18n/full && python3 check_tr.py
```

## Install on Stalwart

Stalwart keeps its web UI as a registry object `Application` with a `resourceUrl` field, which accepts a `file://` path to a zip inside the container or on the server. Only `stalwart-app.json` is validated (id `webui`, major 2, `minServerVersion`).

Use a file name with a hash (`webui-ru-<hash>.zip`): the server caches the loaded bundle, so a new zip under the same name may not be picked up.

### Docker

1. Copy the zip to the host, e.g. `./webui/webui-ru-<hash>.zip`.
2. Mount the directory read-only in `docker-compose.yml`:

   ```yaml
   services:
     stalwart:
       volumes:
         - ./webui:/opt/stalwart-webui:ro
   ```

   then recreate the container: `docker compose up -d --no-deps stalwart`.
3. Point the UI to the zip (with `stalwart-cli`, logged in as admin):

   ```sh
   stalwart-cli query Application
   stalwart-cli update application <id> --field resourceUrl=file:///opt/stalwart-webui/webui-ru-<hash>.zip --field autoUpdateInterval=315360000000
   docker restart stalwart
   ```

   Or via the JMAP method `x:Application/set`:

   ```json
   {"update": {"<id>": {"resourceUrl": "file:///opt/stalwart-webui/webui-ru-<hash>.zip", "autoUpdateInterval": 315360000000}}}
   ```

   The long `autoUpdateInterval` (about 10 years) keeps the server from replacing the Russian UI with the official English one from GitHub.
4. Check: `curl -s http://127.0.0.1:8080/admin/ | grep -o 'assets/index-[^"]*js'` should print the same file name as in the zip.

### Without Docker

Put the zip e.g. in `/opt/stalwart/webui/` (readable by the user Stalwart runs as), set `resourceUrl=file:///opt/stalwart/webui/webui-ru-<hash>.zip` and restart the service (`systemctl restart stalwart`).

A restart takes about 10 seconds, during which mail is unavailable.

## Rollback

Back to the official English UI:

```sh
stalwart-cli update application <id> --field resourceUrl=https://github.com/stalwartlabs/webui/releases/download/v2/webui.zip --field autoUpdateInterval=7776000000
docker restart stalwart     # or: systemctl restart stalwart
```

Back to a previous Russian build: same, with `resourceUrl=file:///opt/stalwart-webui/webui-ru-<old hash>.zip`. Keep older zips next to the current one.

## Updating for a new Stalwart / webui version

1. Find the webui version shipped with the new server and check out its tag.
2. Try `patch -p1 --dry-run < ru.patch` on the new tag and resolve conflicts by hand.
3. Regenerate dictionaries; `gen_ru.py` prints `MISSING` / `EXTRA` static keys — add new ones to `i18n/part1.py` or `part2.py`.
4. Put the new server schemas (`resources/schema/schema.json.gz`, `schema_oss.json.gz`) into `upstream-schema/` and run `tools/coverage.py`. Untranslated strings go to `out/untranslated.txt`; translate them into a new `i18n/full/tr_NNN.tsv` (`id<TAB>translation`; `next_chunk.py` lists untranslated strings).
5. Refresh `ru.patch` (`git diff` against the new tag), update the version in the README and build with a new suffix, e.g. `-ru.12`.
