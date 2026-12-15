import gzip, json, sys, collections

import os
# Схемы Stalwart v1.2.4 (resources/schema/*.json.gz из исходников stalwartlabs/stalwart), лежат в upstream-schema/.
R = os.environ.get('SCHEMA_DIR', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'upstream-schema')) + os.sep
def load(fn='schema.json.gz'): return json.load(gzip.open(R+fn))
def closure(d, forms=(), lists=(), view_objects=()):
    """Строки, достижимые из форм/списков: подписи форм, описания полей, enum-ы, вложенные объекты."""
    out=collections.OrderedDict()
    def add(s,where):
        if isinstance(s,str) and s.strip(): out.setdefault(s,where)
    seen_obj=set()
    def objstr(schemaName):
        # schemaName -> fields + form
        if schemaName in seen_obj: return
        seen_obj.add(schemaName)
        f=d['forms'].get(schemaName)
        if f: form(schemaName,f)
        fs=d['fields'].get(schemaName)
        if fs:
            for pn,p in fs['properties'].items():
                add(p.get('description'),'field:%s.%s'%(schemaName,pn))
                ftype(p['type'],schemaName)
    def objectName(on):
        s=d['schemas'].get(on)
        if not s: return
        if s['type']=='single': objstr(s['schemaName'])
        else:
            for v in s['variants']:
                add(v['label'],'variant:%s'%on)
                if v.get('schemaName'): objstr(v['schemaName'])
    def enum(name):
        for v in d['enums'].get(name,[]):
            add(v.get('label'),'enum:%s'%name); add(v.get('explanation'),'enumexp:%s'%name)
    def ftype(t,ctx):
        ty=t.get('type')
        if ty=='enum': enum(t['enumName'])
        elif ty in ('object','objectList'): objectName(t['objectName'])
        elif ty in ('set',):
            c=t['class']
            if c['type']=='enum': enum(c['enumName'])
        elif ty=='map':
            if t['keyClass']['type']=='enum': enum(t['keyClass']['enumName'])
            vc=t['valueClass']
            if vc['type']=='enum': enum(vc['enumName'])
            if vc['type']=='object': objectName(vc['objectName'])
    def form(name,f):
        add(f.get('title'),'form:%s'%name); add(f.get('subtitle'),'form:%s'%name)
        for s in f['sections']:
            add(s.get('title'),'section:%s'%name)
            for fld in s['fields']:
                for k in ('label','keyLabel','valueLabel','placeholder'): add(fld.get(k),'%s:%s'%(k,name))
    for on in forms:
        objectName(on)
        if on in d['forms']: form(on, d['forms'][on])
    for ln in lists:
        l=d['lists'][ln]
        for k in ('title','subtitle','singularName','pluralName'): add(l.get(k),'list:%s'%ln)
        for c in l['columns']: add(c['label'],'col:%s'%ln)
        for f in l.get('filters',[]): add(f['label'],'filter:%s'%ln)
        for a in l.get('itemActions',[])+l.get('massActions',[]): add(a.get('label'),'action:%s'%ln)
    return out
if __name__=='__main__':
    d=load()
    c=closure(d,forms=['x:Account'],lists=['x:Account/User'])
    print(len(c))
    kinds=collections.Counter(w.split(':')[0] for w in c.values()); print(kinds)
