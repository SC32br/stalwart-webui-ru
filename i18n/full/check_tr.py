# Проверка переводов: неизвестные id, пустые, потерянные плейсхолдеры/коды/URL, подозрительно непереведённые
import re
from common import Q, load_tr, check, curated
tr=load_tr(); bad=0; same=0
for i,(ru,where) in sorted(tr.items()):
    if i>=len(Q): print('BAD id',i,where); bad+=1; continue
    en=Q[i][0]
    e=check(en,ru)
    if e: print('ERR',where,i,e,'|',en[:80],'|',ru[:80]); bad+=1
    if ru==en and re.search(r'[a-z]{4}',en) : same+=1
cur=curated()
done=sum(1 for i,(en,g) in enumerate(Q) if i in tr or en in cur)
print('translated %d / %d, errors %d, identical-to-en %d'%(done,len(Q),bad,same))
