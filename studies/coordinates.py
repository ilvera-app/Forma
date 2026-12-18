"""Action and observation capped test of sensor coding. Run as python -m studies.coordinates."""
import random,json,zlib,sys
from itertools import product
from collections import Counter
from forma import coordinates as co,dynamics as d,grounded as g
from forma.paths import *
from .coupling_owner import challenges
OUT=HOME/"results/coupling/basis"

def dev(i):
    rng=random.Random(767633+i)
    a,b=rng.randint(5,7),rng.randint(5,7)
    def part(n):
        y=[j%2 for j in range(n)]
        rng.shuffle(y)
        return y,[[ (q+1)%n,rng.randrange(n),rng.randrange(n)] for q in range(n)]
    x,l=part(a)
    y,r=part(b)
    rows=[]
    output=[]
    for u,v in product(range(a),range(b)):
        output.append(x[u]+2*y[v])
        rows.append(tuple(l[u][j]*b+r[v][(j+1+int(i>=18 and x[u] and j==2))%3] for j in range(3)))
    perm=list(range(4))
    rng.shuffle(perm)
    if perm==list(range(4)):perm.reverse()
    return d.Dynamics(tuple(output),tuple(rows)),perm


def sources():
    return {Path(p).name:sha(p) for p in (co.__file__,co.c.__file__,d.__file__,g.__file__,
        HOME/"forma/contextual.py",HOME/"forma/agency.py",__file__,HOME/"studies/COORDINATES.md",
        HOME/"studies/coupling_owner.py")}

def collect(i):
    m,perm=dev(i)
    data={}
    for name,encoding in (("plain",list(range(4))),("permuted",perm)):
        for mode in ("original","fixed","infer"):
            ledger=[]
            def observe(path):
                ledger.append(path)
                return encoding[m.forecast(path)]
            row=co.acquire(observe,key([i,name]),encoding[i%4],i+4477,mode=mode)
            require(sum(map(len,ledger))==row["steps"]<=2000 and len(ledger)==row["added"]<=384,"Costs")
            data[name+"-"+mode]=row
    path=OUT/f"{i:02}.z"
    path.parent.mkdir(parents=True,exist_ok=True)
    raw=zlib.compress(canonical(data))
    if path.exists():require(path.read_bytes()==raw,"Previous run differs")
    else:
        with path.open("xb") as f:f.write(raw)
    return sha(path)

def grade(i,lock):
    p=OUT/f"{i:02}.z"
    require(sha(p)==lock["archives"][str(i)],"Corrupt data")
    data=json.loads(zlib.decompress(p.read_bytes()))
    m,perm=dev(i)
    used={tuple(x) for k in data.values() for x,y in k["records"]}
    tests=d.judge_paths(3,128,excluded=used,seed=122917+i,shortest=14,longest=32)
    goals=challenges(44971+i,m)
    result={}
    for name,k in data.items():
        enc=perm if name.startswith("permuted") else list(range(4))
        model=d.Dynamics.restore(k["model"]) if k["model"] else None
        if model:model=d.Dynamics(tuple(enc.index(y) for y in model.output),model.transitions)
        require(all(enc[m.forecast(x)]==y for x,y in k["records"]),"Observation mismatch")
        attempts=passed=0
        for start,needs in goals:
            require(start not in used and g.propose(m,0,start,needs)["plan"],"Bad task")
            plan=g.propose(model,k["conflicts"],start,needs)
            attempts+=int(bool(plan["plan"]))
            passed+=int(d.enact(m.forecast,start,plan,needs)["passed"])
        result[name]=dict(exact=int(model is not None and m.difference(model) is None),
          offered=attempts,passed=passed,steps=k["steps"],queries=k["added"],available=int(bool(model)),
          hits=sum(bool(model and model.forecast(x)==m.forecast(x)) for x in tests),
          changed=int(k["encoder"]!=list(range(4))),conflict=int(bool(k["conflicts"])),
          probe_hash=key([x for x,y in k["records"]]),cuts=[k["encoder"][y] for y in enc])
    return result

def report():
    stamps={}
    for j in range(4):
        part=read(OUT/f"part{j}.json")
        require(part["sources"]==sources(),"Mixed versions")
        stamps.update(part["archives"])
    lock=dict(sources=sources(),archives=stamps)
    seal(OUT/"lock.json",lock)
    rows=[grade(i,lock) for i in range(36)]
    seal(OUT/"scores.json",rows)
    summary={}
    for group,subset in (("all",rows),("independent",rows[:18]),("coupled",rows[18:])):
        summary[group]={}
        for name in rows[0]:
            totals=Counter()
            for item in subset:
                totals.update({k:v for k,v in item[name].items() if type(v)==int})
            summary[group][name]=dict(totals)
            print(group,name,totals["exact"],totals["passed"],totals["offered"],totals["steps"])
    seal(OUT/"summary.json",summary)

if __name__=="__main__":
    if sys.argv[1]=="grade":report()
    else:
        j=int(sys.argv[1])
        stamp={str(i):collect(i) for i in range(j,36,4)}
        seal(OUT/f"part{j}.json",dict(sources=sources(),archives=stamp))
