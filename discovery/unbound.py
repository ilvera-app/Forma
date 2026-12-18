"""Post-hoc control using the same two paths and the same candidate limit, without tying variables."""
from .relation_trial import *

def independent(lib):
    out={}
    if len(lib.records)>=2:
        for y,w in lib.records[-1].items():
            old=lib.records[-2].get(y,())
            if len(old)!=len(w):continue
            slots=[j for j,(a,b)in enumerate(zip(old,w))if a!=b]
            if not 1<=len(slots)<=4:continue
            for values in itertools.product(range(4),repeat=len(slots)):
                v=list(w)
                for i,a in zip(slots,values):v[i]=a
                out[tuple(v)]=None
    if lib.records:
        for w in lib.records[-1].values():
            for i in range(len(w)):
                for a in range(4):out[w[:i]+(a,)+w[i+1:]]=None
    return list(out)[:320]+list(lib.memory)[:16]

def paired(i):
    seed=prepare()["seeds"][i]
    records=[]
    for group in ("independent","coupled"):
        lib=Archive()
        for j,(m,incident)in enumerate(series(seed,group)):
            res=explore(lambda w:run(m,w),1200,i*331+j,independent(lib),incident)
            lib.update(res)
            if incident:continue
            c=Counter(n=1)
            for b in [180,400,1200]:
                v=next(g for q,g,s in reversed(res["versions"])if q<=b)
                c[str(b)]=int(compare(m,v)is None)
            c["fixed_steps"]=int(compare(m,next(g for q,g,s in reversed(res["versions"])if s<=6000))is None)
            records.append(dict(group=group,i=i,j=j,stats=c))
    return records
if __name__=="__main__":
    total=defaultdict(Counter)
    ledger=[]
    with ProcessPoolExecutor(5)as pool:
        for batch in pool.map(paired,range(32)):
            for r in batch:total[r["group"]].update(r["stats"])
            ledger+=batch
    print(total)
    seal(OUT/"control.json",dict(source=sha(__file__),totals=total,ledger=ledger))
