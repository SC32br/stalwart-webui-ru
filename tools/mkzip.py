"""Воспроизводимая упаковка dist/ в zip (без каталогов-обёрток, фиксированное время)."""
import os, sys, zipfile
src, out = sys.argv[1], sys.argv[2]
names = []
for root, _, files in os.walk(src):
    for f in files:
        full = os.path.join(root, f); names.append((os.path.relpath(full, src).replace(os.sep, '/'), full))
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for rel, full in sorted(names):
        info = zipfile.ZipInfo(rel, date_time=(2026, 12, 13, 0, 0, 0)); info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = 0o644 << 16
        with open(full, 'rb') as fh: z.writestr(info, fh.read())
print(len(names), 'files ->', out)
