"""Chronological retention study. Score only after all predictions in all histories are sealed."""
import sys,time,random,subprocess,zlib
from collections import Counter
from statistics import median
from itertools import product
from forma.paths import *
from . import growth_owner as first,extension_owner as prev,growth_teacher as teacher
from .growth_audit import equivalent

OUT=HOME/"results/retention"
LANGUAGE=teacher.OUT/"language.json"
WORKER="studies.retention_worker"
ARMS=("frozen","lru","lfu","learned","all")
GROUPS=("stable","bursts","drift","cold","mixture")
REPEATS=4
LENGTH=48
CAP=6
N=160
SEED=390764617


def sources():
    files=["forma/retention.py","studies/retention_owner.py","studies/retention_worker.py",
           "studies/growth_audit.py","results/growth/extension/before.json"]
    return dict(prev.sources(),**{f:sha(HOME/f) for f in files})


def signature(m):
    return key([prev.value(m,x)for x in product(range(7),repeat=4)if sum(x)<=6])


def exclude():
    seen={r["signature"] for r in read(teacher.OUT/"before.json")["tasks"]}
    seen.update(first.signature(t)for t in teacher.curriculum())
    for name in ("transfer","revision","extension"):
        seen.update(r["signature"] for b in read(teacher.OUT/name/"before.json")["suite"]for r in b["trials"])
    return seen


def make(rng,kind):
    def effect(n,s=False):
        while True:
            w=[rng.randrange(2 if s else n)for _ in range(4)]
            if 1<=sum(v!=0 for v in w)<=4:return n,w,s
    if kind==0:return [effect(rng.choice((11,13,16,19,23,25,29)))]
    if kind==1:return [effect(2),effect(3),effect(5)]
    if kind==2:return [effect(rng.choice((3,4,5)),True),effect(rng.choice((3,4,5)))]
    if kind==3:return [effect(4,True),effect(7)]
    if kind==4:return [effect(3),effect(3),effect(3)]
    return [effect(3,True),effect(5,True)]


def suite():
    rng=random.Random(SEED)
    seen=exclude()
    used=set()
    sessions=[]
    for group in GROUPS:
        for rep in range(REPEATS):
            def fresh():
                while True:
                    a=make(rng,rng.randrange(6))
                    if key(a) not in used:
                        used.add(key(a))
                        return a
            bases=[fresh() for _ in range(18)]
            trials=[]
            for j in range(LENGTH):
                if group=="stable":idx=rng.randrange(5)
                if group=="bursts":idx=rng.randrange(4) if rng.random()<.54 else None
                if group=="drift":idx=rng.randrange(5)+5*(j//16)
                if group=="cold":idx=None
                if group=="mixture":idx=rng.choices(range(18),weights=[1/(k+1)**.85 for k in range(18)])[0]
                parts=fresh() if idx is None else bases[idx]
                for attempt in range(256):
                    if attempt and attempt%32==0:parts=fresh()
                    n=1
                    for a,w,s in parts:n*=a
                    m=prev.machine(parts,rng.randrange(1,(1<<n)-1))
                    sig=signature(m)
                    if sig in seen:continue
                    seen.add(sig)
                    trials.append(dict(machine=m,signature=sig,source=key(parts)))
                    break
                else:raise ValueError("No novel readout")
            sessions.append(dict(group=group,trials=trials))
    rng.shuffle(sessions)
    return sessions


def freeze():
    h=seal(OUT/"before.json",dict(sources=sources(),arms=ARMS,suite=suite(),capacity=CAP,
                 demos=N,queries=12,checkpoint=12,language=sha(LANGUAGE)))
    print("sealed",h)


def demos(i,j,m):
    r=random.Random(SEED+860915+1000*i+j)
    words={}
    while len(words)<N:
        w=r.choices(range(4),k=r.randrange(1,14))
        x=tuple(w.count(q) for q in range(4))
        words[x]=prev.value(m,x)
    return list(words.items())


def episode(i,session,arm):
    trials=[]
    checkpoints=[]
    with subprocess.Popen([sys.executable,"-B","-m",WORKER],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
        ready=first.batch(proc,dict(mode=arm,capacity=CAP,library=read(LANGUAGE)))
        require(ready["ready"],"Worker not ready")
        for j,r in enumerate(session["trials"]):
            m=r["machine"]
            pairs=demos(i,j,m)
            start=time.perf_counter_ns()
            response=first.batch(proc,dict(pairs=pairs))
            events=[]
            while "query" in response:
                x=response["query"]
                require(len(events)<12 and len(x)==4 and all(type(z)is int and z>=0 for z in x) and sum(x)<=31,"Bad intervention")
                y=prev.value(m,x)
                events.append([x,y])
                response=first.batch(proc,y)
            packet=response["result"]
            require(events==packet["queries"],"Unreported request")
            if (j+1)%12==0:checkpoints.append(first.batch(proc,dict(save=True))["saved"])
            trials.append(dict(packet,wall=time.perf_counter_ns()-start))
        proc.stdin.close()
    require(proc.returncode==0,"Worker error")
    return dict(trials=trials,checkpoints=checkpoints)


def run(b,lock):
    stamps={}
    for i in range(b,len(lock["suite"]),4):
        session=lock["suite"][i]
        order=list(ARMS)
        random.Random(SEED+i+512).shuffle(order)
        for arm in order:
            path=OUT/f"{i:02}-{arm}.z"
            if not path.exists():
                data=episode(i,session,arm)
                with path.open("xb")as f:f.write(zlib.compress(canonical(data)))
            stamps[path.name]=sha(path)
        print(i,flush=True)
    seal(OUT/f"part{b}.json",dict(stamps=stamps,build=key(lock)))


def grade(lock):
    stamps={}
    for b in range(4):
        doc=read(OUT/f"part{b}.json")
        require(doc["build"]==key(lock),"Modified experiment")
        stamps.update(doc["stamps"])
    seal(OUT/"lock.json",stamps)
    scores=[]
    seen=exclude()
    for i,sess in enumerate(lock["suite"]):
        rows={}
        for arm in ARMS:
            p=OUT/f"{i:02}-{arm}.z"
            require(sha(p)==stamps[p.name],"Predictions changed")
            r=json.loads(zlib.decompress(p.read_bytes()))
            require(len(r["trials"])==LENGTH and len(r["checkpoints"])==LENGTH//12,"Incomplete stream")
            rows[arm]=r
        previous={a:set() for a in ARMS}
        for j,r in enumerate(sess["trials"]):
            m=r["machine"]
            require(signature(m)==r["signature"] and r["signature"] not in seen,"Duplicate task")
            seen.add(r["signature"])
            pairs=demos(i,j,m)
            results={}
            for arm,doc in rows.items():
                p=doc["trials"][j]
                if p["route"]=="reuse":require(p["origin"] in previous[arm],"Leaked structure")
                previous[arm]=set(p["retained"])
                require(len(previous[arm])<=(0 if arm=="frozen" else LENGTH if arm=="all" else CAP),"Memory cap")
                if (j+1)%12==0:
                    saved=doc["checkpoints"][j//12]
                    require(set(saved["entries"])==previous[arm] and saved["tick"]==j+1,"Bad checkpoint")
                    for k,e in saved["entries"].items():require(key(e["t"])==k,"Changed structure")
                code=p["code"]
                require(len(p["queries"])<=12 and all(prev.value(m,x)==y and (not code or prev.value(code,x)==y)
                    for x,y in pairs+p["queries"]),"Measurement error")
                status=prev.judge(m,code)
                require(equivalent(m,code)==status,"Independent checker disagreement")
                results[arm]=dict(status=status,wall=p["wall"],ns=p["ns"],queries=len(p["queries"]),
                    route=p["route"],rejected=p["rejected"],size=len(p["retained"]),evicted=int(bool(p["evicted"])))
            scores.append(dict(session=i,trial=j,group=sess["group"],rows=results))
    seal(OUT/"scores.json",scores)
    summary={}
    for label in (*GROUPS,"all"):
        data=[r["rows"]for r in scores if label=="all" or r["group"]==label]
        summary[label]={}
        for arm in ARMS:
            c=Counter(row[arm]["status"] for row in data)
            summary[label][arm]=dict(c,median_ms=median(row[arm]["wall"]for row in data)/1e6,
                total_s=sum(row[arm]["wall"]for row in data)/1e9,queries=sum(row[arm]["queries"]for row in data),
                reuse=sum(row[arm]["route"]=="reuse" for row in data))
        print(label,[(a,v.get("exact",0),v.get("wrong",0),v["reuse"],round(v["total_s"],2))for a,v in summary[label].items()])
    seal(OUT/"summary.json",summary)


if __name__=="__main__":
    cmd=sys.argv[1]
    if cmd=="freeze":freeze()
    else:
        lock=read(OUT/"before.json")
        require(lock["sources"]==sources() and lock['language']==sha(LANGUAGE),"Changed build")
        if cmd=="grade":grade(lock)
        else:run(int(cmd),lock)
