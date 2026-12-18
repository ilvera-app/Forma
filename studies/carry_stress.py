"""New correlated and boundary cases after scoring. No new selections."""
from .carry_data import OUT,LOCAL,valid,small
from .common_guest import measure
from forma import lab,concepts as c
from forma.paths import *
from collections import Counter
import itertools,random,time,warnings,sys

def inputs(i,known):
    rng=random.Random(int(key(["correlated",i])[:16],16))
    seen={key(x)for x,y in known}
    cases={}
    def add(x):
        h=key(x)
        if h not in seen and small(x):cases[h]=x
    def vary(x):
        if type(x)is str:
            return [x[::-1],x+x,x.upper(),x.lower(),x[:1],x[-1:],x[::2],x[1:-1],x.strip()," "+x,x+" "]
        if type(x)is list:
            v=[x[:1],x[-1:],x[::-1],x*2,x[1:],x[:-1],x[::2],x[:1]+x,x+x[-1:]]
            if x:v.extend([[x[0]]*len(x),x+[x[0]]])
            return v
        if type(x)is bool:return [not x]
        return [type(x)(k)for k in (0,-1,1,2,-2,3,7,10,16,31,32,63,100,x+1,x-1,2*x)]
    for xs,_ in known[:8]:
        for j,x in enumerate(xs):
            for src in xs:
                if type(src)is not type(x):continue
                for value in [src,*vary(src)]:
                    add(xs[:j]+[value]+xs[j+1:])
        for _ in range(10):
            add([rng.choice(vary(x))for x in xs])
    return sorted(cases.values(),key=lambda x:key([i,x]))[:48]

def run(part):
    warnings.simplefilter("ignore")
    checks=[];queries=[];payload={}
    for tag in ("new","sparse"):
        folder,out=(LOCAL,OUT)if tag=="new"else(LOCAL/"sparse",OUT/"sparse")
        owner=read(folder/"owner.json");shown=read(folder/"visible-8.json");held=read(folder/"later.json")
        plans=read(folder/("states-8.json"if tag=="new"else "frontier-8.json"))
        for k in sorted(plans)[part::4]:
            earlier=shown[k]+held[k]["rows"];xs=inputs(k,earlier)
            if not xs:continue
            entries={m:v["proposal"]for m,v in plans[k].items()if isinstance(v,dict)}
            keys=set()
            for v in plans[k].values():
                if not isinstance(v,dict):continue
                for code in v["state"]["live"]:keys.add(key(code))
            if tag=="new":
                old=read(OUT/"ledger.json")[k]["rounds"]["8"]
                solved={m:old[m]["ok"]for m in entries}
            else:
                old=read(out/"frontier-grades.json")["details"][k]
                solved={m:old["8"+m]for m in entries}
            checks.append((owner[k]["body"],owner[k]["source"][2],xs))
            queries.append(k);payload[k]=(entries,solved,tag)
    results,proof=lab.group(checks,size=10)
    outputs={};work=[]
    for k,out,(src,name,xs)in zip(queries,results,checks,strict=True):
        require(out.source==digest(src.encode())and key(xs)==key(out.calls),"Wrong reference")
        cases=[]
        for x,r in zip(xs,out.results):
            try:
                if r["ran"]and valid(x,r["value"]):cases.append([x,r["value"]])
            except (TypeError,ValueError,ArithmeticError):pass
        if not cases:continue
        outputs[k]=cases
        for p in set(p for p in payload[k][0].values()if p):work.append((k,p,cases))
    flags,bills=measure(work)
    records={}
    for k,cases in outputs.items():
        entries,solved,tag=payload[k]
        records[k]=dict(group=tag,n=len(cases),before=solved,
              after={m:solved[m]and bool(flags.get((k,p)))and all(flags[k,p])for m,p in entries.items()})
    print(len(records),seal(OUT/f"stress-{part}.json",dict(script=sha(__file__),supplement=seal(LOCAL/f"stress-{part}.json",outputs),
           reference=proof,runs=bills,records=records)))
def report():
    scores={}
    for part in range(4):
        pin=read(OUT/f"stress-{part}.json")
        require(pin["script"]==sha(__file__),"Changed checks")
        scores.update(pin["records"])
    output={}
    for tag in ("new","sparse"):
        rows=[v for v in scores.values()if v["group"]==tag]
        output[tag]=dict(n=len(rows),calls=sum(r["n"]for r in rows),
               before={m:sum(r["before"][m]for r in rows)for m in rows[0]["before"]},
               after={m:sum(r["after"][m]for r in rows)for m in rows[0]["after"]})
    print(output,seal(OUT/"stress.json",output))
if __name__=="__main__":report()if sys.argv[1]=="report"else run(int(sys.argv[1]))
