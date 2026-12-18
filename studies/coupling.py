"""Frozen local comparison. Run acquire before grade. No outcomes flow back to acquisition."""
import json,sys,random,zlib
from collections import Counter
from forma import grounded as g, dynamics as d, agency, world
from forma.paths import *
from . import coupling_owner as owner

OUT=HOME/"results/coupling"
MODES=("whole","split","goal","live")
def sources():
    return {Path(p).name:sha(p) for p in (g.__file__,d.__file__,agency.__file__,world.__file__,
            owner.__file__,__file__,HOME/"studies/COUPLING.md")}

def scope(i,mode):
    return dict(project="lights",revision=key(["device",i]),width=3,bits=2,mode=mode)

def acquire(i):
    _,m=owner.device(i)
    archives={}
    for mode in MODES:
        preference=random.Random(31049+i).randrange(4)
        for tag,n in (("early",96),("late",288),("fresh",288)):
            prior=archives[mode+"-early"] if tag=="late" else None
            ledger=[]
            def observe(seq):
                ledger.append(seq)
                return m.forecast(seq)
            packet=g.learn(**scope(i,mode),observe=observe,budget=n,preference=preference,
                           prior=prior,seed=i+547)
            snapshot=json.loads(canonical(packet))
            k,model=g.restore(snapshot,scope(i,mode))
            require(k["added"]==len(ledger)<=n and k["steps"]==sum(map(len,ledger)),"Budget mismatch")
            require(not prior or k["records"][:96]==g.unpack(prior,scope(i,mode))["records"],"History lost")
            archives[mode+"-"+tag]=snapshot
    path=OUT/"frozen"/f"{i:02}.z"
    data=zlib.compress(canonical(archives),6)
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():
        require(path.read_bytes()==data,"Previous archive differs")
    else:
        with path.open("xb") as f:f.write(data)
    return sha(path)

def evaluate(i,manifest):
    path=OUT/"frozen"/f"{i:02}.z"
    require(sha(path)==manifest["archives"][str(i)],"Altered observations")
    archives=json.loads(zlib.decompress(path.read_bytes()))
    family,m=owner.device(i)
    models={name:g.restore(snapshot,scope(i,name.split("-")[0])) for name,snapshot in archives.items()}
    seen=set(tuple(x) for k,_ in models.values() for x,_ in k["records"])
    trials=d.judge_paths(3,128,excluded=seen,seed=663348+i,shortest=14,longest=32)
    goals=owner.challenges(i,m)
    require(all(x not in seen for x,_ in goals),"Seen start")
    def score(model,conflicts):
        diff=m.difference(model) if model else None
        hits=sum(bool(model and m.forecast(t)==model.forecast(t)) for t in trials)
        outcomes=[]
        for start,needs in goals:
            p=g.propose(model,conflicts,start,needs)
            single=g.propose(model,conflicts,start,needs[:1])
            actual=d.enact(m.forecast,start,p,needs)
            partial=d.enact(m.forecast,start,single,needs)
            outcomes.append(dict(attempt=bool(p["plan"]),passed=actual["passed"],single=partial["passed"],
                actions=[s["action"] for s in actual["steps"][1:]],issue=actual["issue"]))
        return dict(exact=int(model is not None and diff is None),difference=diff,
           available=int(model is not None),conflict=int(bool(conflicts)),hits=hits,
           passed=sum(t["passed"] for t in outcomes),attempts=sum(t["attempt"] for t in outcomes),
           single=sum(t["single"] for t in outcomes),plans=outcomes)
    rows={"oracle":score(m,0)}
    require(rows["oracle"]["passed"]==4,"Unreachable goal")
    for name,(k,model) in models.items():
        spent=k["steps"]
        if name.endswith("-late"):
            spent+=models[name.replace("-late","-early")][0]["steps"]
        rows[name]=dict(**score(model,k["conflicts"]),states=len(model) if model else 0,
            queries=len(k["records"]),steps=spent,dimensions=sum(len(v)-1 for v in k["dimensions"]),
            trace=key([x for x,y in k["records"]]))
        if name=="live-late":
            collapsed=model.collapsed() if model else None
            rows["visible"]=score(collapsed,k["conflicts"])
    return dict(family=family,device=i,rows=rows,test_hash=key(trials),
            goals=[dict(start=x,needs=[t.report() for t in needs]) for x,needs in goals])

def summary(data):
    sums={}
    for family in ("all",*owner.FAMILIES):
        subset=[v["rows"] for v in data if family=="all" or v["family"]==family]
        by_arm={}
        for name in subset[0]:
            totals=Counter()
            for row in subset:
                totals.update({k:v for k,v in row[name].items() if type(v)==int})
            by_arm[name]=dict(totals)
        pairs={}
        for a,b in (("split-late","whole-late"),("goal-late","split-late"),("live-late","goal-late"),
                    ("live-late","live-fresh"),("live-late","visible"),("live-late","live-early")):
            pair={}
            for metric in ("passed","hits","exact"):
                delta=[row[a][metric]-row[b][metric] for row in subset]
                pair[metric]=dict(wins=sum(x>0 for x in delta),losses=sum(x<0 for x in delta),delta=sum(delta))
            pair["different"]=sum(row[a].get("trace")!=row[b].get("trace") for row in subset)
            pairs[a+" vs "+b]=pair
        sums[family]=dict(arms=by_arm,pairs=pairs)
    return sums

def main(cmd):
    if cmd.isdigit():
        part=int(cmd)
        stamps={}
        for i in range(part,72,4):
            stamps[str(i)]=acquire(i)
            print("archived",i,flush=True)
        seal(OUT/f"part{part}.json",dict(sources=sources(),archives=stamps))
    elif cmd=="grade":
        archives={}
        for j in range(4):
            p=read(OUT/f"part{j}.json")
            require(p["sources"]==sources(),"Different experiment")
            archives.update(p["archives"])
        manifest=dict(sources=sources(),archives=archives)
        seal(OUT/"lock.json",manifest)
        data=[evaluate(i,manifest) for i in range(72)]
        seal(OUT/"scores.json",data)
        s=summary(data)
        seal(OUT/"summary.json",s)
        for a,row in s["all"]["arms"].items():
            print(a,row["exact"],row["passed"],row["hits"],row["conflict"])
    else:raise ValueError(cmd)

if __name__=="__main__":main(sys.argv[1])
