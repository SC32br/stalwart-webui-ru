#!/usr/bin/env bash
# Сборка русского веб-интерфейса Stalwart (webui v2.2.0 -> 2.2.0-ru.N) в out/webui-ru.zip.
# Ничего никуда не устанавливает и не обращается к серверам: только локальная сборка.
#
# Использование:
#   ./build-ru.sh [-ru.N]            # суффикс версии, по умолчанию -ru.11
#
# Переменные окружения:
#   WEBUI_SRC=/путь/к/webui   взять исходники upstream из локальной копии (git-клон или распакованный архив тега v2.2.0);
#                             без неё скрипт клонирует https://github.com/stalwartlabs/webui.git (тег v2.2.0) в .work/webui-upstream
#   KEEP_WORK=1               не пересоздавать рабочую копию .work/webui (для отладки)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
SUFFIX="${1:--ru.11}"
TAG="v2.2.0"
WORK="$ROOT/.work"
WEBUI="$WORK/webui"
UPSTREAM="$WORK/webui-upstream"

command -v node >/dev/null || { echo "нужен Node.js (проверено на 24.x)"; exit 1; }
command -v npm  >/dev/null || { echo "нужен npm"; exit 1; }

# 1. upstream
if [ ! -d "$UPSTREAM" ] || [ "${KEEP_WORK:-0}" != 1 ]; then
  rm -rf "$UPSTREAM"
  mkdir -p "$WORK"
  if [ -n "${WEBUI_SRC:-}" ]; then
    if [ -d "$WEBUI_SRC/.git" ]; then
      git -C "$WEBUI_SRC" archive "$TAG" | { mkdir -p "$UPSTREAM"; tar -x -C "$UPSTREAM"; }
    else
      mkdir -p "$UPSTREAM"
      (cd "$WEBUI_SRC" && tar -c --exclude=./node_modules --exclude=./dist --exclude=./.git .) | tar -x -C "$UPSTREAM"
    fi
    # кеш зависимостей можно переиспользовать
    [ -d "$WEBUI_SRC/node_modules" ] && cp -a "$WEBUI_SRC/node_modules" "$UPSTREAM/node_modules" || true
  else
    git clone -q --depth 1 --branch "$TAG" https://github.com/stalwartlabs/webui.git "$UPSTREAM"
    rm -rf "$UPSTREAM/.git"
  fi
fi
VER="$(node -p "require('$UPSTREAM/package.json').version")"
[ "$VER" = "2.2.0" ] || { echo "ожидался webui 2.2.0, найден $VER"; exit 1; }

# 2. рабочая копия + патч кода
rm -rf "$WEBUI"
cp -a "$UPSTREAM" "$WEBUI"
(cd "$WEBUI" && patch -p1 --no-backup-if-mismatch --dry-run -s < "$ROOT/ru.patch" && patch -p1 --no-backup-if-mismatch -s < "$ROOT/ru.patch")

# снимок файлов из патча — для сверки с генераторами
for f in src/i18n/ru.json src/i18n/schema-ru.json; do cp "$WEBUI/$f" "$WEBUI/$f.from-patch"; done

# 3. словари из исходников перевода (перезаписывают ru.json и schema-ru.json из патча; результат должен совпасть)
export WEBUI_DIR="$WEBUI"
python3 "$ROOT/i18n/gen_ru.py"
python3 "$ROOT/i18n/gen_schema_dict.py"
python3 "$ROOT/tools/check_generated.py" "$WEBUI"

# 4. сборка
cd "$WEBUI"
[ -d node_modules ] || npm ci --no-audit --no-fund
rm -rf dist
VITE_FORCE_LOCALE=ru VITE_BUILD_SUFFIX="$SUFFIX" npm run build

# 5. упаковка
mkdir -p "$ROOT/out"
rm -f "$ROOT/out/webui-ru.zip"
python3 "$ROOT/tools/mkzip.py" dist "$ROOT/out/webui-ru.zip"
(cd "$ROOT/out" && sha256sum webui-ru.zip | tee webui-ru.zip.sha256)
H="$(sha256sum "$ROOT/out/webui-ru.zip" | cut -c1-8)"
cp "$ROOT/out/webui-ru.zip" "$ROOT/out/webui-ru-$H.zip"
echo "версия: $(unzip -p "$ROOT/out/webui-ru.zip" stalwart-app.json)"
echo "готово: out/webui-ru.zip и out/webui-ru-$H.zip"
