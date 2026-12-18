"""Execution owner. The learner gets a query interface and never imports the world generator."""
from forma.paths import *
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor
import random,sys,subprocess,secrets,zlib

DEST=HOME/"results/bridge"
STORE=STATE/"bridge"
ARMS=["reuse","structural","temporal","joint","wide","panel","novote","diagram"]
def freeze():
    from .workcells import FAMILIES
    f=DEST/"trial.json"
    files={s:sha(HOME/"discovery"/(s+".py"))for s in ["unified","bridge","workcells","bridge_trial","reason","temporal","transfer_rules"]}
    if not f.exists():
        seal(f,dict(seeds=[secrets.randbits(48)for _ in range(24)],arms=ARMS,files=files,families=FAMILIES,
             primary="exact released functions across six nonconstant ordinary families; compare controls separately",budget=1200))
    p=read(f)
    require(p["files"]==files,"changed study")
    return p

def send(pipe,x):
    pipe.write(canonical(x)+b"\n")
    pipe.flush()

def worker():
    from .bridge import learn
    src=sys.stdin.buffer
    dst=sys.stdout.buffer
    for line in src:
        seed,arm=json.loads(line)
        def ask(w,x):
            send(dst,[w,x])
            return int(src.readline())
        send(dst,learn(ask,seed,arm))

def shard(j):
    from .workcells import make,readout
    pin=freeze()
    with subprocess.Popen([sys.executable,"-B","-u","-m","discovery.bridge_trial","worker"],stdin=subprocess.PIPE,stdout=subprocess.PIPE)as p:
        for i in range(j,len(pin["seeds"]),6):
            for name in pin["families"]:
                file=STORE/name/f"{i:02}.bin"
                if file.exists():continue
                world=make(name,pin["seeds"][i])
                answers={}
                for arm in ARMS:
                    send(p.stdin,[i+191313,arm])
                    probes=[]
                    while True:
                        obj=json.loads(p.stdout.readline())
                        if isinstance(obj,dict):break
                        w,x=obj
                        require(0<=x<4096 and len(probes)<1200 and all(0<=a<4 for a in w),"illegal request")
                        v=readout(world,w,x)
                        probes.append((tuple(w),x,v))
                        send(p.stdin,v)
                    require(len(set(probes))==1200==obj["probes"],"query undercount")
                    answers[arm]=dict(packet=obj,queries=probes)
                atomic(file,zlib.compress(canonical(dict(pin=sha(DEST/"trial.json"),answers=answers)),1))
        p.stdin.close()
        require(p.wait()==0,"worker error")

def load(path):return json.loads(zlib.decompress(path.read_bytes()))

def grade():
    from .workcells import make,evaluate,compare,contract,readout
    from .bridge import plan
    pin=freeze()
    files={f"{kind}/{i:02}.bin":sha(STORE/kind/f"{i:02}.bin")for kind in pin["families"]for i in range(len(pin["seeds"]))}
    seal(DEST/"lock.json",files)
    totals=defaultdict(Counter)
    ledger=[]
    for path,h in files.items():
        name,base=path.split("/")
        i=int(base[:2])
        r=load(STORE/path)
        require(sha(STORE/path)==h and r["pin"]==sha(DEST/"trial.json"),"changed evidence")
        seed=pin["seeds"][i]
        world=make(name,seed)
        goals=[]if name in ("blind","constant")else contract(world,seed)
        for arm,a in r["answers"].items():
            pack=a["packet"]
            queries=a["queries"]
            model=pack["model"]
            require(all(readout(world,w,x)==y for w,x,y in queries),"incorrect answer")
            for w,x,bit in pack["witnesses"]:
                require(readout(world,w,x)!=readout(world,w,x^(1<<bit)),"failed influence")
            for u,v,s,x,y,z in pack["splits"]:
                require(readout(world,u+s,x)==y and readout(world,v+s,x)==z and y!=z,"failed distinction")
            witness=compare(world,evaluate(model))
            released=pack["release"]
            c=Counter(n=1,exact=int(witness is None),released=int(released),correct=int(released and witness is None),
                wrong=int(released and witness is not None),work=pack["work"],probes=pack["probes"],
                splits=len(pack["splits"]),influences=len(pack["witnesses"]),challenges=len(pack["challenges"]),
                bindings=len(pack["bindings"]),expanded=pack["diagnostics"].get("expanded",0))
            for req,best in goals:
                path0=plan(model,req)
                ok=path0 is not None and all(readout(world,path0,x)==y for x,y in req)
                c["goals"]+=1
                c["solved"]+=int(ok)
                c["issued_optimal"]+=int(released and ok and len(path0)==best)
                c["bad_plan"]+=int(released and path0 is not None and not ok)
            totals[name+"/"+arm].update(c)
            if name not in ("blind","constant"):totals[arm].update(c)
            ledger.append(dict(family=name,i=i,arm=arm,stats=c,witness=witness))
    seal(DEST/"scores.json",dict(totals=totals,ledger=ledger,lock=sha(DEST/"lock.json")))
    for name in pin["families"]+[""]:
        print(name,[(a,t["correct"],t["wrong"],t["exact"])for a in ARMS for t in [totals[(name+"/"if name else "")+a]]])

if __name__=="__main__":
    if sys.argv[1]=="worker":worker()
    else:
        freeze()
        if sys.argv[1]=="run":
            with ProcessPoolExecutor(6)as pool:list(pool.map(shard,range(6)))
        grade()
