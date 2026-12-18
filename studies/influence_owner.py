"""Reference dynamics and scorer. Never imported by the learner."""
import json,sys,subprocess,zlib,random,time
from collections import Counter
from forma.paths import *
from forma import dynamics as d
from forma.influence import plan,restore

OUT=HOME/"results/relations/interventions"
GROUPS=("selector","logic","feedback","dense")
ARMS=("live","passive","fixed","blind","fresh")
def sources():
    return {f:sha(HOME/f) for f in ("forma/agency.py","forma/influence.py","forma/dynamics.py",
        "studies/INFLUENCE.md","studies/influence_worker.py","studies/influence_owner.py")}

def device(i):
    g=i//20
    r=random.Random(51938073+i)
    edges=[]
    for a in range(3):
        rules=[]
        for j in range(8):
            support=r.sample(range(8),8)
            if g==0:
                # A switch chooses two different inputs, with an optional enable line.
                b=r.choice((3,4))
                code=sum((((k>> (1+(k&1)))&1) ^ ((k>>3)&1))<<k for k in range(1<<b))
            elif g==1:
                b=r.choice((3,4))
                code=r.getrandbits(1<<b)
            elif g==2:
                b=r.choice((3,4))
                support=[j]+[v for v in support if v!=j]
                # Keep or flip the current register depending on a predicate of its neighbors.
                predicate=r.getrandbits(1<<(b-1))
                code=sum(((k&1)^((predicate>>(k//2))&1))<<k for k in range(1<<b))
            else:
                b=r.choice((5,6))
                code=r.getrandbits(1<<b)
            rules.append((support[:b],code,r.randrange(2)))
        def move(x):
            y=0
            for j,(parents,code,invert) in enumerate(rules):
                k=sum(((x>>v)&1)<<pos for pos,v in enumerate(parents))
                y|=(((code>>k)&1)^invert)<<j
            return y
        edges.append([move(x) for x in range(256)])
    return d.Dynamics(tuple(range(256)),tuple(zip(*edges)))


def acquire(i,proc):
    m=device(i)
    rng=random.Random(i+9271917)
    seeds=[rng.randrange(2**32) for _ in range(2)]
    goal=sum(1<<j for j in rng.sample(range(8),3))
    token=key([goal,seeds])
    result={}
    for arm in ARMS:
        prior=None
        log=[]
        start=time.perf_counter()
        for stage in ([1] if arm=="fresh" else [0,1]):
            job=dict(source=token,bits=8,width=3,budget=48,seed=seeds[stage],goal=goal,
                     mode=arm if arm!="fresh" else "live",prior=prior)
            proc.stdin.write(canonical(job)+b"\n")
            proc.stdin.flush()
            while True:
                q=json.loads(proc.stdout.readline())
                if isinstance(q,dict):
                    require(q["observations"]==log and len(log)==(48 if stage==0 or arm=="fresh" else 96),
                            "Ledger mismatch")
                    require(q["parent"]==(prior["digest"] if prior else None),"Lost parent")
                    prior=q
                    result[arm+str(stage)]=q
                    break
                a,x=q
                require(type(a)==type(x)==int and 0<=a<3 and 0<=x<256 and len(log)<96 and
                        not any((a,x)==(j,v) for j,v,_ in log),"Invalid paid intervention")
                y=m.transitions[x][a]
                log.append([a,x,y])
                proc.stdin.write(canonical(y)+b"\n")
                proc.stdin.flush()
        result[arm+"-ms"]=round((time.perf_counter()-start)*1000)
    p=OUT/f"{i:02}.z"
    with p.open("xb") as f:f.write(zlib.compress(canonical(result)))
    return sha(p)


def requests(m,i,used):
    r=random.Random(i+391117)
    starts=[x for x in range(256) if all((a,x) not in used for a in range(3))]
    r.shuffle(starts)
    tasks=[]
    for start in starts:
        reachable={start:0}
        for depth in range(1,6):
            for q in list(reachable):
                for nxt in m.transitions[q]:
                    reachable.setdefault(nxt,depth)
        mask=sum(1<<j for j in r.sample(range(8),r.choice((4,5,6))))
        values={}
        for q,depth in reachable.items():values.setdefault(q&mask,depth)
        allowed=[v for v,depth in values.items() if depth>=2]
        if allowed:tasks.append((start,mask,r.choice(allowed)))
        if len(tasks)==8:return tasks
    raise ValueError("Insufficient shared holdout")


def controls(k):
    nearest=[]
    diagonal=[]
    for a in range(3):
        rows=[(x,y) for j,x,y in k["observations"] if a==j]
        nearest.append([min(rows,key=lambda t:(t[0]^x).bit_count())[1] for x in range(256)])
        predictions=[]
        for j in range(8):
            pred=[]
            for bit in (0,1):
                vals=[(y>>j)&1 for x,y in rows if (x>>j)&1==bit]
                pred.append(int(sum(vals)*2>len(vals)))
            predictions.append(pred)
        diagonal.append([sum(v[(x>>j)&1]<<j for j,v in enumerate(predictions)) for x in range(256)])
    return {name:d.Dynamics(tuple(range(256)),tuple(zip(*t))) for name,t in
            (("nearest",nearest),("diagonal",diagonal))}

def parents(m):
    result=set()
    for a in range(3):
        for j in range(8):
            diff=0
            for x in range(256):diff|=m.transitions[x][a]^m.transitions[x^(1<<j)][a]
            for i in range(8):
                if diff&(1<<i):result.add((a,j,i))
    return result


def score(m,true,model,goals,hold,k):
    pred=parents(model)
    witness=set()
    if k:
        evidence={(a,x):y for a,x,y in k["observations"]}
        require(all(m.transitions[x][a]==y for (a,x),y in evidence.items()),"Fabricated measurement")
        for a,f in enumerate(k["fields"]):
            for j,i,left,right in f["witnesses"]:
                require(left^right==1<<j and (evidence[a,left]^evidence[a,right])&(1<<i),"Invalid witness")
                witness.add((a,j,i))
        require(witness<=pred and witness<=true,"Lost witnessed influence")
    offered=passed=faithful=0
    for start,mask,value in goals:
        route=plan(model,start,mask,value)
        if not route:continue
        offered+=1
        q=start
        right=True
        for a,prediction in route["steps"]:
            q=m.transitions[q][a]
            right=right and q==prediction
        ok=int(q&mask==value)
        passed+=ok
        faithful+=int(right and ok)
    return dict(correct=passed,faithful=faithful,wrong=offered-passed,held=8-offered,
          exact=int(model.transitions==m.transitions),map_exact=int(pred==true),
          hits=sum(m.transitions[x][a]==model.transitions[x][a] for a,x in hold),held_transitions=len(hold),
          tp=len(true&pred),fp=len(pred-true),fn=len(true-pred),witnesses=len(witness),
          questions=key([r[:2] for r in k["observations"]]) if k else None)


def grade(i,h):
    p=OUT/f"{i:02}.z"
    require(sha(p)==h,"Changed data")
    data=json.loads(zlib.decompress(p.read_bytes()))
    m=device(i)
    truth=parents(m)
    used={(a,x) for arm in ARMS for a,x,_ in data[arm+"1"]["observations"]}
    hold=[(a,x)for a in range(3) for x in range(256) if (a,x) not in used]
    goals=requests(m,i,used)
    require(all(plan(m,*t) for t in goals),"Impossible request")
    rows={}
    for arm in (*ARMS,"early"):
        k=data[arm+"1" if arm!="early" else "live0"]
        model=restore(k,k["source"])
        rows[arm]=score(m,truth,model,goals,hold,k)
    for arm,model in controls(data["live1"]).items():
        rows[arm]=score(m,truth,model,goals,hold,None)
    return dict(rows=rows,group=GROUPS[i//20],goals=goals)


def report():
    stamps={}
    for j in range(4):
        r=read(OUT/f"part{j}.json")
        require(r["sources"]==sources(),"Different experiment")
        stamps.update(r["archives"])
    seal(OUT/"lock.json",dict(sources=sources(),archives=stamps))
    data=[grade(i,stamps[str(i)]) for i in range(80)]
    seal(OUT/"scores.json",data)
    report={}
    for group in ("all",*GROUPS):
        subset=[item["rows"] for item in data if group=="all" or item["group"]==group]
        report[group]={}
        for arm in subset[0]:
            totals=Counter()
            for item in subset:
                totals.update({k:v for k,v in item[arm].items() if type(v)==int})
            report[group][arm]=dict(totals)
        print(group,[(a,q["correct"],q["exact"],q["map_exact"])for a,q in report[group].items()])
    seal(OUT/"summary.json",report)


if __name__=="__main__":
    if sys.argv[1]=="grade":report()
    else:
        j=int(sys.argv[1])
        stamp={}
        OUT.mkdir(exist_ok=True,parents=True)
        with subprocess.Popen([sys.executable,"-B","-m","studies.influence_worker"],
                             stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
            try:
                for i in range(j,80,4):
                    p=OUT/f"{i:02}.z"
                    stamp[str(i)]=sha(p) if p.exists() else acquire(i,proc)
                    print(i,flush=True)
            finally:proc.stdin.close()
        require(proc.returncode==0,"Worker error")
        seal(OUT/f"part{j}.json",dict(sources=sources(),archives=stamp))
