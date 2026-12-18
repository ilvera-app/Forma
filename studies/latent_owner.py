"""Independent owner for the hidden-state experiment. No policies in this module."""
import json,sys,subprocess,random,zlib,time
from collections import Counter
from itertools import product
from forma import dynamics as d
from forma.paths import *
from .coupling_owner import challenges

from importlib.metadata import version
OUT=HOME/"results/signal/confirmation"
ARMS=("route","live","blind","aliases","static","hybrid","signal")
FAMILIES=("independent","one_way","two_way","private","reciprocal_private","flat")

def sources():
    files=["studies/LATENT.md","studies/latent_owner.py","studies/latent_worker.py","studies/coupling_owner.py"]
    return dict({f:sha(HOME/f) for f in files+["forma/"+s+".py" for s in (
        "agency","relational","grounded","routing","coordinates","coordination","contextual","dynamics",
        "hidden_signal","factored_memory","aliases","paths","latent")]},solver=version("python-sat"))

def device(i):
    rng=random.Random(781646943+i)
    kind=i//16
    def random_rows(n):
        return list(zip(*(rng.sample(range(n),n) for _ in range(3))))
    if kind==5:
        n=rng.randint(19,34)
        display=[i%4 for i in range(n)]
        rng.shuffle(display)
        return d.Dynamics(tuple(display),tuple(random_rows(n)))
    def side(n):
        output=[j%2 for j in range(n)]
        rng.shuffle(output)
        hidden=output.copy()
        for j in rng.sample(range(n),rng.randint(1,2)):hidden[j]^=1
        normal=random_rows(n)
        alternative=random_rows(n)
        gate=set(rng.sample(range(3),rng.randint(1,3)))
        modified=[tuple(alt if a in gate else y for a,(alt,y) in enumerate(zip(variation,row)))
                    for variation,row in zip(alternative,normal)]
        return output,hidden,(normal,modified)
    a,b=rng.randint(4,7),rng.randint(4,7)
    x,hx,left=side(a)
    y,hy,right=side(b)
    display=rng.sample(range(4),4)
    output=[]
    edges=[]
    for u,v in product(range(a),range(b)):
        l=hy[v] if kind==4 else (y[v] if kind==2 else 0)
        r=hx[u] if kind in (3,4) else (x[u] if kind in (1,2) else 0)
        output.append(display[x[u]+2*y[v]])
        edges.append(tuple(left[l][u][j]*b+right[r][v][j] for j in range(3)))
    return d.Dynamics(tuple(output),tuple(edges))

def collect(i,proc):
    m=device(i)
    rng=random.Random(i+1593602)
    preference=rng.randrange(4)
    seed=rng.randrange(2**32)
    rows={}
    def send(obj):
        proc.stdin.write(canonical(obj)+b"\n")
        proc.stdin.flush()
    order=[a for a in ARMS if a!="signal"]
    rng.shuffle(order)
    for arm in order:
        start=time.perf_counter()
        send(dict(source=key([seed,preference]),preference=preference,seed=seed,mode=arm))
        data=[]
        cost=0
        while True:
            msg=json.loads(proc.stdout.readline())
            if "branch" in msg:
                k=msg["branch"]
                require(arm=="hybrid" and k["records"]==data and k["steps"]==cost and
                        k["added"]==len(data),"Branch ledger mismatch")
                rows["signal"]=dict(packet=k,seconds=time.perf_counter()-start)
                continue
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
        try:return challenges(649167+i+1000*j,m),j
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
    paths=d.judge_paths(3,128,excluded=used,seed=6362091+i,shortest=14,longest=32)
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
            actions=k["steps"],queries=k["added"],ms=round(1000*row["seconds"]),timeouts=k.get("timeouts",0),
            questions=key([x for x,y in k["records"]]))
    return dict(rows=out,retries=retries,group=FAMILIES[i//16])

def report():
    stamps={}
    for i in range(4):
        r=read(OUT/f"part{i}.json")
        require(r["sources"]==sources(),"Different experiment")
        stamps.update(r["archives"])
    seal(OUT/"lock.json",dict(sources=sources(),archives=stamps))
    data=[grade(i,stamps[str(i)]) for i in range(96)]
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
    OUT.mkdir(exist_ok=True,parents=True)
    seal(OUT/"before.json",dict(sources=sources(),devices=96,arms=ARMS))
    if sys.argv[1]=="grade":report()
    else:
        j=int(sys.argv[1])
        stamp={}
        OUT.mkdir(exist_ok=True,parents=True)
        with subprocess.Popen([sys.executable,"-B","-m","studies.latent_worker"],
                             stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
            try:
                for i in range(j,96,4):
                    p=OUT/f"{i:02}.z"
                    stamp[str(i)]=sha(p) if p.exists() else collect(i,proc)
                    print(i,flush=True)
            finally:proc.stdin.close()
        require(proc.returncode==0,"Worker error")
        seal(OUT/f"part{j}.json",dict(sources=sources(),archives=stamp))
