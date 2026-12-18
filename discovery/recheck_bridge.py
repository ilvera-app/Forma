"""Fresh held-out four-byte interfaces and new encodings. No response tables supplied."""
from .software_bridge import *
from .adaptive_bridge import solve

FOLDER=OUT/"fresh"
BANK=CACHE/"fresh"
KINDS=ENC+["cp949","gbk","utf-16-be"]
ARMS2=["adaptive","separate","table","reuse"]
def pin():
    f=FOLDER/"trial.json"
    files={s:sha(HOME/"discovery"/(s+".py"))for s in ["unified","bridge","adaptive_bridge","software_bridge","recheck_bridge","reason","temporal","transfer_rules"]}
    if not f.exists():
        seal(f,dict(seeds=[secrets.randbits(48)for _ in range(16)],files=files,encodings=KINDS,
               methods=ARMS2,runtime=sys.version,primary="released code correct on every reachable product state and every next byte"))
    p=read(f)
    require(p["files"]==files and p["runtime"]==sys.version,"changed trial")
    return p

def run(i):
    p=pin()
    for k,name in enumerate(KINDS):
        f=BANK/name/f"{i:02}.bin"
        if f.exists():continue
        factory=codecs.getincrementaldecoder(name)
        data=alphabet(p["seeds"][i]+k)
        res={}
        for arm in ARMS2:
            calls=[]
            def oracle(w,flag):
                x=flag&255
                decoder=factory("replace")
                decoder.decode(bytes(data[a]for a in w))
                value=int("\ufffd"in decoder.decode(bytes([x])))
                calls.append((w,x,value))
                return value
            seed=51395+i
            if arm=="table":a=baseline(oracle,seed)
            elif arm=="reuse":a=learn(oracle,seed,arm)
            else:a=solve(oracle,seed,8,mode=arm)
            require(len(calls)==1200,"budget")
            res[arm]=dict(model=a["model"],program=source(a["model"]),release=a["release"],
                 misses=a["misses"],errors=a["errors"],calls=calls,diagnostics=a.get("diagnostics",{}))
        atomic(f,zlib.compress(canonical(dict(result=res,data=data,trial=sha(FOLDER/"trial.json"))),1))

def grade_new():
    p=pin()
    files={f"{kind}/{i:02}.bin":sha(BANK/kind/f"{i:02}.bin")for kind in KINDS for i in range(len(p["seeds"]))}
    seal(FOLDER/"lock.json",files)
    totals=defaultdict(Counter)
    ledger=[]
    seen={(r["name"],tuple(r["data"]))for r in read(OUT/"scores.json")["ledger"]}
    for path,h in files.items():
        name,base=path.split("/")
        i=int(base[:2])
        r=load(BANK/path)
        require(sha(BANK/path)==h and r["trial"]==sha(FOLDER/"trial.json"),"changed record")
        require((name,tuple(r["data"]))not in seen,"duplicate")
        seen.add((name,tuple(r["data"])))
        factory=codecs.getincrementaldecoder(name)
        for arm,record in r["result"].items():
            witness=check(factory,r["data"],record)
            release=record["release"]
            c=Counter(n=1,exact=int(witness is None),correct=int(release and witness is None),
                wrong=int(release and witness is not None),held=int(not release),
                distinct=len({(tuple(w),x)for w,x,v in record["calls"]}),
                steps=sum(1+len(w)for w,x,v in record["calls"]))
            for group in [arm,name+"/"+arm,("old/"if name in ENC else "new/")+arm]:totals[group].update(c)
            ledger.append(dict(name=name,i=i,method=arm,stats=c,witness=witness,data=r["data"]))
    seal(FOLDER/"scores.json",dict(totals=totals,ledger=ledger,lock=sha(FOLDER/"lock.json")))
    for name in ["","old","new"]+KINDS:
        print(name,[(a,t["correct"],t["wrong"],t["exact"])for a in ARMS2 for t in [totals[(name+"/"if name else "")+a]]])

if __name__=="__main__":
    pin()
    if sys.argv[1]=="run":
        with ProcessPoolExecutor(6)as pool:list(pool.map(run,range(16)))
    grade_new()
