import json,sys,subprocess,zlib,random
from collections import Counter
from forma.paths import *
from forma import dynamics as d,influence

OUT=HOME/"results/relations/navigation"
def sources():
    return {f:sha(HOME/f) for f in ("forma/agency.py","forma/influence.py","forma/navigation.py",
        "forma/dynamics.py","studies/NAVIGATION.md","studies/navigation_worker.py",__file__)}

def device(i):
    r=random.Random(670031+i)
    edges=[]
    for a in range(3):
        col=[0]*256
        for j in range(8):
            b=r.randint(2+i//12,4+i//12)
            support=r.sample(range(8),b)
            code=r.getrandbits(1<<b)
            for x in range(256):
                idx=sum(((x>>v)&1)<<pos for pos,v in enumerate(support))
                col[x]|=((code>>idx)&1)<<j
        edges.append(col)
    return d.Dynamics(tuple(range(256)),tuple(zip(*edges)))


def acquire(i,proc):
    m=device(i)
    rows={}
    for mode in ("walk","nearest","active"):
        proc.stdin.write(canonical(dict(budget=240,mode=mode,seed=527973+i))+b"\n")
        proc.stdin.flush()
        x=0
        log=[]
        while True:
            a=json.loads(proc.stdout.readline())
            if isinstance(a,dict):
                require(len(log)==240 and log==a["events"],"Action mismatch")
                rows[mode]=a
                break
            require(type(a)==int and 0<=a<=3 and len(log)<240,"Illegal action")
            y=0 if a==3 else m.transitions[x][a]
            proc.stdin.write(canonical(y)+b"\n")
            proc.stdin.flush()
            log.append([x,a,y])
            x=y
    p=OUT/f"{i:02}.z"
    with p.open("xb") as f:f.write(zlib.compress(canonical(rows)))
    return sha(p)


def grade(i,h):
    p=OUT/f"{i:02}.z"
    require(sha(p)==h,"Changed archive")
    rows=json.loads(zlib.decompress(p.read_bytes()))
    m=device(i)
    rng=random.Random(i+137732)
    goals=[]
    starts=list(m.access)
    rng.shuffle(starts)
    for x in starts:
        reachable={x:0}
        for depth in range(1,6):
            for q in list(reachable):
                for nxt in m.transitions[q]:reachable.setdefault(nxt,depth)
        labels={}
        mask=sum(1<<j for j in rng.sample(range(8),6))
        for q,t in reachable.items():labels.setdefault(q&mask,t)
        possible=[v for v,t in labels.items() if t>=3]
        if possible:goals.append((x,mask,rng.choice(possible)))
        if len(goals)==8:break
    require(len(goals)==8,"Insufficient goals")
    used={(x,a) for k in rows.values() for x,a,y in k["events"]}
    hold=[(x,a) for x in m.access for a in range(3) if (x,a) not in used]
    result={}
    for arm,k in rows.items():
        pred=d.Dynamics(tuple(range(256)),tuple(zip(*(f["predictions"] for f in k["fields"]))))
        seen={(x,a) for x,a,y in k["events"] if a!=3}
        correct=offered=novel=transfer=faithful=0
        for x,mask,value in goals:
            path=influence.plan(pred,x,mask,value)
            if not path:continue
            offered+=1
            q=x
            unseen=False
            same=True
            for a,y in path["steps"]:
                unseen|=(q,a) not in seen
                q=m.transitions[q][a]
                same&=q==y
            ok=q&mask==value
            correct+=int(ok)
            faithful+=int(same and ok)
            novel+=int(unseen)
            transfer+=int(unseen and ok)
        result[arm]=dict(correct=correct,faithful=faithful,wrong=offered-correct,held=8-offered,
          exact=int(all(pred.transitions[x]==m.transitions[x] for x in m.access)),
          hits=sum(m.transitions[x][a]==pred.transitions[x][a] for x,a in hold),opportunities=len(hold),
          unique=len(seen),novel=novel,transfer=transfer,subgoals=sum(len(r[2])>1 for r in k["goals"]))
    return dict(rows=result,goals=goals,reachable=len(starts))

def report():
    stamps={}
    for j in range(4):
        r=read(OUT/f"part{j}.json")
        require(r["sources"]==sources(),"Different experiment")
        stamps.update(r["archives"])
    seal(OUT/"lock.json",dict(sources=sources(),archives=stamps))
    data=[grade(i,stamps[str(i)]) for i in range(36)]
    seal(OUT/"scores.json",data)
    report={}
    for group,subset in [("all",data),("low",data[:12]),("mixed",data[12:24]),("high",data[24:])]:
        report[group]={}
        for arm in subset[0]["rows"]:
            totals=Counter()
            for item in subset:totals.update(item["rows"][arm])
            report[group][arm]=dict(totals)
        print(group,[(a,q["correct"],q["exact"],q["wrong"],q["unique"]) for a,q in report[group].items()])
    seal(OUT/"summary.json",report)

if __name__=="__main__":
    if sys.argv[1]=="grade":report()
    else:
        j=int(sys.argv[1])
        stamp={}
        OUT.mkdir(exist_ok=True,parents=True)
        with subprocess.Popen([sys.executable,"-B","-m","studies.navigation_worker"],
                             stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
            try:
                for i in range(j,36,4):
                    p=OUT/f"{i:02}.z"
                    stamp[str(i)]=sha(p) if p.exists() else acquire(i,proc)
                    print(i,flush=True)
            finally:proc.stdin.close()
        require(proc.returncode==0,"Worker error")
        seal(OUT/f"part{j}.json",dict(sources=sources(),archives=stamp))
