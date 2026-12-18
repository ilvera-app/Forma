from pathlib import Path
from collections import defaultdict,Counter
import random,json,hashlib
D=Path(__file__).resolve().parent
assert hashlib.sha256((D/'diagnosis.md').read_bytes()).hexdigest().upper()==(D/'diagnosis.sha256').read_text().strip()
pairs=json.loads((D/'pairs.json').read_text())
train=[p for p in pairs if p['pair']%4<2]
test=[p for p in pairs if p['pair']%4>=2]
assert len(train)==len(test)==24
labels=['receipt','journal','page']
def generate(pool,count,seed,shift=False):
    r=random.Random(seed)
    for _ in range(count):
        pair=r.choice(pool)
        i=r.randrange(2)
        a,b=pair['writes'][i],pair['writes'][1-i]
        same=a[1]==b[1]
        latest=a if pair['outcomes'][i][2] else b
        equal=a[2:]==b[2:]
        # Noisy synthetic context. Neither latent condition is given to the learner.
        network=r.random()<.23
        backlog=r.random()<.24
        timeout=r.random() < (.77 if network else .045)
        lag=r.random() < (.82 if backlog else .06)
        risks=[.025+.44*network,.035+.39*backlog,.02+.1*same+.05*backlog]
        if shift:risks[0],risks[1]=risks[1],risks[0]
        draw=r.random()
        # Reference checks are independent comparisons of the copied records.
        reference=[a[0],tuple(a[1:]),tuple(latest[2:])]
        seen=reference.copy()
        alternatives=[b[0],tuple([a[1],a[2],'wrong value']),('outdated','old text')]
        for j,v in enumerate(risks):
            draw-=v
            if draw<0:
                seen[j]=alternatives[j]
                break
        hints=(timeout,lag,seen[2]!=tuple(a[2:]),same,equal)
        outcomes=tuple(int(x!=y) for x,y in zip(seen,reference))
        yield hints,outcomes

def fit(data):
    counts=defaultdict(Counter)
    for x,o in data:
        for key in (x,()):
            counts[key]['total']+=1
            for j,v in enumerate(o):counts[key][j]+=v
    base=counts[()]
    prior=[base[i]/base['total'] for i in range(3)]
    table={key:[(c[i]+12*prior[i])/(c['total']+12) for i in range(3)] for key,c in counts.items()}
    return table,prior

def pick(x):
    rates=table.get(x,prior)
    return sum(rates),max(range(3),key=lambda i:rates[i])
def heuristic(x):
    timeout,lag,mismatch,same,equal=x
    if mismatch:return 2
    if timeout:return 0
    if lag:return 1
    return 0

if __name__=='__main__':
    table,prior=fit(generate(train,6000,9331))
    (D/'policy.json').write_text(json.dumps(dict(prior=prior,entries=[(k,v) for k,v in table.items() if k])))
    for shift in (False,True):
        rng=random.Random(713)
        draws=list(generate(test,3000,3312+shift,shift))
        hits=Counter()
        error=constant=0
        risks=[]
        for x,o in draws:
            prob,index=pick(x)
            risks.append((prob,sum(o)))
            error+=(prob-sum(o))**2
            constant+=(sum(prior)-sum(o))**2
            for name,j in zip(labels+['random','heuristic','learned'],[0,1,2,rng.randrange(3),heuristic(x),index]):
                hits[name]+=o[j]
        count=sum(hits[k] for k in labels)
        print('shift',shift,'inconsistent',count,'of',len(draws),'Brier constant / learned',round(constant/3000,5),round(error/3000,5))
        print('hits',dict(hits),'fraction of faults',{k:round(v/count,4) for k,v in hits.items()})
        print('risk over 0.5 true positives',sum(y for p,y in risks if p>.5),'false alarms',sum(1-y for p,y in risks if p>.5))
