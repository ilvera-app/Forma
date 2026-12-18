"""Fixed trials for prediction under partial observability. All answers via terminal sensor."""
from forma.paths import *
from .temporal import explore
from .streams import source,KINDS,run,compare
from .concepts import Archive,compose
from collections import Counter,defaultdict,deque
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import random,secrets,sys,zlib

DEST=HOME/"results/temporal"
BANK=STATE/"temporal"
ARMS=["uniform","cold","replay","frozen","edits","radius","learned"]
BUDGET=1200
GOALS=[(1,0,1),(0,1,1,0,1),(1,1,0,0,1,0)]
def freeze():
    path=DEST/"trial.json"
    files={s:sha(HOME/"discovery"/(s+".py"))for s in ["time_trial","streams","concepts","temporal"]}
    if not path.exists():
        seal(path,dict(seeds=[secrets.randbits(48) for _ in range(24)],files=files,arms=ARMS,
            kinds=KINDS,goals=GOALS,queries=BUDGET,checkpoints=[180,400,1200],steps=6000,
            measure="Reachable product equality. Separate unseeded variant transfer from ordinary devices."))
    p=read(path)
    require(p["files"]==files,"changed sources")
    return p

def predict(i):
    p=freeze()
    for kind in KINDS:
        f=BANK/kind/f"{i:02}.bin"
        if f.exists():continue
        libs={a:Archive()for a in ARMS}
        records=[]
        for j in range(8):
            truth,observed=source(kind,p["seeds"][i],j)
            for arm in ARMS:
                lib=libs[arm]
                history=[]
                def probe(w):
                    require(len(history)<BUDGET and all(0<=a<4 for a in w),"invalid probe")
                    y=run(truth,w)
                    history.append((w,y))
                    return y
                bank=lib.propose(arm)
                answer=explore(probe,BUDGET,17039*i+j,bank,observed,arm=="uniform")
                require(history==answer.pop("log")and len(history)==BUDGET,"incomplete probes")
                if arm!="frozen"or j<2:lib.update(answer)
                paths=[compose(answer["model"],g)for g in GOALS]
                records.append(dict(j=j,arm=arm,history=key(history),steps=answer["steps"],versions=answer["versions"],
                    errors=answer["errors"],splits=answer["splits"],bank=bank,plans=paths,
                    first=next((k+1 for k,(w,y)in enumerate(history)if y!=history[0][1]),None)))
        atomic(f,zlib.compress(canonical(dict(pin=sha(DEST/"trial.json"),records=records)),1))

def optimal(g,targets):
    queue=deque([(0,tuple(targets),0)])
    seen=set()
    while queue:
        s,left,n=queue.popleft()
        if not left:return n
        if (s,left)in seen:continue
        seen.add((s,left))
        for t in g["edges"][s]:
            queue.append((t,left[1:]if g["sensors"][t]==left[0]else left,n+1))
    return None

def load(kind,i):
    return json.loads(zlib.decompress((BANK/kind/f"{i:02}.bin").read_bytes()))

def score():
    p=freeze()
    lock={f"{kind}/{i:02}.bin":sha(BANK/kind/f"{i:02}.bin")for kind in KINDS for i in range(len(p["seeds"]))}
    seal(DEST/"lock.json",lock)
    total=defaultdict(Counter)
    ledger=[]
    for file,h in lock.items():
        kind,name=file.split("/")
        i=int(name[:2])
        data=load(kind,i)
        require(sha(BANK/file)==h and data["pin"]==sha(DEST/"trial.json"),"changed record")
        tests=[source(kind,p["seeds"][i],j)for j in range(8)]
        for r in data["records"]:
            g,incident=tests[r["j"]]
            arm=r["arm"]
            versions=r["versions"]
            model=versions[-1][1]
            witness=compare(g,model)
            c=Counter(n=1,exact=int(witness is None),steps=r["steps"],states=len(model["edges"]),
                      unchallenged_error=int(witness is not None and r["errors"]==0),
                      detected32=int(0<(r["first"]or 0)<=32),detected120=int(0<(r["first"]or 0)<=120),
                      splits=len(r["splits"]),depth=max([len(z[3])for z in r["splits"]]+[0]))
            for b in [180,400]:
                v=next(m for q,m,s in reversed(versions)if q<=b)
                c[str(b)]=int(compare(g,v)is None)
            v=next(m for q,m,s in reversed(versions)if s<=6000)
            c["fixed_steps"]=int(compare(g,v)is None)
            for split in r["splits"]:
                w,a,b,s,x,y=split
                require(run(g,a)==run(g,b)and run(g,a+s)==x and run(g,b+s)==y and x!=y,"bad distinction")
            for goal,path in zip(GOALS,r["plans"],strict=True):
                n=optimal(g,goal)
                if n is None:continue
                c["goals"]+=1
                if path is None:continue
                y=0
                ix=0
                for a in path:
                    y=g["edges"][y][a]
                    if ix<len(goal)and g["sensors"][y]==goal[ix]:ix+=1
                c["solved"]+=int(ix==len(goal))
                c["optimal"]+=int(ix==len(goal)and len(path)==n)
            group=("example"if incident else "transfer")if kind in ("exception","compound")else "ordinary"
            for t in [kind+"/"+arm,group+"/"+arm,kind+"/"+group+"/"+arm]:total[t].update(c)
            ledger.append(dict(i=i,kind=kind,j=r["j"],arm=arm,group=group,stats=c,witness=witness))
    seal(DEST/"results.json",dict(totals=total,ledger=ledger,lock=sha(DEST/"lock.json")))
    for group in ["ordinary","transfer","compound/transfer"]:
        print(group,[(a,total[group+"/"+a]["180"],total[group+"/"+a]["exact"])for a in ARMS])
if __name__=="__main__":
    freeze()
    if sys.argv[1]=="run":
        with ProcessPoolExecutor(6)as pool:list(pool.map(predict,range(24)))
    score()
