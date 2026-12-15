#!/usr/bin/env python3
"""Сверка «схема сервера <-> русский словарь» для Stalwart WebUI.

Запускать на каждое обновление Stalwart или webui:
  python3 tools/coverage.py                                   # схема Stalwart v1.2.4 из upstream-schema/schema.json.gz
  python3 tools/coverage.py --schema schema.json              # своя схема: файл /api/schema вашего сервера (.json или .json.gz)
Выход: покрытие в %, список непереведённых строк (out/untranslated.txt), код 1 если покрытие < --min.
Логика обхода повторяет webui/src/i18n/schemaTranslate.ts (TEXT_KEYS, SKIP_KEYS, меню в layouts).
Часовые пояса и языки (enum TimeZone/Locale) переводит браузер через Intl, в подсчёт не входят.
"""
import argparse, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA_DIR = os.environ.get('SCHEMA_DIR', os.path.join(ROOT, 'upstream-schema'))
WEBUI = os.environ.get('WEBUI_DIR', os.path.join(ROOT, 'webui'))
TEXT_KEYS = {'label','description','title','subtitle','singularName','pluralName','placeholder','keyLabel','valueLabel','explanation'}
SKIP_KEYS = {'defaults','filtersStatic'}
INTL_ENUMS = {'TimeZone','Locale'}

def collect(schema):
    text, menu = {}, {}
    def walk(node, in_layouts, where):
        if isinstance(node, list):
            for x in node: walk(x, in_layouts, where)
            return
        if not isinstance(node, dict): return
        for k, v in node.items():
            if k in SKIP_KEYS: continue
            if isinstance(v, str):
                if k in TEXT_KEYS: text.setdefault(v, where)
                elif in_layouts and k == 'name': menu.setdefault(v, where)
            else:
                walk(v, in_layouts, where)
    for top, val in schema.items():
        if top == 'enums':
            for name, variants in val.items():
                if name in INTL_ENUMS: continue
                walk(variants, False, 'enum:' + name)
        elif top == 'layouts':
            # имена верхних разделов (Management/Settings/Account) — ключи маршрутов /admin/<раздел>/, не переводятся
            for L in val:
                walk({k: v for k, v in L.items() if k != 'name'}, True, 'layouts:' + L.get('name', ''))
        elif isinstance(val, dict):
            for name, sub in val.items(): walk(sub, False, top + ':' + name)
        else:
            walk(val, False, top)
    return text, menu

def is_trivial(s):
    # пустое, число, чистый код/имя протокола без слов — переводить нечего
    return not re.search(r'[A-Za-z]{2,}', s) or re.fullmatch(r'[A-Z0-9_.:/+-]+( [A-Z0-9_.:/+-]+)*', s) is not None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--schema', default=os.path.join(SCHEMA_DIR, 'schema.json.gz'))
    ap.add_argument('--dict', default=os.path.join(WEBUI, 'src/i18n/schema-ru.json'))
    ap.add_argument('--out', default=os.path.join(ROOT, 'out', 'untranslated.txt'))
    ap.add_argument('--min', type=float, default=99.0)
    a = ap.parse_args()
    import gzip
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    opener = gzip.open if a.schema.endswith('.gz') else open
    with opener(a.schema, 'rt', encoding='utf-8') as fh: schema = json.load(fh)
    d = json.load(open(a.dict))
    text, menu = collect(schema)
    miss = []; same = 0; total = 0
    for pool, dd, kind in ((text, d.get('text', {}), 'text'), (menu, d.get('menu', {}), 'menu')):
        for s, where in pool.items():
            if is_trivial(s): continue
            total += 1
            if s in dd:
                if dd[s] == s: same += 1
            else:
                miss.append((kind, where, s))
    ok = total - len(miss)
    pct = 100.0 * ok / total if total else 100.0
    with open(a.out, 'w') as f:
        for kind, where, s in sorted(miss, key=lambda x: (x[1], x[2])):
            f.write(f'{kind}\t{where}\t{s}\n')
    print(f'строк схемы (без кодов и Intl-перечислений): {total}')
    print(f'переведено: {ok} ({pct:.2f}%), из них оставлено как есть намеренно (имена, коды): {same}')
    print(f'не переведено: {len(miss)} -> {a.out}')
    for kind, where, s in miss[:20]: print(f'  {where}: {s[:100]}')
    sys.exit(0 if pct >= a.min else 1)

if __name__ == '__main__':
    main()
