"""Grader-side observability audit, isolated from prediction. Check every extractable regression."""
from .inquest_scoring import *
def inspect_one(item):
    warnings.simplefilter("ignore")
    name,i=item
    meta=read(P/(PANELS[name]+"owner.json"))[i]
    before=project(meta)
    after=snapshot(meta["repo"],meta["fixed"])
    changed=sorted(k for k in set(before)|set(after)if before.get(k)!=after.get(k))
    seen=set()
    suite=[]
    err=False
    try:
        seen.update((q["setup"],q["expr"])for q in expanded(before,changed))
        for q in expanded(after,changed):
            tag=(q["setup"],q["expr"])
            if tag in seen:continue
            seen.add(tag)
            suite.append(q)
    except Exception:err=True
    touched=lambda r:r and any(k in changed for k,n in r["hit"])
    matched=0
    for j in range(0,len(suite),20):
        part=suite[j:j+20]
        for q,a,b in zip(part,batch(before,part),batch(after,part),strict=True):
            if judge(q,a)=="fail"and judge(q,b)=="pass"and touched(a)and touched(b):matched+=1
    return dict(i=i,changed=len(changed),extracted=len(suite),matched=matched,error=err)
if __name__=="__main__":
    require(design()==read(ROOT/"v2-lock.json")["protocol"],"lock")
    for name,prefix in PANELS.items():
        n=read(D/(prefix+"cases.json"))["n"]
        with ProcessPoolExecutor(4)as pool:rows=list(pool.map(inspect_one,[(name,i)for i in range(n)]))
        out={k:sum(bool(v[k])for v in rows)for k in ["extracted","matched","error"]}
        print(name,out)
        seal(ROOT/f"coverage-{name}.json",dict(rows=rows,totals=out))
