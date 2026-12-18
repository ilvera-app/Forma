"""Paired extended budgets on the subset with enough support. Same final tests."""
from robust import *
jobs,_=cache()
lookup={(l[3],l[4]):(l,q) for l,s,q in jobs if np.ptp(q[2])}
a=load(D.parent/'checkpoint-05/grid.jsonl')
b={key(r):r for r in load(D.parent/'checkpoint-05/repeat.jsonl')}
res=defaultdict(list);counts=Counter()
for r in a:
    if (r['id'],r['site']) not in lookup:continue
    l,q=lookup[(r['id'],r['site'])]
    pool=cases(r,set())+cases(b[key(r)],set(),64)
    if len(pool)<1024:continue
    counts['sites']+=1
    x=np.array([common(*z[:3]) for z in pool]);y=np.array([z[3] for z in pool],float)
    for seed in range(10):
        rng=random.Random(9000+seed+100*r['id']+10000000*r['site'])
        perm=rng.sample(range(len(y)),1024)
        for n in [128,256,512,1024]:
            idx=perm[:n]
            for col,s in enumerate(stat(q,ridge(x[idx],y[idx],q[0]))):
                if np.isfinite(s):res[n,col,l[0]].append(s)
print(counts)
for col in [0,1]:
    def scores(n):return {g:np.mean(v) for (a,c,g),v in res.items() if a==n and c==col}
    for n in (128,256,512,1024):
        s=scores(n);print(col,n,len(s),round(np.mean(list(s.values())),6),compare(s,scores(n//2)) if n>128 else '')

