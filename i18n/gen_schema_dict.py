import json, sys, collections
import os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
WEBUI = os.environ.get('WEBUI_DIR', os.path.join(ROOT, 'webui'))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from dict_menu import MENU
from dict_accounts import TEXT
from dict_account_portal import TEXT3
TEXT.update(TEXT3)
sys.path.insert(0, os.path.join(HERE, 'full'))
from common import Q as _Q, load_tr as _load_tr, check as _check
for _i,(_ru,_w) in _load_tr().items():
    _en=_Q[_i][0]
    if _check(_en,_ru): raise SystemExit('bad translation %s'%_w)
    TEXT.setdefault(_en,_ru)
from closure import load
import extract_strings
OUT=os.path.join(WEBUI, 'src/i18n/schema-ru.json')
menu_en=set(); text_en=set()
for fn in ('schema_oss.json.gz','schema.json.gz'):
    d=load(fn)
    for s,m in extract_strings.extract(d).items():
        
        if 'menu' in m['kinds']: menu_en.add(s)
        if m['kinds']-{'menu'}: text_en.add(s)
bad_menu=[k for k in MENU if k not in menu_en]; bad_text=[k for k in TEXT if k not in text_en]
print('menu entries',len(MENU),'not in schema:',bad_menu)
print('text entries',len(TEXT),'not in schema:',bad_text)
print('menu coverage', len([k for k in menu_en if k in MENU]),'/',len(menu_en),' missing:',sorted(k for k in menu_en if k not in MENU))
print('text coverage', len([k for k in text_en if k in TEXT]),'/',len(text_en))
json.dump({'menu':MENU,'text':TEXT}, open(OUT,'w'), ensure_ascii=False, indent=1)
open(OUT,'a').write('\n')
