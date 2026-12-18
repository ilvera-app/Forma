"""Freeze anonymous algebra test and grade by reachability, including arbitrarily long futures."""
import sys,time,random,subprocess
from itertools import product,permutations
from collections import Counter
from statistics import median
from forma.paths import *
from . import growth_teacher as t
from .growth_teacher import OUT
from . import procedure_owner as old


def sources():
    files=["forma/paths.py","forma/growing_language.py","forma/latent_algebra.py","studies/relation_data.py",
           "studies/procedure_owner.py","studies/growth_owner.py","studies/growth_worker.py",
           "studies/growth_strong.py","studies/growth_teacher.py"]
    return {f:sha(HOME/f) for f in files}


def batch(proc,data):
    proc.stdin.write(canonical(data)+b"\n")
    proc.stdin.flush()
    return json.loads(proc.stdout.readline())


def worker():
    return subprocess.Popen([sys.executable,"-B","-m","studies.growth_worker"],
            stdin=subprocess.PIPE,stdout=subprocess.PIPE)


def reference(task):
    parts,mask=task
    origin=(0,)*len(parts)
    def step(v,j):return tuple((a+w[j])%m for a,(m,w) in zip(v,parts))
    def out(v):
        k=0
        for a,(m,w) in zip(v,parts):k=k*m+a
        return (mask>>k)&1
    return origin,step,out


def check(task,code):
    if not code:return dict(status="held")
    origin,step,out=reference(task)
    visited={(origin,0)}
    queue=[(origin,0,())]
    for v,q,w in queue:
        if out(v)!=code["output"][q]:return dict(status="wrong",witness=w)
        for j in range(4):
            pair=step(v,j),code["delta"][q][j]
            if pair not in visited:
                visited.add(pair)
                queue.append((*pair,w+(j,)))
    return dict(status="exact",pairs=len(queue))


def signature(task):
    return key([t.truth(task,w) for w in product(range(7),repeat=4) if sum(w)<=6])


def tasks():
    rng=random.Random(921781394)
    seen={signature(r) for r in t.curriculum()}
    world=t.universe()
    examples=[]
    for group in ("pair","triple","outside","shift"):
        for i in range(24):
            for _ in range(1000):
                a,b,c=rng.sample(world,3)
                parts=[a[0],b[1],c[2]]
                if group=="pair":parts.pop(i%3)
                if group=="outside":
                    parts=[(n,[rng.randrange(n) for _ in range(4)]) for n in (2,3,5)]
                    if not all(any(w) for n,w in parts):continue
                if group=="shift":
                    parts=[(rng.choice([4,7,8,11]),[rng.randrange(1,4)for _ in range(4)])]
                if group=="triple" and any(parts==r for r in world):continue
                task=t.define(parts,rng)
                h=signature(task)
                if h in seen:continue
                seen.add(h)
                examples.append(dict(group=group,task=task,signature=h))
                break
            else:raise ValueError("No new challenge")
    rng.shuffle(examples)
    return examples


def demos(i,task):
    # Independent random streams; no selection on label or hidden-state coverage.
    rng=random.Random(36391038+i)
    pairs={}
    while len(pairs)<160:
        w=rng.choices(range(4),k=rng.randrange(1,14))
        counts=tuple(w.count(q) for q in range(4))
        pairs[counts]=t.truth(task,counts)
    return list(pairs.items())


def freeze():
    data=t.training()
    with worker() as proc:
        result=batch(proc,data)
        proc.stdin.close()
    require(proc.returncode==0,"Training failure")
    seal(OUT/"language.json",result)
    challenges=tasks()
    seal(OUT/"before.json",dict(sources=sources(),training=key(data),learner=key(result),tasks=challenges,
         arms=["whole","small","flat","parts","once","recursive","privileged"],support=160))
    print("locked",key(result),len(challenges))


def run(j,lock):
    stamps={}
    with worker() as proc:
        ready=batch(proc,read(OUT/"language.json"))
        for i,r in enumerate(lock["tasks"]):
            if i%4!=j:continue
            pairs=demos(i,r["task"])
            rows=batch(proc,pairs)
            require(set(rows)==set(lock['arms']),"Missing comparison")
            stamps[str(i)]=seal(OUT/f"predictions/{i:02}.json",dict(demos=pairs,rows=rows))
        proc.stdin.close()
    require(proc.returncode==0,"Inference failure")
    seal(OUT/f"part{j}.json",dict(stamps=stamps,ready=ready,build=key(lock)))
    print(ready)


def archive(data):
    specs=read(old.OUT/"before.json")["tasks"]
    results=[]
    for (i,_),token in zip(t.prior(),data["archive"],strict=True):
        if not token:continue
        code=token["code"]
        checks=passed=0
        for n in [6,8,12,17,23]:
            for x in old.testset(i+5000,n)+[(1<<(n*n))-1]:
                y=0
                for a,b in product(range(n),repeat=2):
                    q=0
                    for k in range(n):
                        j=((x>>(a*n+k))&1)+2*((x>>(k*n+b))&1)
                        q=code["delta"][q][j]
                    y|=code["output"][q]<<(a*n+b)
                checks+=1
                passed+=int(y==old.measure(specs[i]["spec"],n,x))
        results.append(dict(id=i,checks=checks,passed=passed))
    return results


def grade(lock):
    stamp={}
    for j in range(4):
        packet=read(OUT/f"part{j}.json")
        require(packet['build']==key(lock),"Changed trials")
        stamp.update(packet["stamps"])
    seal(OUT/"lock.json",stamp)
    data=read(OUT/"language.json")
    roots=[check(task,r)for task,r in zip(t.curriculum(),data["roots"],strict=True)]
    print("roots",roots)
    old_scores=archive(data)
    print("archive",old_scores)
    scores=[]
    for i,r in enumerate(lock["tasks"]):
        p=OUT/f"predictions/{i:02}.json"
        require(sha(p)==stamp[str(i)],"Corrupt packet")
        record=read(p)
        require(key(record["demos"])==key(demos(i,r["task"])),"Trial changed")
        rows={}
        for arm,v in record['rows'].items():
            code=v['code']
            if code:
                for w,y in record['demos']:
                    q=0
                    for j,n in enumerate(w):
                        for _ in range(n):q=code["delta"][q][j]
                    require(code["output"][q]==y,"Contradicts demonstration")
            rows[arm]=dict(check(r["task"],code),ns=v["ns"],tested=v["tested"])
        scores.append(dict(group=r["group"],rows=rows))
    seal(OUT/"scores.json",scores)
    summary={}
    for group in ["pair","triple","outside","shift","all"]:
        subset=[r["rows"] for r in scores if group=="all" or r["group"]==group]
        summary[group]={}
        for arm in lock["arms"]:
            outcomes=Counter(row[arm]["status"] for row in subset)
            summary[group][arm]=dict(outcomes,median_ms=median(row[arm]["ns"] for row in subset)/1e6)
        print(group,[(a,v.get("exact",0),v.get("wrong",0),round(v["median_ms"],2))for a,v in summary[group].items()])
    seal(OUT/"summary.json",dict(roots=roots,archive=old_scores,summary=summary))


if __name__=="__main__":
    cmd=sys.argv[1]
    if cmd=="freeze":freeze()
    else:
        lock=read(OUT/"before.json")
        require(lock["sources"]==sources() and lock['learner']==sha(OUT/"language.json"),"Changed build")
        if cmd=="grade":grade(lock)
        else:run(int(cmd),lock)
