from common import *
from ledger import execute
import time
lock=read('lock.json')
assert lock['sha']==digest(Path('locked.json').read_bytes())
assert lock['questions']==digest(Path('questions.json').read_bytes())
p=read('locked.json')
cases=read('grading.json')
m=Memory('episodes.sqlite')
head=m.head()
assert head==read('seed.json')['head']
episodes=records(m,head)
start=time.perf_counter()
fresh=generate(41213,7,15)
observed=stream(fresh,[(i,o) for i,o,_ in cases])
checks=[]
for row,obs,(_,_,kind) in zip(p,observed,cases,strict=True):
    actual=obs['values']
    if kind=='missing late':actual[0]=None
    if row['choice'] is None:
        checks.append(dict(status='ambiguous' if row['matches'] else 'no evidence',actual=actual))
        continue
    name,i=row['choice']
    predicted=execute(episodes[name]['sql'],remap(fresh,orders[i]))
    differences=[n for n,(x,y) in enumerate(zip(predicted,actual,strict=True)) if x!=y]
    status='missing' if None in actual else 'contradiction' if differences else 'accepted'
    checks.append(dict(status=status,actual=actual,predicted=predicted,
                       first=differences[0] if differences else None))
ms=1000*(time.perf_counter()-start)
new=m.commit(head,'Telemetry checks',{'fresh':fresh,'decisions':checks,'proposals':p,
    'queries':read('questions.json'),'runtime':Path('stream.cjs').read_text()})
m.close()
write('verified.json',dict(ms=ms,head=new))
