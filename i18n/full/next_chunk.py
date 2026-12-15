# python3 next_chunk.py [chars] [group-prefix] — печатает следующую порцию непереведённых строк "id<TAB>en"
import sys
from common import Q, curated, load_tr
lim=int(sys.argv[1]) if len(sys.argv)>1 else 9000
pref=sys.argv[2] if len(sys.argv)>2 else ''
cur=curated(); tr=load_tr()
tot=0; out=[]; left=0
for i,(en,g) in enumerate(Q):
    if i in tr or en in cur or not g.startswith(pref): continue
    left+=1
    if tot+len(en)>lim and out: continue
    out.append('%d\t%s'%(i,en.replace('\n',' '))); tot+=len(en)
print('# left %d, chunk %d strings'%(left,len(out)))
print('\n'.join(out))
