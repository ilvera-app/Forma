"""New confirmation set. Owner uses independent action tables and grades only locked proposals."""
import json,sys,subprocess,zlib,random
from collections import Counter
from forma.paths import *
from forma import dynamics as d,deliberation as de,influence
from .influence_owner import parents

OUT=HOME/"results/relations/adaptive"
GROUPS=("low","mixed","high")
def sources():
    return {f:sha(HOME/f) for f in ("forma/agency.py","forma/influence.py","forma/dynamics.py",
        "forma/deliberation.py","studies/DELIBERATION.md","studies/deliberation_worker.py",
        "studies/influence_owner.py","studies/deliberation_owner.py")}

def device(i):
    g=i//16
    r=random.Random(71017021+i)
    edges=[]
    for a in range(3):
        col=[0]*256
        for j in range(8):
            b=r.randint(2+g,4+g)
            support=r.sample(range(8),b)
            code=r.getrandbits(1<<b)
            # Some rules reuse a smaller relation in two different contexts.
            if r.random()<.35:
                m=1<<(b-1)
                row=r.getrandbits(m)
                code=(row<<m)|(row^r.getrandbits(m//2))
            for x in range(256):
                idx=sum(((x>>v)&1)<<pos for pos,v in enumerate(support))
                col[x]|=((code>>idx)&1)<<j
        edges.append(col)
    return d.Dynamics(tuple(range(256)),tuple(zip(*edges)))

def collect(i,proc):
    m=device(i)
    rng=random.Random(i+39203)
    seed=rng.randrange(2**30)
    goal=sum(1<<v for v in rng.sample(range(8),3))
    def ask(mode,n,prior=None):
        data=list(prior["observations"]) if prior else []
        job=dict(source=key([goal,seed]),bits=8,width=3,seed=seed+len(data),goal=goal,mode=mode,prior=prior)
        job["cap" if mode=="live" else "budget"]=n
        proc.stdin.write(canonical(job)+b"\n")
        proc.stdin.flush()
        seen={(a,x) for a,x,y in data}
        while True:
            msg=json.loads(proc.stdout.readline())
            if isinstance(msg,dict):
                k=msg["packet"]
                require(k["observations"]==data and len(data)<=336,"Incorrect records")
                return k
            a,x=msg
            require(0<=a<3 and 0<=x<256 and (a,x) not in seen and len(data)<336,"Invalid query")
            y=m.transitions[x][a]
            seen.add((a,x))
            data.append([a,x,y])
            proc.stdin.write(canonical(y)+b"\n")
            proc.stdin.flush()
    early=ask("live",96)
    active=early if de.assess(early)["stable"] else ask("live",240,early)
    passive=ask("passive",len(active["observations"]))
    require(len(active["observations"])==len(passive["observations"]),"Different costs")
    path=OUT/f"{i:02}.z"
    with path.open("xb") as f:f.write(zlib.compress(canonical(dict(early=early,active=active,passive=passive))))
    return sha(path)

def goals(m,i):
    rng=random.Random(77828+i)
    result=[]
    for start in rng.sample(range(256),256):
        mask=sum(1<<j for j in rng.sample(range(8),6))
        reached={start:0}
        for depth in range(1,6):
            for q in list(reached):
                for nxt in m.transitions[q]:
                    reached.setdefault(nxt,depth)
        labels={}
        for q,t in reached.items():labels.setdefault(q&mask,t)
        possible=[y for y,t in labels.items() if t>=3]
        if possible:result.append((start,mask,rng.choice(possible)))
        if len(result)==8:return result
    raise ValueError("No goals")

def grade(i,h):
    p=OUT/f"{i:02}.z"
    require(sha(p)==h,"Changed archive")
    rows=json.loads(zlib.decompress(p.read_bytes()))
    m=device(i)
    tasks=goals(m,i)
    used={(a,x) for k in rows.values() for a,x,y in k["observations"]}
    withheld=[(a,x) for a in range(3) for x in range(256) if (a,x) not in used]
    truth=parents(m)
    result={}
    for arm,k in dict(rows,strict=rows["active"]).items():
        model=influence.restore(k,k["source"])
        require(all(m.transitions[x][a]==y for a,x,y in k["observations"]),"Bad label")
        observed={(a,x) for a,x,y in k["observations"]}
        offered=passed=faithful=novel=transfer=0
        for task in tasks:
            path=de.forecast(k,k["source"],*task,strict=arm=="strict")
            if not path:continue
            start,mask,value=task
            offered+=1
            q=start
            unseen=False
            right=True
            for a,pred in path["steps"]:
                unseen|=(a,q) not in observed
                q=m.transitions[q][a]
                right&=q==pred
            ok=q&mask==value
            passed+=int(ok)
            faithful+=int(right and ok)
            novel+=int(unseen)
            transfer+=int(unseen and ok)
        pred=parents(model)
        result[arm]=dict(correct=passed,faithful=faithful,wrong=offered-passed,held=8-offered,
          exact=int(model.transitions==m.transitions),map_exact=int(truth==pred),novel=novel,transfer=transfer,
          opportunities=len(withheld),hits=sum(model.transitions[x][a]==m.transitions[x][a] for a,x in withheld),
          tp=len(pred&truth),fp=len(pred-truth),fn=len(truth-pred),queries=len(observed),
          stable=int(de.assess(k)["stable"]))
    return dict(group=GROUPS[i//16],rows=result,goals=tasks)
def report():
    stamps={}
    for j in range(4):
        r=read(OUT/f"part{j}.json")
        require(r["sources"]==sources(),"Different experiment")
        stamps.update(r["archives"])
    seal(OUT/"lock.json",dict(sources=sources(),archives=stamps))
    data=[grade(i,stamps[str(i)]) for i in range(48)]
    seal(OUT/"scores.json",data)
    report={}
    for group in ("all",*GROUPS):
        subset=[item["rows"] for item in data if group=="all" or item["group"]==group]
        report[group]={}
        for arm in subset[0]:
            totals=Counter()
            for item in subset:totals.update(item[arm])
            report[group][arm]=dict(totals)
        print(group,[(a,q["correct"],q["exact"],q["wrong"],q["queries"]) for a,q in report[group].items()])
    seal(OUT/"summary.json",report)

if __name__=="__main__":
    if sys.argv[1]=="grade":report()
    else:
        j=int(sys.argv[1])
        stamp={}
        OUT.mkdir(exist_ok=True,parents=True)
        with subprocess.Popen([sys.executable,"-B","-m","studies.deliberation_worker"],
                             stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
            try:
                for i in range(j,48,4):
                    p=OUT/f"{i:02}.z"
                    stamp[str(i)]=sha(p) if p.exists() else collect(i,proc)
                    print(i,flush=True)
            finally:proc.stdin.close()
        require(proc.returncode==0,"Worker error")
        seal(OUT/f"part{j}.json",dict(sources=sources(),archives=stamp))
