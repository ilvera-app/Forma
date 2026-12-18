"""Publish only the old project and a single failing user-facing assertion.
The owner alone can compare with the historical developer implementation."""
from .growth_cases import *
from discovery.field_think import execute,judge,normalize
from concurrent.futures import ProcessPoolExecutor
def attempt(files,checks,track=False):
    if not checks:return []
    try:
        replies=execute(files,checks,track=track)
        if replies:return replies[0]
    except Exception:pass
    return [None]*len(checks)
def public(i):
    warnings.simplefilter("ignore")
    job=read(D/"harvest.json")["jobs"][i]
    row=get(job)
    f=P/"screen"/f"{i}.json"
    if f.exists():return read(f)["reason"]
    old=row["source"]
    new=old|row["changes"]
    checks=row["added"]
    a=attempt(old,checks)
    bad=[t for t,q in enumerate(checks)if judge(q,a[t])=="fail"and normalize(a[t])]
    chosen=None
    reason="no observable failure"
    if bad:
        reason="no reproduced change"
        b=attempt(new,checks)
        for t in bad:
            if judge(checks[t],b[t])!="pass"or not normalize(b[t]):continue
            if not all(any(path in row["impl"]for path,n in r["hit"])for r in [a[t],b[t]]):continue
            chosen=t
            break
    if chosen is not None:
        p=checks[chosen]
        q=attempt(old,[p],True)[0]
        if normalize(q)==normalize(a[chosen])and q["lines"]:
            reason="eligible"
            words=set(re.findall(r"\w+",p["expr"]))
            nearby=sorted(row["before"],key=lambda x:-len(words&set(re.findall(r"\w+",x["expr"]))))[:14]
            # No test from the fixing revision other than the one failing example.
            oldchecks=attempt(old,nearby,True)
            controls=[dict(test=t,observed=normalize(r),lines=r["lines"])for t,r in zip(nearby,oldchecks)
                     if normalize(r) and judge(t,r)=="pass"][:8]
            data=dict(source=old,test=p,baseline=q,controls=controls)
            pub=P/"public"/f"{i}.bin"
            if not pub.exists():atomic(pub,zlib.compress(canonical(data),3))
            seal(f,dict(reason=reason,digest=sha(pub),choice=chosen))
            print(i,reason,len(controls),flush=True)
            return reason
        reason="unstable"
    seal(f,dict(reason=reason))
    return reason
if __name__=="__main__":
    jobs=read(D/"harvest.json")["jobs"]
    with ProcessPoolExecutor(4)as pool:status=list(pool.map(public,range(len(jobs))))
    ids=[i for i,s in enumerate(status)if s=="eligible"]
    seal(D/"public.json",dict(jobs=ids,status=dict(Counter(status)),digests=[sha(P/"public"/f"{i}.bin")for i in ids],owner=sha(__file__)))
    print(len(jobs),dict(Counter(status)))
