"""Transfer and recoding after the first experiment. See COORDINATION.md."""
import random,sys,json,zlib
from itertools import product
from collections import Counter
from forma import coordination as c, dynamics as d, grounded as g, contextual, agency
from forma.paths import *
from .coupling_owner import challenges

OUT=HOME/"results/coupling/transfer"
GROUPS=("independent","coupled","delayed","recoded")
def recode(y):
    return y^((y&1)<<1)

def device(i):
    if i>=72:
        m=device(i-72)
        return d.Dynamics(tuple(map(recode,m.output)),m.transitions)
    r=random.Random(1480371+i)
    a,b=5+i%3,5+i//3%3
    def transitions(n):
        perms=[]
        for _ in range(3):
            col=list(range(n))
            r.shuffle(col)
            perms.append(col)
        return list(zip(*perms))
    def lights(n):
        z=[j%2 for j in range(n)]
        r.shuffle(z)
        return z
    x,y=lights(a),lights(b)
    l,rhs=transitions(a),transitions(b)
    if i>=48:
        word=tuple(r.choices(range(3),k=5+i%3))
        b=len(word)+1
        y=[0]*(b-1)+[1]
        def match(path):
            return max([0]+[k for k in range(1,b) if word[:k]==path[-k:]])
        rhs=[[match(word[:v]+(j,)) for j in range(3)] for v in range(b)]
    outputs,edges=[],[]
    for u,v in product(range(a),range(b)):
        outputs.append(x[u]+2*y[v])
        edges.append(tuple(l[u][j]*b+rhs[v][(j+int(24<=i<48 and u%2))%3] for j in range(3)))
    return d.Dynamics(tuple(outputs),tuple(edges))

def sources():
    return {Path(p).name:sha(p) for p in (c.__file__,contextual.__file__,g.__file__,d.__file__,
        agency.__file__,__file__,HOME/"studies/coupling_owner.py",HOME/"studies/COORDINATION.md")}

def acquire(i):
    m=device(i)
    base=i if i<72 else i-72
    preference=random.Random(331+base).randrange(4)
    if i>=72:preference=recode(preference)
    results={}
    for budget in (384,768):
        for name in (("original","local","separate","switch","live") if budget==384 else ("original","switch","live")):
            stream=d.Instrument(3,m.forecast,key(["new",i]),budget)
            seed=base+5131
            if name in ("local","original"):
                s=(contextual.LocalStudent if name=="local" else d.Student)(stream)
                model=s.learn(seed=seed)
                info=dict(mode="joint",distinctions=s.refuted)
            else:
                model,info=c.coordinate(stream,2,preference,seed,live=name=="live",allow_joint=name!="separate")
            require(stream.cost<=budget,"Budget exceeded")
            results[name+str(budget)]=dict(model=model.pack() if model else None,
                            info=info,training=stream.transcript())
    path=OUT/f"{i:02}.z"
    path.parent.mkdir(parents=True,exist_ok=True)
    data=zlib.compress(canonical(results))
    if path.exists():require(path.read_bytes()==data,"Archive differs")
    else:
        with path.open("xb") as f:f.write(data)
    return sha(path)

def load(i,lock):
    p=OUT/f"{i:02}.z"
    require(sha(p)==lock["archives"][str(i)],"Altered training")
    return json.loads(zlib.decompress(p.read_bytes()))

def sequential(model,start,needs,env):
    # Plan clause 1, then clause 2 from that predicted destination. Never re-optimize on the judge.
    seq=start
    for need in needs:
        p=g.propose(model,0,seq,[need],5-(len(seq)-len(start)))
        if not p["plan"]:return False
        seq=d.enact(model.forecast,seq,p,[need])["finish"]
    return all(t.test_on(env,env.advance(seq)) for t in needs)

def grade(i,lock):
    m=device(i)
    base=i if i<72 else i-72
    tasks=challenges(99104+base,device(base))
    if i>=72:
        tasks=[(start,tuple(d.Need(n.name,n.test,tuple(map(recode,n.values)))for n in needs))for start,needs in tasks]
    rows=load(i,lock)
    paired=load(i+72 if i<24 else base,lock) if i<24 or i>=72 else {}
    used={tuple(x) for r in [*rows.values(),*paired.values()] for x,y in r["training"]["observations"]}
    trials=d.judge_paths(3,128,excluded=used,seed=67221+base,shortest=14,longest=32)
    require(all(x not in used for x,_ in tasks),"Start observed")
    out={}
    rows["oracle"]=dict(model=m.pack(),info={},training=dict(events=0,observations=[]))
    for name,row in rows.items():
        data=row["training"]["observations"]
        require(all(m.forecast(x)==y for x,y in data),"Fabricated observation")
        model=d.Dynamics.restore(row["model"]) if row["model"] else None
        bad=sum(not model or model.forecast(x)!=y for x,y in data)
        passed=offered=seq=0
        for start,needs in tasks:
            p=g.propose(model,bad,start,needs)
            offered+=int(bool(p["plan"]))
            passed+=int(d.enact(m.forecast,start,p,needs)["passed"])
            if model and not bad:
                seq+=int(sequential(model,start,needs,m))
        diff=m.difference(model) if model else None
        out[name]=dict(exact=int(model is not None and diff is None),difference=diff,
           available=int(model is not None),conflict=int(bool(bad)),passed=passed,offered=offered,serial=seq,
           hits=sum(bool(model and m.forecast(t)==model.forecast(t)) for t in trials),
           queries=len(data),steps=row["training"]["events"],joint=int(row["info"].get("mode")=="joint"),
           evidence=key([x for x,y in data]))
    require(out["oracle"]["passed"]==4,"Infeasible goal")
    return dict(device=i,group=GROUPS[i//24],rows=out)

def report():
    archives={}
    for j in range(4):
        r=read(OUT/f"part{j}.json")
        require(r["sources"]==sources(),"Different experiment")
        archives.update(r["archives"])
    lock=dict(archives=archives,sources=sources())
    seal(OUT/"lock.json",lock)
    data=[grade(i,lock) for i in range(96)]
    seal(OUT/"scores.json",data)
    summary={}
    for group in ("all",*GROUPS):
        subset=[r["rows"] for r in data if group=="all" or r["group"]==group]
        arms={}
        for name in subset[0]:
            totals=Counter()
            for row in subset:totals.update({k:v for k,v in row[name].items() if type(v)==int})
            arms[name]=dict(totals)
        summary[group]=arms
        print(group,[(k,v["exact"],v["passed"]) for k,v in arms.items()])
    seal(OUT/"summary.json",summary)

if __name__=="__main__":
    if sys.argv[1]=="grade":report()
    else:
        j=int(sys.argv[1])
        files={}
        for i in range(j,96,4):
            files[str(i)]=acquire(i)
            print(i,flush=True)
        seal(OUT/f"part{j}.json",dict(sources=sources(),archives=files))
