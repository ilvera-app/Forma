"""Post-lock falsification only. This module never provides feedback to a learner."""
from .field_grade import *
import random,difflib

def challenge(p):
    t=ast.parse(p["expr"],mode="eval")
    pool={}
    def add():
        u=ast.unparse(t)
        if u!=p["expr"]:pool[u]=dict(p,expr=u)
    for n in ast.walk(t):
        if not isinstance(n,ast.Constant):continue
        old=n.value
        if type(old)is str and 0<len(old)<=80:
            for j in range(len(old)):
                for v in ("0","9","x","A"," ","-",".","é",""):
                    n.value=old[:j]+v+old[j+1:]
                    add()
        elif type(old)is int:
            for v in range(-2,16):
                n.value=v
                add()
        n.value=old
    return sorted(pool.values(),key=lambda x:key(x["expr"]))[:64]

def inspect_case(row):
    warnings.simplefilter("ignore")
    i=row["i"]
    r=read(BASE/"judge/issues.json")[i]
    packet=read(BASE/"episodes"/f"{i:04}.json")["sample"]
    f=BASE/"proposals"/f"{i:04}.json"
    require(sha(f)==read(OUT/"lock.json")[i]["prediction"],"proposal changed")
    proposals=read(f)["answers"]
    a=project(r)
    b=snapshot(r["repo"],r["fixed"])
    p=packet["test"]
    used={q["test"]["expr"]for q in packet["controls"]}
    extra=[q for q in challenge(p)if q["expr"]not in used]
    def collect(files,edit=None):
        return [normalize(v)for pos in range(0,len(extra),12)for v in batch(files,extra[pos:pos+12],edit)]
    y=collect(a);z=collect(b)
    evidence={}
    for arm,trial in proposals.items():
        proposal=trial["proposal"]
        if not proposal:continue
        edit=proposal["edit"]
        changed=collect(a,edit)
        c=Counter(attempted=len(extra))
        for x,t,v in zip(y,z,changed,strict=True):
            if x is None or t is None:continue
            c["comparable"]+=1
            c["differences"]+=int(x!=t)
            c["matches"]+=int(t==v)
            c["changed_correctly"]+=int(x!=t and t==v)
            c["regressions"]+=int(x==t and t!=v)
        evidence[arm]=c
    return row["uid"],evidence

if __name__=="__main__":
    selected=[r for r in read(OUT/"scores.json")["ledger"]if any(r["arms"].values())]
    with ProcessPoolExecutor(4)as pool:res=dict(pool.map(inspect_case,selected))
    seal(OUT/"stress.json",dict(source=sha(__file__),lock=sha(OUT/"lock.json"),results=res))
    for k,v in res.items():print(k,v.get("online"))
