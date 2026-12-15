import json,re,sys
import os
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
WEBUI = os.environ.get('WEBUI_DIR', os.path.join(ROOT, 'webui'))
sys.path.insert(0, HERE)
from part1 import T,P
from part2 import T2,P2
T.update(T2); P.update(P2)
src=os.path.join(WEBUI, 'src/i18n/en.json')
en=json.load(open(src))
def flat(o,p=''):
    out={}
    for k,v in o.items():
        if isinstance(v,dict): out.update(flat(v,p+k+'.'))
        else: out[p+k]=v
    return out
f=flat(en)
ru={}
missing=[];extra=[];ph=[]
for k,v in f.items():
    if k.endswith('_one') or k.endswith('_other'):
        base=k.rsplit('_',1)[0]
        if base in P:
            continue
        missing.append(k); continue
    if k not in T: missing.append(k); continue
    ru[k]=T[k]
    a=sorted(re.findall(r'{{\w+}}',v)); b=sorted(re.findall(r'{{\w+}}',T[k]))
    if a!=b: ph.append((k,a,b))
bases=set(k.rsplit('_',1)[0] for k in f if k.endswith('_one'))
for b in bases:
    if b not in P: missing.append(b+' (plural)'); continue
    for suf,txt in zip(('one','few','many','other'),P[b]): ru[b+'_'+suf]=txt
for k in T:
    if k not in f: extra.append(k)
for b in P:
    if b not in bases: extra.append(b+' (plural)')
print('en keys',len(f),'ru keys',len(ru)); print('MISSING',missing); print('EXTRA',extra); print('PLACEHOLDER MISMATCH',ph)
# nest in en order
def nest(flatd):
    root={}
    for k,v in flatd.items():
        cur=root; parts=k.split('.')
        for p in parts[:-1]: cur=cur.setdefault(p,{})
        cur[parts[-1]]=v
    return root
# keep en ordering
order={k:i for i,k in enumerate(f)}
def ordkey(k):
    b=k.rsplit('_',1)[0] if k.rsplit('_',1)[-1] in ('one','few','many','other') else k
    for cand in (k,b+'_one',b+'_other'):
        if cand in order: return order[cand]
    return 10**6
ordered=dict(sorted(ru.items(), key=lambda kv: ordkey(kv[0])))
json.dump(nest(ordered), open(os.path.join(WEBUI, 'src/i18n/ru.json'),'w'), ensure_ascii=False, indent=2)
open(os.path.join(WEBUI, 'src/i18n/ru.json'),'a').write('\n')
