"""Only open later sources after every prediction is locked."""
from .grounded_run import *
from .general2_tree import snapshot,NEW
from .growth_cases import expanded
from discovery.field_think import normalize,judge,vary
from discovery.field_grade import batch
from collections import Counter
import itertools
from discovery.repo_context import context
def grade(work):
    with context():return evaluate(work)
def evaluate(work):
    warnings.simplefilter("ignore")
    name,i,digest=work
    f=OUT/name/f"issue-{i}.json"
    require(sha(f)==digest,"prediction")
    answer=read(f)
    meta=read(P/(PANELS[name]+"owner.json"))[i]
    pkt=answer["pkt"]
    r=dict(i=i,uid=meta["uid"],repo=meta["repo"],fixed=meta["fixed"],later_update=meta["edited"],new=meta["repo"]in NEW,
           parsed=int(pkt["stats"]["plans"]>0),ran=int(pkt["stats"]["ran"]),probe=int("test"in pkt),reproduced=0,extra=0)
    for arm in ARMS:r[arm]=dict(proposed=0,direct=0,strict=0,differential=0)
    if "test"not in pkt:return r
    p=pkt["test"]
    before=project(meta)
    after=snapshot(meta["repo"],meta["fixed"])
    changed={k for k in set(before)|set(after)if before.get(k)!=after.get(k)}
    suite=[p]+[q["test"]for q in pkt["controls"]]
    known={(q["setup"],q["expr"])for q in suite}
    cut=len(suite)
    try:
        known.update((q["setup"],q["expr"])for q in expanded(before,sorted(changed)))
        for q in expanded(after,sorted(changed)):
            ident=(q["setup"],q["expr"])
            if ident in known:continue
            known.add(ident)
            suite.append(q)
            if len(suite)-cut>=40:break
    except Exception:r["extra_unavailable"]=True
    end=len(suite)
    try:
        for q in itertools.islice(vary(p),20):
            if (q["setup"],q["expr"])not in known:suite.append(q)
    except Exception:pass
    a=batch(before,suite)
    b=batch(after,suite)
    a2=batch(before,[p])[0]
    b2=batch(after,[p])[0]
    def touched(o):return o and any(path in changed for path,n in o["hit"])
    repro=bool(judge(p,a[0])=="fail"and judge(p,b[0])=="pass"and normalize(a[0])==normalize(a2)==normalize(pkt["baseline"])
               and normalize(b[0])and normalize(b[0])==normalize(b2)and all(touched(u)for u in [a[0],a2,b[0],b2]))
    r["reproduced"]=int(repro)
    reg=[j for j in range(cut,end)if judge(suite[j],a[j])=="fail"and judge(suite[j],b[j])=="pass"and touched(a[j])and touched(b[j])]
    controls=[j for j in range(1,len(suite))if normalize(a[j])and normalize(a[j])==normalize(b[j])and touched(a[j])and b[j]["phase"]=="value"]
    variants=[j for j in range(end,len(suite))if normalize(a[j])and normalize(b[j])and normalize(a[j])!=normalize(b[j])and
              touched(a[j])and touched(b[j])and b[j]["phase"]=="value"]
    r.update(extra=len(reg),controls=len(controls),variants=len(variants))
    cache={}
    for arm,v in answer["arms"].items():
        require(v["charged"]<=LIMIT,"budget")
        edit=v["edit"]
        if not edit:continue
        if key(edit)not in cache:
            pred=batch(before,suite,edit)
            repeated=batch(before,[p],edit)[0]
            direct=bool(repro and edit[0]in changed and normalize(pred[0])==normalize(repeated)==normalize(b[0]))
            keep=all(normalize(pred[j])==normalize(b[j])for j in controls)
            match=all(normalize(pred[j])==normalize(b[j])for j in reg+variants)
            strict=direct and keep and match and bool(reg)
            diff=direct and keep and match and len(variants)>=2 and len(controls)>=2
            cache[key(edit)]=dict(proposed=1,direct=int(direct),strict=int(strict),differential=int(diff))
        r[arm]=cache[key(edit)]
    return r
if __name__=="__main__":
    lock=read(ROOT/"v2-lock.json")
    require(design()==lock["protocol"],"protocol")
    for name,prefix in PANELS.items():
        meta=read(D/(prefix+"cases.json"))
        hashes=lock["panels"][name]
        require(key(read(P/(prefix+"owner.json")))==meta["private"]and len(hashes)==meta["n"],"cases")
        with ProcessPoolExecutor(4)as pool:rows=list(pool.map(grade,[(name,i,h)for i,h in enumerate(hashes)]))
        totals={k:sum(r[k]for r in rows)for k in ["parsed","ran","probe","reproduced"]}
        totals["n"]=len(rows)
        totals["reproduced_with_extra"]=sum(bool(r["extra"])and r["reproduced"]for r in rows)
        for a in ARMS:totals[a]={k:sum(r[a][k]for r in rows)for k in rows[0][a]}
        print(totals)
        seal(ROOT/f"v2-{name}.json",dict(totals=totals,rows=rows))
