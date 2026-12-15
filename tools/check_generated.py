#!/usr/bin/env python3
"""Проверяет, что ru.json и schema-ru.json, сгенерированные из словарей i18n/,
совпадают с теми, что лежат в ru.patch (иначе перевод и патч разошлись)."""
import os, sys
webui = sys.argv[1]
bad = 0
for f in ('src/i18n/ru.json', 'src/i18n/schema-ru.json'):
    ref = os.path.join(webui, f + '.from-patch')
    if not os.path.exists(ref):
        print('нет эталона', ref); bad += 1; continue
    same = open(os.path.join(webui, f), 'rb').read() == open(ref, 'rb').read()
    print(('OK  ' if same else 'DIFF') + ' ' + f + ' (словари == ru.patch)' if same else 'DIFF ' + f + ': сгенерированный файл отличается от ru.patch')
    os.remove(ref)
    bad += 0 if same else 1
sys.exit(1 if bad else 0)
