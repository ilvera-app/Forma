"""Fresh devices for the conditional policy. Reuse the unchanged grading function."""
from . import coordinates as baseline
import sys,random,zlib
from collections import Counter
from itertools import product
from forma import routing as policy,coordinates as co,dynamics as d
from forma.paths import *

OUT=HOME/"results/coupling/routing"

def device(i):
    r=random.Random(593623+i)
    def part(n):
        bits=[q%2 for q in range(n)]
        r.shuffle(bits)
        rows=[[(q+1)%n,r.randrange(n),r.randrange(n)] for q in range(n)]
        return bits,rows
    a,b=r.randint(5,7),r.randint(5,7)
    x,l=part(a)
    y,t=part(b)
    rows=[]
    out=[]
    for u,v in product(range(a),range(b)):
        out.append(x[u]+2*y[v])
        rows.append(tuple(l[u][j]*b+t[v][(j+1+int(i>=24 and x[u] and j!=0))%3] for j in range(3)))
    perm=list(range(4))
    r.shuffle(perm)
    if perm==list(range(4)):perm.reverse()
    return d.Dynamics(tuple(out),tuple(rows)),perm

def collect(i):
    m,enc=device(i)
    data={}
    for mode in ("original","infer","route"):
        calls=[]
        def observe(x):
            calls.append(x)
            return enc[m.forecast(x)]
        args=(observe,key(["r",i]),enc[i%4],i+5194)
        k=policy.acquire(*args) if mode=="route" else co.acquire(*args,mode=mode)
        require(len(calls)==k["added"]<=384 and sum(map(len,calls))==k["steps"]<=2000,"Incorrect cost")
        data["permuted-"+mode]=k
    p=OUT/f"{i:02}.z"
    p.parent.mkdir(parents=True,exist_ok=True)
    raw=zlib.compress(canonical(data))
    if p.exists():require(p.read_bytes()==raw,"Previous run differs")
    else:
        with p.open("xb") as f:f.write(raw)
    return sha(p)

def sources():
    return dict(baseline.sources(),policy=sha(policy.__file__),adapter=sha(__file__),
                study=sha(HOME/"studies/ROUTING.md"))

def report():
    stamps={}
    for i in range(4):
        r=read(OUT/f"part{i}.json")
        require(r["sources"]==sources(),"Different experiment")
        stamps.update(r["archives"])
    lock=dict(sources=sources(),archives=stamps)
    seal(OUT/"lock.json",lock)
    previous=baseline.OUT,baseline.dev
    try:
        baseline.OUT,baseline.dev=OUT,device
        rows=[baseline.grade(i,lock) for i in range(48)]
    finally:baseline.OUT,baseline.dev=previous
    seal(OUT/"scores.json",rows)
    summary={}
    for group,subset in (("all",rows),("independent",rows[:24]),("coupled",rows[24:])):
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
        stamp={str(i):collect(i) for i in range(j,48,4)}
        seal(OUT/f"part{j}.json",dict(sources=sources(),archives=stamp))
