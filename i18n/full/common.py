import json, os, re, sys, glob
D=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(D))
Q=json.load(open(os.path.join(D,'queue_frozen.json'),encoding='utf-8'))   # [[en, group], ...]; id = индекс
TOK=re.compile(r'\{[^}]*\}|%[sd]|\x60[^\x60]*\x60|\$\w+|https?://[^\s,;)]+')
def curated():
    from dict_accounts import TEXT
    from dict_account_portal import TEXT3
    t=dict(TEXT); t.update(TEXT3); return t
def load_tr():
    """id -> (ru, file)"""
    out={}
    for fn in sorted(glob.glob(os.path.join(D,'tr_*.tsv'))):
        for n,l in enumerate(open(fn,encoding='utf-8'),1):
            l=l.rstrip('\n')
            if not l.strip() or l.startswith('#'): continue
            if '\t' not in l:
                # строка вида '2451 2452 2460-2470' — оставить как в оригинале (имена собственные, коды)
                for part in l.split():
                    a,_,b=part.partition('-')
                    for k in range(int(a), int(b or a)+1): out[k]=(Q[k][0], '%s:%d'%(os.path.basename(fn),n))
                continue
            i,ru=l.split('\t',1)
            out[int(i)]=(ru.strip(), '%s:%d'%(os.path.basename(fn),n))
    return out
def check(en, ru):
    errs=[]
    if not ru: errs.append('empty')
    for t in TOK.findall(en):
        if t.rstrip('.') not in ru: errs.append('token '+t)
    return errs
