"""After the lock, compare the selected probe and additional developer checks."""
from evaluation.sibling_replay import *
from discovery.field_owner import snapshot
from intent_core.algebra import deterministic

def batch(files,plans,edit=None):
    if not plans:return []
    try:out=execute(files,plans,[edit])
    except Exception:out=[]
    if out:return out[0]
    if len(plans)<=1:return [None]
    n=len(plans)//2
    return batch(files,plans[:n],edit)+batch(files,plans[n:],edit)

def grade(i):
    from discovery.field_checks import claims
    warnings.simplefilter("ignore")
    old=read(ROOT/"lock.json")
    rows=read(BASE/"judge/issues.json")
    require(key(rows)==read(OUT/"data.json")["private"],"changed comparison")
    r=rows[i]
    file=LEDGER/f"{i:04}.json"
    require(sha(file)==old[i]["prediction"]and r["uid"]==old[i]["uid"],"changed prediction")
    plan=read(file)
    status=read(BASE/"observations"/file.name)["stats"]
    s=read(BASE/"episodes"/file.name)["sample"]
    z=dict(i=i,uid=r["uid"],base=r["base"],fixed=r["fixed"],possibly_updated=r["edited"],status=status,
           warm=i<WARM,probe=bool(s),reproduced=False,arms={arm:{}for arm in ARMS})
    if not s:return z
    p=s["test"]
    z["reason"]=p["reason"]
    before=project(r)
    after=snapshot(r["repo"],r["fixed"])
    changed={k for k in set(before)|set(after)if before.get(k)!=after.get(k)}
    extra=[]
    try:
        known={semantic(q)for q in claims(before)}
        known.update(semantic(x["test"])for x in s["controls"])
        known.add(semantic(p))
        extra=[q for q in claims(after,changed)if semantic(q)not in known][:32]
    except Exception:pass
    probes=[p]+[a["test"]for a in s["controls"]]+extra
    cut=len(probes)-len(extra)
    a=batch(before,probes)
    b=batch(after,probes)
    b2=batch(after,[p])[0]
    a2=batch(before,[p])[0]
    def touched(y):return bool(y and changed.intersection(k for k,n in y["hit"]))
    ok=(normalize(a[0])==normalize(a2)==s["old"]and normalize(b[0])==normalize(b2)and
        normalize(b[0])is not None and judge(p,a[0])=="fail"and judge(p,b[0])=="pass"and
        all(touched(y)for y in [a[0],a2,b[0],b2]))
    z["reproduced"]=bool(ok)
    z["exact_contract"]=p["op"]in ("equal","predicate","same","implication","raises")
    z["extra"]=len(extra)
    regression=[j for j in range(cut,len(probes))if judge(probes[j],a[j])=="fail"and judge(probes[j],b[j])=="pass"
                and touched(a[j])and touched(b[j])]
    controls0=[j for j in range(1,cut)if normalize(a[j])and normalize(a[j])==normalize(b[j])and touched(a[j])]
    z["independent_failures"]=len(regression)
    cache={}
    for arm,answer in plan["answers"].items():
        sub=answer["proposal"]
        if not sub:continue
        edit=sub["edit"]
        if key(edit)not in cache:
            pred=batch(before,probes,edit)
            repeated=batch(before,[p],edit)[0]
            direct=bool(ok and normalize(pred[0])==normalize(repeated)==normalize(b[0])and edit[0]in changed)
            preserved=sum(normalize(pred[j])==normalize(a[j])for j in controls0)
            hits=sum(judge(probes[j],pred[j])=="pass"for j in regression)
            strict=direct and preserved==len(controls0)and hits==len(regression)and bool(regression)
            cache[key(edit)]=dict(proposed=True,op=sub["op"],direct=direct,controls=len(controls0),
                        preserved=preserved,extra_pass=hits,strict=bool(strict))
        z["arms"][arm]=cache[key(edit)]
    return z

def main():
    lock=read(ROOT/"lock.json")
    with ProcessPoolExecutor(5)as pool:rows=list(pool.map(grade,range(len(lock))))
    groups={}
    for name,part in [("all",rows),("warm",rows[:WARM]),("later",rows[WARM:])]:
        c=Counter(n=len(part))
        for t in part:
            for k,v in t["status"].items():
                if k!="n":c[k]+=v
            for k in ("probe","reproduced"):c[k]+=int(t[k])
            for arm,v in t["arms"].items():
                for k in ("proposed","direct","strict"):c[f"{arm}_{k}"]+=int(v.get(k,False))
        groups[name]=c
        print(name,c)
    seal(ROOT/"scores.json",dict(groups=groups,ledger=rows,lock=sha(ROOT/"lock.json"),grader=sha(__file__)))
if __name__=="__main__":main()
