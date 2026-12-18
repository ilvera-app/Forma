"""Exploratory fresh generated stress cases after the SQLite counterexample."""
import random,statistics
from repair import run,BASE,challenge,widen,essential,X
from collections import Counter
r=random.Random(643021)
for k in [4,5,6]:
    counts=Counter()
    calls=[]
    for j in range(256):
        slots=sorted(r.sample(range(8),k))
        while True:
            bits=[r.randrange(2) for _ in range(2**k)]
            if all(any(v!=bits[i^(1<<b)] for i,v in enumerate(bits)) for b in range(k)):break
        def ask(x):
            return bits[int(''.join(str((x>>i)&1) for i in slots),2)]
        _,s=run(ask,BASE)
        if s.result()[0]=='fit':challenge(s,ask)
        if s.result()[0]=='refuted':s=widen(s.log,ask)
        status,t=s.result()
        if status=='fit':
            status='exact' if all((t>>x&1)==ask(x) for x in X) else 'misleading'
            if status=='exact':assert slots==essential(t)
        counts[status]+=1
        calls.append(len(s.log))
    print(k,dict(counts),'calls min/median/max',min(calls),statistics.median(calls),max(calls))
