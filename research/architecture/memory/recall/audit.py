from common import *
from ledger import rules,execute
from collections import Counter
from statistics import median
import sqlite3

m=Memory('episodes.sqlite')
head=m.head()
assert head==read('verified.json')['head']
base=read('seed.json')['head']
episodes=records(m,base)
batches=m.get(base,'inputs')
for key,ep in episodes.items():
    assert ep['sql']==rules[key.split('/')[1]]
    assert ep['values']==[execute(ep['sql'],remap(batches,o)) for o in orders]
checks=m.get(head,'decisions')
p=m.get(head,'proposals')
assert p==read('locked.json')
assert m.get(head,'queries')==read('questions.json')
assert m.get(head,'runtime')==Path('stream.cjs').read_text()
fresh=m.get(head,'fresh')
cases=read('grading.json')
assert len(cases)==84 and len(fresh)==32
counts=Counter()
stats={k:Counter() for k in ('text','fixed','choice','verified')}
lines=[]
for j,(row,c,(i,o,kind)) in enumerate(zip(p,checks,cases,strict=True)):
    correct='episode/'+list(rules)[i] if i<8 else None
    counts[kind,c['status']]+=1
    chosen=row['choice']
    if chosen:
        key,idx=chosen
        assert c['predicted']==execute(episodes[key]['sql'],remap(fresh,orders[idx]))
        assert (c['status']=='accepted')==(c['predicted']==c['actual'])
        if c['status']=='contradiction':
            n=c['first']
            assert c['actual'][n]!=c['predicted'][n]
            lines.append([j,key,n,c['predicted'][n],c['actual'][n]])
    for method,s in stats.items():
        guess=row[method] if method in ('text','fixed') else chosen and chosen[0]
        if method=='verified' and c['status']!='accepted':guess=None
        if guess:
            if kind=='known':
                s['correct' if guess==correct else 'wrong']+=1
                if method=='verified':assert list(orders[chosen[1]])==o
            else:s[kind]+=1
print('Cases by decision',dict(counts))
for method,s in stats.items():print(method,dict(s))
print('Contradictions [case, episode, batch, predicted, observed]',lines)
# Remove a required blob inside a transaction, verify refusal, roll back.
ref=m.load(base)['episode/opening']
m.db.execute('delete from blobs where id=?',(ref,))
try:
    records(m,base)
    raise AssertionError('missing episode accepted')
except Missing:print('Missing episode blocked retrieval')
finally:m.db.rollback()
assert records(m,base)==episodes
m.close()
lock=read('lock.json')
t=sorted(lock['warm_ns'])
print('seed',read('seed.json'),'final bytes',Path('episodes.sqlite').stat().st_size)
print('cold ms',lock['cold_ms'],'warm median/p95/max us',median(t)/1000,t[79]/1000,max(t)/1000,'verification ms',read('verified.json')['ms'])
v=stats['verified']
print('gate',v['correct']>=40 and v['correct']>=12+max(stats[k]['correct'] for k in ('fixed','text')) and sum(v.values())==v['correct'])
