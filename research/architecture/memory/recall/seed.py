import time,random
from common import *
from ledger import rules,execute
assert digest(Path('protocol.md').read_bytes())==Path('protocol.sha256').read_text(encoding='utf-8-sig').strip().lower()
start=time.perf_counter()
batches=generate(31213,2,6)
episodes={}
for name,sql in rules.items():
    episodes['episode/'+name]=dict(sql=sql,values=[execute(sql,remap(batches,o)) for o in orders])
path=Path('episodes.sqlite')
if path.exists(): raise FileExistsError('Use a clean replay directory')
m=Memory(path,create=True)
head=m.commit(None,'Invoice observations',{'inputs':batches,**episodes})
m.close()
write('seed.json',dict(head=head,ms=1000*(time.perf_counter()-start),bytes=path.stat().st_size))
cases=[(i,o,'known' if i<8 else 'absent') for o in orders for i in range(12)]
for o in orders:
    cases.extend([(1,o,'missing early'),(2,o,'missing late')])
random.Random(20).shuffle(cases)
public=stream(batches,[(i,o) for i,o,_ in cases])
for r,(_,_,kind) in zip(public,cases):
    if kind=='missing early':r['values'][0]=None
write('questions.json',public)
write('grading.json',cases)
