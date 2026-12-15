# Russian localization of Stalwart Mail Server — Russian web admin UI (webui)

[Русская версия](README.md)

**Russian translation of the Stalwart mail server web interface**: it translates the web admin panel, the self-service portal and the account pages into Russian. It targets **Stalwart v1.2.4** and **Stalwart WebUI v2.2.0**; the translation version is **2.2.0-ru.11**. All static UI strings and **100% of the server schema labels (7,533 strings)** are translated: sections, fields, descriptions, lists and enums. Licensed under **AGPL-3.0-only**.

> Unofficial translation. Not affiliated with or endorsed by Stalwart Labs LLC.

## Contents

- [Screenshots](#screenshots)
- [Features](#features)
- [Compatibility](#compatibility)
- [Quick install](#quick-install)
- [Rollback to the English UI](#rollback-to-the-english-ui)
- [Build from source](#build-from-source)
- [Updating for a new Stalwart version](#updating-for-a-new-stalwart-version)
- [How the translation is organized](#how-the-translation-is-organized)
- [FAQ](#faq)
- [Contributing](#contributing)
- [License](#license)

## Screenshots

All screenshots come from a test Stalwart 1.2.4 server with fictional data (domain `example.com`).

| Login | Accounts |
|---|---|
| ![Russian login page](docs/screenshots/01-login.png) | ![Account list in Russian](docs/screenshots/02-accounts.png) |

| Edit user | Domain |
|---|---|
| ![Account edit form](docs/screenshots/03-account-edit.png) | ![Domain settings for example.com](docs/screenshots/04-domain-edit.png) |

| DKIM signatures | IMAP settings |
|---|---|
| ![DKIM signature list](docs/screenshots/05-dkim.png) | ![IMAP protocol settings](docs/screenshots/06-imap-settings.png) |

| Spam filter | Roles |
|---|---|
| ![Spam filter settings](docs/screenshots/07-spam-filter.png) | ![Role list](docs/screenshots/08-roles.png) |

Mobile view (390×844):

<img src="docs/screenshots/09-mobile-account-edit.png" alt="Editing an account on a phone" width="300">

## Features

- **Fully Russian Stalwart web admin panel**: menus, forms, lists, buttons, hints and messages.
- **Server schema translation.** Stalwart describes its objects via `/api/schema`; the translation substitutes Russian labels in the browser. Coverage is 7,533 of 7,533 strings; 283 of them are intentionally kept as in the original (protocol, algorithm and product names such as SMTP, IMAP, JMAP, DKIM, HMAC-SHA256, FoundationDB…).
- **Built-in stored values.** Default names stored by the server in English ("System Administrator", "Default TLS settings", "Remote delivery queue") are displayed in Russian; the stored data itself is not changed.
- **Russian formats.** Dates and numbers use ru-RU, sizes use Russian units, plurals use the Russian "one / few / many" forms.
- **Time zones and languages** are rendered by the browser via `Intl`.
- **Language fixed at build time**, independent of the browser or account language.
- **No server changes.** Only the web UI archive is replaced. Configuration, mail, database and the SMTP, IMAP and JMAP protocols are not affected.
- **Reproducible build** from open dictionaries and a patch.

## Compatibility

| Component | Version | Notes |
|---|---|---|
| Stalwart Mail Server | 1.2.4 | must be at least `minServerVersion` 1.2.4 |
| Stalwart WebUI | v2.2.0 | the patch is made against tag v2.2.0 |
| Translation version | 2.2.0-ru.11 | shown in `stalwart-app.json` inside the zip |
| Server editions | Community and Enterprise | only the language changes; Enterprise features are not enabled |
| Deployment | Docker or bare metal | the archive is attached via `resourceUrl` of the `Application` object |

Other Stalwart or webui versions may need adjustments, see [Updating](#updating-for-a-new-stalwart-version).

## Quick install

Stalwart keeps its web UI as a registry object `Application` with a `resourceUrl` field, which accepts a `file://` path to a zip archive. Only `stalwart-app.json` is validated (id `webui`, major 2, `minServerVersion`).

Use `webui-ru-<hash>.zip` from a GitHub Release if published, or [build it yourself](#build-from-source). The hash in the file name matters because the server caches the loaded UI, and a new archive with the same name may not be picked up.

### Docker

1. Put the archive on the host, e.g. `./webui/webui-ru-<hash>.zip`.
2. Mount the directory into the container read-only, in `docker-compose.yml`:

   ```yaml
   services:
     stalwart:
       volumes:
         - ./webui:/opt/stalwart-webui:ro
   ```

   Recreate the container: `docker compose up -d --no-deps stalwart`.
3. Point the UI to the archive with `stalwart-cli` (logged in as admin):

   ```sh
   stalwart-cli query Application
   stalwart-cli update application <id> --field resourceUrl=file:///opt/stalwart-webui/webui-ru-<hash>.zip --field autoUpdateInterval=315360000000
   docker restart stalwart
   ```

   The same via the JMAP method `x:Application/set`:

   ```json
   {"update": {"<id>": {"resourceUrl": "file:///opt/stalwart-webui/webui-ru-<hash>.zip", "autoUpdateInterval": 315360000000}}}
   ```

   The long `autoUpdateInterval` (about 10 years) keeps the server from replacing the Russian UI with the official English one from GitHub.
4. Check: open `/admin/` and make sure the UI is in Russian. The main script name should match the one inside the archive:

   ```sh
   curl -s http://127.0.0.1:8080/admin/ | grep -o 'assets/index-[^"]*js'
   unzip -l webui-ru-<hash>.zip | grep 'assets/index-'
   ```

### Bare metal (without Docker)

1. Put the archive e.g. in `/opt/stalwart/webui/webui-ru-<hash>.zip`, readable by the user Stalwart runs as.
2. Set `resourceUrl=file:///opt/stalwart/webui/webui-ru-<hash>.zip` and a long `autoUpdateInterval` as in step 3 above.
3. Restart the service: `sudo systemctl restart stalwart`.

A restart takes about 10 seconds, during which mail is unavailable. Back up the server configuration before installing.

## Rollback to the English UI

```sh
stalwart-cli update application <id> --field resourceUrl=https://github.com/stalwartlabs/webui/releases/download/v2/webui.zip --field autoUpdateInterval=7776000000
docker restart stalwart     # or: sudo systemctl restart stalwart
```

To go back to a previous Russian build, do the same with `resourceUrl=file:///opt/stalwart-webui/webui-ru-<old hash>.zip`. Keep older archives next to the current one.

## Build from source

Requirements: Node.js (tested on 24.x) with npm, Python 3, `git`, `patch`, `unzip`.

```sh
git clone https://github.com/SC32br/stalwart-webui-ru.git
cd stalwart-webui-ru
./build-ru.sh -ru.11
```

`build-ru.sh`:
1. gets the webui v2.2.0 sources: clones `https://github.com/stalwartlabs/webui.git` at tag v2.2.0 into `.work/`, or uses a local copy from `WEBUI_SRC=/path/to/webui`;
2. applies `ru.patch`;
3. regenerates `ru.json` and `schema-ru.json` from the `i18n/` dictionaries and checks them against the patch;
4. builds the UI (`npm ci`, `npm run build`) and writes `out/webui-ru.zip`, `out/webui-ru-<hash>.zip` and `out/webui-ru.zip.sha256`.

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
python3 tools/coverage.py                                   # against the Stalwart v1.2.4 schema in upstream-schema/
python3 tools/coverage.py --schema schema.json              # against your server's /api/schema
cd i18n/full && python3 check_tr.py                         # errors in schema translations (placeholders, codes)
```

## Updating for a new Stalwart version

1. Find the webui version shipped with the new server and take its tag.
2. Check whether the patch applies: `patch -p1 --dry-run < ru.patch`. Resolve conflicts by hand.
3. Regenerate the dictionaries. `gen_ru.py` prints `MISSING` and `EXTRA` static keys; add new keys to `i18n/part1.py` or `i18n/part2.py`.
4. Put the new server schemas (`resources/schema/schema.json.gz` and `schema_oss.json.gz`) into `upstream-schema/` and run `tools/coverage.py`. Untranslated strings go to `out/untranslated.txt`; translate them into a new `i18n/full/tr_NNN.tsv` (`id<TAB>translation`). `next_chunk.py` lists strings not yet translated.
5. Refresh `ru.patch` (`git diff` against the new tag), record the changes in [CHANGELOG.md](CHANGELOG.md) and build with a new suffix, e.g. `-ru.12`.

## How the translation is organized

| Path | Purpose |
|---|---|
| `ru.patch` | code patch against webui v2.2.0: Russian locale wiring, schema translation, stored-text translation, size units, version suffix |
| `i18n/part1.py`, `i18n/part2.py` | static UI strings (key → text), 721 keys |
| `i18n/dict_*.py`, `i18n/full/tr_*.tsv` | server schema labels |
| `i18n/full/queue_frozen.json` | schema string queue referenced by ids in `tr_*.tsv` |
| `i18n/gen_ru.py`, `i18n/gen_schema_dict.py` | build `ru.json` and `schema-ru.json` from the dictionaries and check keys and placeholders |
| `upstream-schema/` | Stalwart v1.2.4 schemas (`resources/schema/*.json.gz` from the server sources) |
| `build-ru.sh` | builds `out/webui-ru.zip` |
| `tools/` | reproducible packaging, coverage check, dictionary/patch consistency check |
| `glossary.md` | glossary and translation rules (Russian) |
| `docs/screenshots/` | screenshots of the Russian UI |

The built zip is not stored in the repository; it can be attached to a GitHub Release.

## FAQ

**How do I translate Stalwart into Russian?**
Build or download `webui-ru-<hash>.zip`, put it on the server, point `resourceUrl` of the `Application` object to it and restart Stalwart. Step by step: [Quick install](#quick-install).

**Does Stalwart ship with a Russian language?**
The official Stalwart v2.2.0 web UI is English. This project is an unofficial Russian build of the same UI.

**How is this different from the official UI?**
It is the same webui v2.2.0 with a Russian translation and small format changes (dates, sizes, plurals). Behavior, permissions and the API are unchanged.

**Can the translation break settings or mail?**
No. Only the web UI archive served to the browser changes. Configuration, database, queues and SMTP, IMAP and JMAP operation are not affected. The restart during installation takes about 10 seconds.

**How do I roll back?**
Point `resourceUrl` back to the official `https://github.com/stalwartlabs/webui/releases/download/v2/webui.zip` and restart the server. See [Rollback](#rollback-to-the-english-ui).

**Does the translation unlock Enterprise features?**
No. It does not remove or bypass license restrictions. Sections available only in Enterprise (for example the built-in dashboard in the free edition) stay locked; only the language of labels changes.

**Why is some text still in English?**
Data stored by the server in its database and not exposed via the schema (except default names), some server error messages and configuration expressions may remain in English. If you find an untranslated UI label, please open an issue.

**Can I switch the language in the UI?**
No. The language is chosen at build time; the Russian build always shows Russian. To return to English, roll back.

## Contributing

- Report untranslated strings and inaccuracies via GitHub Issues, with a screenshot and the section path.
- Check terminology suggestions against [glossary.md](glossary.md).
- For a new Stalwart version, `tools/coverage.py` output and the list in `out/untranslated.txt` are helpful.

## License

Stalwart WebUI is licensed under **AGPL-3.0-only OR LicenseRef-SEL**. This translation and the code changes are a derivative work under **AGPL-3.0-only**; full text in [LICENSE](LICENSE). If you distribute the built zip or make it available over a network, you must provide the corresponding source (this repository and upstream v2.2.0) under the AGPL. Attribution and third-party references: [NOTICE.md](NOTICE.md). Version changes: [CHANGELOG.md](CHANGELOG.md).
