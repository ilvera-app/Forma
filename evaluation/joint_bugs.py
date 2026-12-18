"""Public buggy programs + published JSON examples. One sealed patch per arm per program."""
from discovery.joint_core import *
from discovery.joint_repair import evaluate_tasks,make,run,patch
from forma.paths import sha
from concurrent.futures import ProcessPoolExecutor
import json,secrets,sys,random,warnings
R=D/"bugs"
F=P/"bugs"
B=P/"data"
ARMS=["scratch","cold","frozen","ordered","flat","joint"]
def files():
    return {f:sha(HOME/f)for f in ["discovery/joint_core.py","discovery/joint_repair.py","discovery/joint_python.py","evaluation/joint_bugs.py","state/joint-v1/model4.json"]}
def design():
    path=R/"protocol.json"
    if not path.exists():
        seed=secrets.randbits(51)
        jobs=[]
        for f in sorted((B/"json_testcases").glob("*.json")):
            name=f.stem
            src=(B/"python_programs"/(name+".py")).read_text("utf8")
            fn=make(src)
            examples={}
            for line in f.read_bytes().splitlines():
                if not line.strip():continue
                pair=json.loads(line)
                examples.setdefault(key(pair[0]),pair)
            items=sorted(examples.values(),key=lambda p:key([seed,p[0]]))
            # The owner supplies one observed failure when available, then fills half the
            # task's examples in random order. No hidden outcomes are supplied.
            bad=next((i for i,pair in enumerate(items)if not run(fn,pair)[0]),0)
            items.insert(0,items.pop(bad))
            n=max(1,len(items)//2)
            pub=F/"public"/(name+".json")
            priv=F/"private"/(name+".json")
            seal(pub,dict(source=src,examples=items[:n]))
            seal(priv,items[n:])
            jobs.append(dict(name=name,public=sha(pub),hidden=sha(priv),json=sha(f)))
        random.Random(seed).shuffle(jobs)
        seal(path,dict(revision="4257f44b0ff1181dedaedee6a447e133219fcebf",jobs=jobs,seed=seed,files=files(),
             budget=128,arms=ARMS,gate="one selected patch must pass every visible and hidden check including at least one independently failing hidden baseline; all 31 count"))
    p=read(path)
    require(p["files"]==files(),"changed")
    return p

def predict(arm):
    p=read(R/"protocol.json")
    require(files()==p["files"],"version")
    before=read(P/"model4.json")
    require(key(before)==read(D/"training.json")["log"][-1]["hash"],"checkpoint")
    parent=key(p)
    hashes=[]
    for i,job in enumerate(p["jobs"]):
        name=job["name"]
        pub=F/"public"/(name+".json")
        require(sha(pub)==job["public"],"public")
        data=read(pub)
        if i and arm in ["ordered","flat","joint"]:
            last=read(F/arm/f"{i-1}.json")
            require(key(last)==parent,"journal")
            core=Core(last["after"])
        else:core=Core(None if arm=="scratch" else before["state"])
        out=evaluate_tasks(core,data["source"],data["examples"],budget=p["budget"],
                           active=arm!="ordered",compose=arm!="flat",learn=arm!="frozen")
        f=F/arm/f"{i}.json"
        seal(f,dict(parent=parent,after=core.export(),out=out))
        parent=sha(f)
        hashes.append(parent)
    seal(R/f"{arm}-lock.json",dict(protocol=key(p),outputs=hashes))
    print("locked",arm,flush=True)
def grade(p):
    rows=[]
    for arm in ARMS:
        require(read(R/f"{arm}-lock.json")==dict(protocol=key(p),outputs=[sha(F/arm/f"{i}.json")for i in range(len(p["jobs"]))]),"missing lock")
    for i,job in enumerate(p["jobs"]):
        name=job["name"]
        pub=F/"public"/(name+".json")
        priv=F/"private"/(name+".json")
        require(sha(pub)==job["public"]and sha(priv)==job["hidden"],"data")
        data=read(pub)
        src=data["source"]
        visible=data["examples"]
        hidden=read(priv)
        require(not ({key(p[0])for p in visible}&{key(p[0])for p in hidden}),"leak")
        # Give all checks a larger independent execution limit on replay.
        fn=make(src)
        broken=sum(not run(fn,p,120000)[0]for p in hidden)
        row=dict(name=name,hidden=len(hidden),visible=len(visible),broken=broken)
        for arm in ARMS:
            o=read(F/arm/f"{i}.json")["out"]
            require(o["checks"]<=p["budget"],"budget")
            edits=o["edits"]
            valid=solved=False
            if edits:
                fixed=make(patch(src,edits))
                valid=all(run(fixed,p,120000)[0]for p in visible)
                solved=valid and all(run(fixed,p,120000)[0]for p in hidden)
            row[arm]=dict(proposed=int(bool(edits)),visible=int(valid),complete=int(solved),strict=int(solved and broken>0),
                        compound=int(solved and broken>0 and len(edits)>1),probes=o["checks"],pairs=o["pairs"])
        rows.append(row)
    totals={arm:{k:sum(r[arm][k]for r in rows)for k in rows[0][arm]}for arm in ARMS}
    print(len(rows),sum(bool(r["broken"])for r in rows),totals)
    seal(R/"scores.json",dict(totals=totals,rows=rows))
if __name__=="__main__":
    warnings.simplefilter("ignore")
    if sys.argv[1]=="predict":
        with ProcessPoolExecutor(4)as pool:list(pool.map(predict,ARMS))
    else:
        p=design()
        if sys.argv[1]=="grade":grade(p)
