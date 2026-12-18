from learn import *
from verify import verified
from itertools import product
import random,statistics
policy=json.loads((D/'model.json').read_text())['policy']
assert hashlib.sha256((D/'model.json').read_bytes()).hexdigest()==(D/'model.sha256').read_text()
checks=0
for x in range(1,17):
    for y in range(17-x):
        p=['a']*x+['b']*y+['c']*(16-x-y)
        q=['a']*(x-1)+['b']*(y+1)+['c']*(16-x-y)
        assert predict(policy,features(p,q))==(x>1)
        assert not predict(policy,features(p,p))
        checks+=2
print('16-row multiplicity tests',checks)
V=[('a','0'),('a','1'),('b','0')]
worlds=[dict(enumerate(vals)) for vals in product(V,repeat=4)]
n=bad=blocked=0
for before in worlds:
    for i,new in product(before,V):
        after=before|{i:new}
        anon=list(after.values())
        ask=predict(policy,features(before.values(),anon))
        options=possibilities(before,anon,i if ask else None)
        assert options==[after]
        n+=1
        for forged in before:
            opts=possibilities(before,anon,forged)
            if len(opts)==1 and opts[0]!=after:
                bad+=1
                assert not verified(opts[0],after)
                blocked+=1
        for alt in worlds:
            independent=all(alt[k]==after[k] for k in range(4))
            assert verified(alt,after)==independent
print('world transitions',n,'candidate comparisons',n*len(worlds),'plausible wrong',bad,'rejected',blocked)
events=[json.loads((D/f'events-{i}.json').read_text()) for i in range(7)]
flat=sum(events,[])
assert [x['seq'] for x in flat]==list(range(1,281))
assert all(x['checked']=='VERIFIED' for x in flat)
for label,key in [('learned','asked'),('old rule','rule'),('always',None),('never','never')]:
    def ask(row):return key is None or row.get(key,False)
    print(label,sum(ask(row) for row in flat),'complete',sum(ask(row) or row['blank']==1 for row in flat))
assert all(row['complete']==(row['asked'] or row['blank']==1) for row in flat)
rng=random.Random(321)
scores=[]
for _ in range(100):
    total=0
    for batch in events:
        sample=rng.sample(range(40),sum(x['asked'] for x in batch))
        total+=sum(i in sample or e['blank']==1 for i,e in enumerate(batch))
    scores.append(total)
print('matched random complete min/mean/max',min(scores),statistics.mean(scores),max(scores))
mem=json.loads((D/'memory.json').read_text())
for key in ['cold_us','warm_us']:
    times=[r[key] for r in mem['revs'][1:]]
    print(key,round(statistics.median(times),2),'worst',round(max(times),2))
print('snapshot archive bytes',(D/'memory.json').stat().st_size,'unique files',len(mem['blobs']))
print('events database bytes',(D/'posts.db').stat().st_size)
