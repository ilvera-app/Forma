"""A prospective maintenance test on fresh, unfiltered outputs of the first generator."""
from .recheck_bridge import *
from .unified import run as simulate
from collections import deque

ROOT=FOLDER/"maintenance"
DATA=BANK/"maintenance"
def design():
    f=ROOT/"protocol.json"
    files={**read(FOLDER/"trial.json")["files"],"regression":sha(__file__)}
    if not f.exists():
        seal(f,dict(seeds=[secrets.randbits(48)for _ in range(12)],files=files,runtime=sys.version,
           criterion="one distinguishing history plus exact emitted replacement. Control false accusations on correct previous programs."))
    p=read(f)
    require(p["files"]==files and p["runtime"]==sys.version and all(sha(HOME/"discovery"/(s+".py"))==v for s,v in files.items()),"changed code")
    return p

def contrast(before,after):
    # No access to reference decoder. Find a shortest trace where the two programs disagree.
    todo=deque([(0,0,())])
    seen=set()
    while todo:
        a,b,w=todo.popleft()
        if (a,b)in seen:continue
        seen.add((a,b))
        for x in range(256):
            old=simulate(before,w,x)
            new=simulate(after,w,x)
            if old!=new:return [w,x,new]
        for c in range(4):todo.append((before["edges"][a][c],after["edges"][b][c],w+(c,)))
    return None

def measure(factory,alphabet,w,x):
    decoder=factory("replace")
    decoder.decode(bytes(alphabet[a]for a in w))
    return int("\ufffd"in decoder.decode(bytes([x])))

def propose(i):
    seed=design()["seeds"][i]
    for k,name in enumerate(KINDS):
        f=DATA/name/f"{i:02}.bin"
        if f.exists():continue
        rng=random.Random(seed+k)
        data=rng.sample(range(256),4)if i%2 else alphabet(seed+k)
        factory=codecs.getincrementaldecoder(name)
        log=[]
        def oracle(w,flag):
            x=flag&255
            y=measure(factory,data,w,x)
            log.append((w,x,y))
            return y
        legacy=learn(oracle,i+9218,"reuse")
        require(len(log)==1200,"old budget")
        log.clear()
        new=solve(oracle,i+81277,8)
        require(len(log)==1200,"reference budget")
        old=legacy["model"]
        replacement=new["model"]
        proof=contrast(old,replacement)if new["release"]else None
        existing=next(([w,x,y]for w,x,y in log if simulate(old,w,x)!=y),None)
        random_hit=None
        for _ in range(1200):
            w=tuple(rng.choices(range(4),k=rng.randrange(21)))
            x=rng.randrange(256)
            y=measure(factory,data,w,x)
            if random_hit is None and simulate(old,w,x)!=y:random_hit=[w,x,y]
        def packet(v):return dict(model=v["model"],program=source(v["model"]),release=v["release"])
        result=dict(old=packet(legacy),new=packet(new),proof=proof,existing=existing,random=random_hit,
                    evidence=key(log),data=data,additional=bool(proof and tuple(proof)not in log),
                    trial=sha(ROOT/"protocol.json"))
        atomic(f,zlib.compress(canonical(result),1))

def grade_maintenance():
    p=design()
    files={f"{kind}/{i:02}.bin":sha(DATA/kind/f"{i:02}.bin")for kind in KINDS for i in range(len(p["seeds"]))}
    seal(ROOT/"lock.json",files)
    prior={(z["name"],tuple(z["data"]))for folder in [OUT,FOLDER,FOLDER/"shift"]for z in read(folder/"scores.json")["ledger"]}
    total=defaultdict(Counter)
    ledger=[]
    for path,h in files.items():
        name,base=path.split("/")
        i=int(base[:2])
        r=load(DATA/path)
        require(h==sha(DATA/path)and r["trial"]==sha(ROOT/"protocol.json"),"changed proposals")
        factory=codecs.getincrementaldecoder(name)
        d=r["data"]
        require((name,tuple(d))not in prior,"repeated configuration")
        prior.add((name,tuple(d)))
        defect=check(factory,d,r["old"])
        bad=check(factory,d,r["new"])
        proof=r["proof"]
        def fails(t):
            if t is None:return False
            w,x,y=t
            return simulate(r["old"]["model"],w,x)!=y==measure(factory,d,w,x)
        ok=fails(proof)
        c=Counter(n=1,defect=int(defect is not None),repro=int(ok),extra=int(ok and r["additional"]),
                  complete=int(ok and bad is None),minimal=int(ok and len(proof[0])==len(defect[0])),
                  wrong_test=int(bool(proof)and not ok),wrong_replacement=int(bool(proof)and bad is not None),
                  accused_clean=int(bool(proof)and defect is None),observed=int(fails(r["existing"])),random=int(fails(r["random"])))
        for k in ["all",name,"old_released"if r["old"]["release"]else "old_held"]:total[k].update(c)
        ledger.append(dict(path=path,stats=c,proof=proof))
    seal(ROOT/"scores.json",dict(totals=total,ledger=ledger,lock=sha(ROOT/"lock.json")))
    print(total["all"],total["old_released"],total["old_held"])
if __name__=="__main__":
    design()
    if sys.argv[1]=="run":
        with ProcessPoolExecutor(5)as pool:list(pool.map(propose,range(12)))
    grade_maintenance()
