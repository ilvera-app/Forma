"""Hold back examples until all procedures, evidence requests and decisions are sealed."""
import sys,time,zlib,subprocess,random
from collections import Counter
from forma.paths import *
from .horizon_sources import ROOT,OUT

D=OUT/"adaptive"
STORE=ROOT/"adaptive"
ARMS=("fixed","legacy","wide","adaptive")


def sources():
    files=["studies/horizon_sources.py","studies/horizon_mine.py","studies/adaptive_worker.py","studies/adaptive_owner.py",
           "state/common/memory.json","state/common/survival.npz",
           "forma/targets.py","forma/concepts.py","forma/adaptive.py","forma/unified.py","forma/unified_rank.py",
           "forma/unified_search.py","forma/unified_memory.py","forma/tryout.py","forma/lab.py"]
    return {f:sha(HOME/f) for f in files}


def split(t):
    x=[[a,b] for a,b,_ in t["rows"]]
    n=min(8,max(2,len(x)//2))
    return x[:n],x[n:]


def cases():return read(STORE/"tasks.json")["tasks"]


def freeze():
    rows=cases()
    protocol=dict(sources=sources(),tasks=key(rows),arms=ARMS,student_start=sha(HOME/"state/common/memory.json"),
            visible="first 2 to 8, floor half",count=len(rows),eligible=sum(len(t["rows"])>=3 for t in rows))
    print(protocol["count"],protocol["eligible"])
    seal(D/"before.json",protocol)


def run(j,rows):
    rng=random.Random(9381475+j)
    stamps={}
    with subprocess.Popen([sys.executable,"-B","-m","studies.adaptive_worker"],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as p:
        for i in range(j,len(rows),4):
            task=rows[i]
            public,hidden=split(task)
            if not hidden:continue
            results={}
            order=list(ARMS)
            rng.shuffle(order)
            for a in order:
                x=dict(arm=a,brief=task["name"]+" "+task["brief"],visible=public)
                p.stdin.write(canonical(x)+b"\n")
                p.stdin.flush()
                r=json.loads(p.stdout.readline())
                if r.get("code"):require(r["evidence"]==key(public),"Unreported inputs")
                results[a]=r
            stamps[str(i)]=seal(D/f"{i:04}.json",dict(public=key(public),results=results))
        p.stdin.close()
    require(p.returncode==0,"Worker error")
    seal(D/f"part{j}.json",dict(stamps=stamps,sources=sources()))
    print(j,len(stamps))


def grade(rows):
    from forma.adaptive import checked
    log={}
    for j in range(4):
        doc=read(D/f"part{j}.json")
        require(doc['sources']==sources(),"Build drift")
        log.update(doc["stamps"])
    seal(D/"lock.json",log)
    totals={a:Counter()for a in ARMS}
    scores=[]
    for i,t in enumerate(rows):
        public,hidden=split(t)
        if not hidden:continue
        f=D/f"{i:04}.json"
        require(sha(f)==log[str(i)] and not {key(x)for x,y in public}&{key(x)for x,y in hidden},"Contamination")
        answers=read(f)["results"]
        cache={}
        result={}
        for arm in ARMS:
            r=answers[arm]
            code=r.get("code")
            if code and code not in cache:cache[code]=checked(code,public+hidden)
            status=("pass" if cache[code] else "wrong") if code else "error" if "error"in r else "hold"
            result[arm]=status
            a=totals[arm]
            a[status]+=1
            a["expanded"]+=int(len(r.get("decisions",[]))>1)
            a["work"]+=r.get("search_work",0)
            a["time_ns"]+=r.get("wall",0)
            if status=="pass":a[str(r["route"])]+=1
        scores.append(dict(index=i,package=t["package"],name=t["name"],public=len(public),hidden=len(hidden),arms=result))
    seal(D/"scores.json",scores)
    seal(D/"summary.json",totals)
    print(totals)


if __name__=="__main__":
    cmd=sys.argv[1]
    if cmd=="freeze":freeze()
    else:
        lock=read(D/"before.json")
        tasks=cases()
        require(lock["sources"]==sources() and lock["tasks"]==key(tasks),"Changed study")
        if cmd=="grade":grade(tasks)
        else:run(int(cmd),tasks)
