"""Independent owner for the hidden-state experiment. No policies in this module."""
import json,sys,subprocess,random,zlib,time
from collections import Counter
from itertools import product
from forma import dynamics as d
from forma.paths import *
from .coupling_owner import challenges

OUT=HOME/"results/relations/hidden"
ARMS=("original","route","live","fixed","blind","no_context")
FAMILIES=("independent","one_way","two_way","delayed")

def sources():
    files=["studies/RELATIONS.md","studies/relations.py","studies/relation_worker.py","studies/coupling_owner.py"]
    return {f:sha(HOME/f) for f in files+["forma/"+s+".py" for s in (
        "agency","relational","grounded","routing","coordinates","coordination","contextual","dynamics")]}

def device(i):
    r=random.Random(709248103+i)
    kind=i//20
    a,b=r.randint(5,7),r.randint(5,7)
    def sub(n):
        bits=[q%2 for q in range(n)]
        r.shuffle(bits)
        cycle=r.randrange(3)
        table=[[(q+1)%n if j==cycle else r.randrange(n) for j in range(3)] for q in range(n)]
        return bits,table
    x,left=sub(a)
    y,right=sub(b)
    gate=r.randrange(3)
    trigger=r.randrange(a)
    perm=list(range(4))
    r.shuffle(perm)
    rows=[]
    out=[]
    for u,v in product(range(a),range(b)):
        out.append(perm[x[u]+2*y[v]])
        def transition(j):
            p=int(kind==2 and j==gate and y[v])
            q=int((kind in (1,2) and j!=gate and x[u]) or (kind==3 and u==trigger))
            return left[u][(j+p)%3]*b+right[v][(j+q)%3]
        rows.append(tuple(map(transition,range(3))))
    return d.Dynamics(tuple(out),tuple(rows))

def collect(i,proc):
    m=device(i)
    rng=random.Random(i+188621)
    preference=rng.randrange(4)
    seed=rng.randrange(2**32)
    rows={}
    def send(obj):
        proc.stdin.write(canonical(obj)+b"\n")
        proc.stdin.flush()
    for arm in ARMS:
        start=time.perf_counter()
        send(dict(source=key([seed,preference]),preference=preference,seed=seed,mode=arm))
        data=[]
        cost=0
        while True:
            msg=json.loads(proc.stdout.readline())
            if "frozen" in msg:
                k=msg["frozen"]
                require(k["records"]==data and k["steps"]==cost and k["added"]==len(data),"Ledger mismatch")
                rows[arm]=dict(packet=k,seconds=time.perf_counter()-start)
                break
            x=d.word(msg["query"],3)
            cost+=len(x)
            require(cost<=2000 and len(data)<384,"Exceeded allowance")
            value=m.forecast(x)
            data.append([list(x),value])
            send(value)
    p=OUT/f"{i:02}.z"
    raw=zlib.compress(canonical(rows))
    with p.open("xb") as f:f.write(raw)
    return sha(p)

def tasks(i,m):
    for j in range(1000):
        try:return challenges(939065+i+1000*j,m),j
        except ValueError as ex:
            if str(ex)!="No nontrivial goal":raise
    raise ValueError("No feasible batch")

def counts(model):
    # Independent equivalence check for each possible balanced display partition.
    values=[]
    for b in (1,2,3):
        cls=[int(y in (0,b)) for y in model.output]
        while True:
            table={}
            v=[table.setdefault((cls[q],*(cls[r] for r in row)),len(table)) for q,row in enumerate(model.transitions)]
            if cls==v:break
            cls=v
        values.append(len(set(cls[q] for q in model.access)))
    return values

def grade(i,h):
    p=OUT/f"{i:02}.z"
    require(sha(p)==h,"Changed archive")
    rows=json.loads(zlib.decompress(p.read_bytes()))
    m=device(i)
    used={tuple(x) for r in rows.values() for x,_ in r["packet"]["records"]}
    goals,retries=tasks(i,m)
    paths=d.judge_paths(3,128,excluded=used,seed=6663571+i,shortest=14,longest=32)
    require(all(x not in used and d.policy(m,[x],needs,range(3))["plan"] for x,needs in goals),"Invalid goal")
    out={}
    for arm,row in rows.items():
        k=row["packet"]
        require(k["digest"]==key({a:b for a,b in k.items() if a!="digest"}),"Changed packet")
        model=d.Dynamics.restore(k["model"]) if k["model"] else None
        require(all(m.forecast(x)==y for x,y in k["records"]),"Training mismatch")
        if model and "links" in k:require([t["states"] for t in k["links"]]==counts(model),"Invalid partition")
        bad=sum(not model or model.forecast(x)!=y for x,y in k["records"])
        require(k["conflicts"]==bad,"Bad inconsistency count")
        offered=passed=0
        if model and not bad:
            for start,needs in goals:
                plan=d.policy(model,[start],needs,range(3))
                offered+=int(bool(plan["plan"]))
                passed+=int(d.enact(m.forecast,start,plan,needs)["passed"])
        out[arm]=dict(passed=passed,offered=offered,wrong=offered-passed,conflicted=int(bool(bad)),
            exact=int(bool(model and m.difference(model) is None)),classes=int(bool(model and counts(model)==counts(m))),
            hits=sum(bool(model and model.forecast(x)==m.forecast(x)) for x in paths),
            actions=k["steps"],queries=k["added"],ms=round(1000*row["seconds"]),
            questions=key([x for x,y in k["records"]]))
    return dict(rows=out,retries=retries,group=FAMILIES[i//20])

def report():
    stamps={}
    for i in range(4):
        r=read(OUT/f"part{i}.json")
        require(r["sources"]==sources(),"Different experiment")
        stamps.update(r["archives"])
    seal(OUT/"lock.json",dict(sources=sources(),archives=stamps))
    data=[grade(i,stamps[str(i)]) for i in range(80)]
    seal(OUT/"scores.json",data)
    summary={}
    for group in ("all",*FAMILIES):
        subset=[r["rows"] for r in data if group=="all" or r["group"]==group]
        summary[group]={}
        for name in ARMS:
            totals=Counter()
            for item in subset:
                totals.update({k:v for k,v in item[name].items() if type(v)==int})
            summary[group][name]=dict(totals)
        print(group,[(n,v["passed"],v["exact"],v["wrong"])for n,v in summary[group].items()])
    seal(OUT/"summary.json",summary)

if __name__=="__main__":
    if sys.argv[1]=="grade":report()
    else:
        j=int(sys.argv[1])
        stamp={}
        OUT.mkdir(exist_ok=True,parents=True)
        with subprocess.Popen([sys.executable,"-B","-m","studies.relation_worker"],
                             stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
            try:
                for i in range(j,80,4):
                    p=OUT/f"{i:02}.z"
                    stamp[str(i)]=sha(p) if p.exists() else collect(i,proc)
                    print(i,flush=True)
            finally:proc.stdin.close()
        require(proc.returncode==0,"Worker error")
        seal(OUT/f"part{j}.json",dict(sources=sources(),archives=stamp))
