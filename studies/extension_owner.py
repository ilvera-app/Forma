"""Second, disjoint test. No hidden states, outcomes or corrections returned after prediction."""
import random,sys,subprocess
from itertools import product
from collections import Counter
from statistics import median
from forma.paths import *
from . import growth_owner as first,growth_teacher as teacher
OUT=teacher.OUT/"extension"
ARMS=("adaptive","extended")
GROUPS=("irreversible","two_losses","unfamiliar_loss","remap")


def sources():
    files=["forma/extended_algebra.py","studies/extension_owner.py","studies/extension_worker.py","results/growth/revision/before.json","forma/revise_algebra.py","studies/revise_owner.py","studies/revise_worker.py","results/growth/transfer/before.json","forma/algebra_session.py","forma/translation_growth.py","studies/expand_worker.py",
           "studies/expand_owner.py","results/growth/language.json","results/growth/before.json"]
    return dict(first.sources(),**{f:sha(HOME/f) for f in files})


def machine(parts,mask):
    # Reference machine with independently tabulated edges; reordering symbols is not needed to grade.
    states=list(product(*(range(n) for n,w,s in parts)))
    index={x:i for i,x in enumerate(states)}
    delta=[]
    for x in states:
        row=[]
        for j in range(4):
            y=tuple(min(n-1,v+w[j]) if s else (v+w[j])%n for v,(n,w,s) in zip(x,parts))
            row.append(index[y])
        delta.append(row)
    return dict(delta=delta,output=[(mask>>q)&1 for q in range(len(states))])


def value(m,x):
    q=0
    for j,k in enumerate(x):
        for _ in range(k):q=m["delta"][q][j]
    return m["output"][q]


def challenges():
    rng=random.Random(94511623)
    seen={r["signature"] for r in read(teacher.OUT/"before.json")["tasks"]}
    seen.update(first.signature(t)for t in teacher.curriculum())
    seen.update(r["signature"] for b in read(teacher.OUT/"transfer/before.json")["suite"] for r in b["trials"])
    seen.update(r["signature"] for b in read(teacher.OUT/"revision/before.json")["suite"] for r in b["trials"])
    suite=[]
    def draw(n,clip=False):
        while True:
            w=[rng.randrange(2 if clip else n)for _ in range(4)]
            if any(w):return n,w,clip
    for group in GROUPS:
        for block in range(2):
            trials=[]
            if group=="familiar":
                bases=[[(n,w,False)for n,w in row]for row in teacher.universe()]
            elif group=="remap":bases=[[draw(n) for n in (2,3,5)] for _ in range(3)]
            elif group=="period":bases=[[draw(n)] for n in rng.sample([4,7,8,9,11,13,16,19,23,25],4)]
            elif group=="noncyclic":bases=[[draw(3),draw(3),draw(3)] for _ in range(3)]
            elif group=="irreversible":bases=[[draw(n,True),draw(3)] for n in (3,4,5)]
            elif group=="two_losses":bases=[[draw(3,True),draw(4,True)]for _ in range(3)]
            elif group=="unfamiliar_loss":bases=[[draw(4,True),draw(7)]for _ in range(3)]
            else:bases=[[draw(2),draw(2),draw(5)] for _ in range(3)]
            for j in range(12):
                for _ in range(2000):
                    parts=bases[j] if j<len(bases) and group!="familiar" else [rng.choice(bases)[k]for k in range(len(bases[0]))]
                    if group=="familiar" and parts in bases:continue
                    size=1
                    for n,_,_ in parts:size*=n
                    m=machine(parts,rng.randrange(1,(1<<size)-1))
                    sig=key([value(m,x)for x in product(range(7),repeat=4)if sum(x)<=6])
                    if sig in seen:continue
                    seen.add(sig)
                    trials.append(dict(machine=m,signature=sig))
                    break
                else:raise ValueError("Insufficient independent tasks")
            suite.append(dict(group=group,trials=trials))
    rng.shuffle(suite)
    return suite


def demos(i,j,m):
    r=random.Random(84900611+100*i+j)
    words={}
    while len(words)<160:
        w=r.choices(range(4),k=r.randrange(1,14))
        x=tuple(w.count(q) for q in range(4))
        words[x]=value(m,x)
    return list(words.items())


def freeze():
    seal(OUT/"before.json",dict(sources=sources(),arms=ARMS,suite=challenges(),limit=12))


def gather(i,session):
    rng=random.Random(630061+i)
    trials=[]
    with subprocess.Popen([sys.executable,"-B","-m","studies.extension_worker"],
            stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
        ready=first.batch(proc,read(teacher.OUT/"language.json"))
        for j,case in enumerate(session["trials"]):
            m=case["machine"]
            pairs=demos(i,j,m)
            order=list(ARMS)
            rng.shuffle(order)
            rows={}
            for arm in order:
                res=first.batch(proc,dict(mode=arm,pairs=pairs))
                log=[]
                while "query" in res:
                    x=res["query"]
                    require(len(log)<12 and len(x)==4 and all(type(z)is int and z>=0 for z in x) and sum(x)<=31,"Invalid probe")
                    y=value(m,x)
                    log.append([x,y])
                    res=first.batch(proc,y)
                require(res["frozen"]["queries"]==log,"Query ledger")
                rows[arm]=res["frozen"]
            trials.append(rows)
        saved=first.batch(proc,dict(save=True))
        proc.stdin.close()
    require(proc.returncode==0,"Worker error")
    return seal(OUT/f"batch{i}.json",dict(ready=ready,trials=trials,saved=saved))


def judge(m,p):
    if not p:return "held"
    pairs=[(0,0)]
    visited=set(pairs)
    for u,v in pairs:
        if m["output"][u]!=p["output"][v]:return "wrong"
        for a,b in zip(m["delta"][u],p["delta"][v],strict=True):
            if (a,b) not in visited:
                visited.add((a,b))
                pairs.append((a,b))
    return "exact"


def grade(lock):
    stamps={}
    for b in range(4):stamps.update(read(OUT/f"part{b}.json"))
    seal(OUT/"lock.json",stamps)
    scores=[]
    for i,session in enumerate(lock["suite"]):
        path=OUT/f"batch{i}.json"
        require(sha(path)==stamps[str(i)],"Changed predictions")
        packet=read(path)
        memory=packet["saved"]
        for j,(r,case) in enumerate(zip(packet["trials"],session["trials"],strict=True)):
            m=case["machine"]
            rows={}
            for arm in ARMS:
                row=r[arm]
                p=row["code"]
                evidence=demos(i,j,m)+row["queries"]
                require(all(value(m,x)==y and (not p or value(p,x)==y)for x,y in evidence),"Bad prediction")
                if arm=="extended" and p:require(memory["learned"][key(p)]==p,"Missing memory")
                rows[arm]=dict(status=judge(m,p),ns=row["ns"],queries=len(row["queries"]),route=row["route"],
                               rejected=row.get("rejected",0),added=len(row["added"]),atoms=row["atoms"])
            scores.append(dict(session=i,trial=j,group=session["group"],rows=rows))
    seal(OUT/"scores.json",scores)
    summary={}
    for group in (*GROUPS,"all"):
        data=[r["rows"] for r in scores if group=="all" or r["group"]==group]
        summary[group]={}
        for a in ARMS:
            c=Counter(row[a]["status"] for row in data)
            summary[group][a]=dict(c,median_ms=median(row[a]["ns"] for row in data)/1e6,
                 total_s=sum(row[a]["ns"] for row in data)/1e9,queries=sum(row[a]["queries"]for row in data),
                 reused=sum(row[a]["route"]=="reuse" and row[a]["status"]=="exact" for row in data),
                 added=sum(row[a]["added"]for row in data))
        print(group,[(a,v.get("exact",0),v.get("wrong",0),v["reused"],round(v["median_ms"],1))for a,v in summary[group].items()])
    seal(OUT/"summary.json",summary)


if __name__=="__main__":
    cmd=sys.argv[1]
    if cmd=="freeze":freeze()
    else:
        lock=read(OUT/"before.json")
        require(lock["sources"]==sources(),"Different build")
        if cmd=="grade":grade(lock)
        else:
            stamps={}
            for i in range(int(cmd),len(lock["suite"]),4):
                stamps[str(i)]=gather(i,lock["suite"][i])
                print(i,flush=True)
            seal(OUT/f"part{cmd}.json",stamps)
