import gzip, json, sys, collections
import os
R = os.environ.get('SCHEMA_DIR', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'upstream-schema')) + os.sep
TEXT_KEYS={'label','description','title','subtitle','singularName','pluralName','placeholder','keyLabel','valueLabel','explanation'}
def extract(d):
    found=collections.OrderedDict()   # string -> set(of key kinds)
    def add(s,kind,ctx):
        if isinstance(s,str) and s.strip():
            found.setdefault(s,{'kinds':set(),'ctx':set()})
            found[s]['kinds'].add(kind); found[s]['ctx'].add(ctx)
    def walk(o,top,inlayout=False):
        if isinstance(o,dict):
            for k,v in o.items():
                if isinstance(v,str):
                    if k in TEXT_KEYS: add(v,k,top)
                    elif k=='name' and top=='layouts': add(v,'menu','layouts')
                else: walk(v,top)
        elif isinstance(o,list):
            for v in o: walk(v,top)
    for top,v in d.items(): walk(v,top)
    return found
if __name__=='__main__':
    res={}
    for fn in ('schema_oss.json.gz','schema.json.gz'):
        d=json.load(gzip.open(R+fn)); f=extract(d); res[fn]=f
        kinds=collections.Counter(k for s in f.values() for k in s['kinds'])
        print(fn,'unique strings',len(f), 'words', sum(len(s.split()) for s in f), 'chars', sum(len(s) for s in f)); print(dict(kinds))
    union=collections.OrderedDict()
    for f in res.values():
        for s,m in f.items(): union.setdefault(s,m)
    print('UNION',len(union),'words',sum(len(s.split()) for s in union))
    json.dump({s:sorted(m['kinds']) for s,m in union.items()}, open(os.path.join(os.path.dirname(R.rstrip(os.sep)), 'schema_strings_en.json'),'w'), ensure_ascii=False, indent=0)
    # длины
    import statistics
    L=[len(s) for s in union]; print('avg len',statistics.mean(L),'max',max(L))
    print('descriptions>120 chars', sum(1 for s,m in union.items() if 'description' in m['kinds'] and len(s)>120))
