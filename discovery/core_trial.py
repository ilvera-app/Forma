"""Sealed intervention study. A worker cannot see test transitions via its protocol."""
from forma.paths import *
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import random,sys,subprocess,secrets,zlib,base64

OUT=HOME/"results/reasoning"
CACHE=STATE/"reasoning"
MODES=["scratch","local","short","frozen","balanced","full"]
BUDGET=[12,24,48,96]
STYLES=["same","drift","replacement","heterogeneous"]
def sources():return {s:sha(HOME/"discovery"/(s+".py"))for s in ["reason","device","core_trial"]}

def freeze():
    f=OUT/"protocol.json"
    if not f.exists():
        seal(f,dict(sources=sources(),seeds=[secrets.randbits(52)for _ in range(64)],modes=MODES,
             styles=STYLES,budget=BUDGET,primary="fraction of valid goals at 24. paired by device. report shifts separately."))
    pin=read(f)
    require(pin["sources"]==sources(),"changed protocol")
    return pin

def send(f,x):
    f.write(canonical(x)+b"\n")
    f.flush()

def worker():
    from .reason import discover,reason
    src=sys.stdin.buffer
    dst=sys.stdout.buffer
    for line in src:
        past,pool,g,rng=json.loads(line)
        old=discover(sum(past,[]))
        short=discover(past[0])
        result={}
        for mode in MODES:
            def ask(a,x):
                send(dst,[mode,a,x])
                return int(src.readline())
            states=reason(short if mode=="short"else old,pool,ask,g,mode,BUDGET,rng)
            record={}
            for b,(m,paths,n,faults)in states.items():
                packed=base64.b64encode(zlib.compress(m.astype("<u2").tobytes(),1)).decode()
                record[b]=[packed,paths,n,faults]
            result[mode]=record
        send(dst,dict(result=result,prior=old,short=short))

def run_shard(j):
    from .device import task
    p=freeze()
    with subprocess.Popen([sys.executable,"-B","-u","-m","discovery.core_trial","worker"],stdin=subprocess.PIPE,stdout=subprocess.PIPE)as child:
        for i in range(j,len(p["seeds"]),6):
            for style in STYLES:
                file=CACHE/style/f"{i:03}.json"
                if file.exists():continue
                seed=p["seeds"][i]
                past,pool,g,opt,m,h,k,w=task(seed,style)
                rng=int(key(["probe",i])[:8],16)
                send(child.stdin,[past,pool,g,rng])
                calls={mode:[]for mode in MODES}
                while True:
                    message=json.loads(child.stdout.readline())
                    if isinstance(message,dict):break
                    mode,a,x=message
                    require(x in pool and 0<=a<6 and len(calls[mode])<max(BUDGET),"invalid request")
                    y=int(m[a,x])
                    calls[mode].append([a,x,y])
                    send(child.stdin,y)
                require(all(len(l)==max(BUDGET)for l in calls.values()),"budget")
                seal(file,dict(calls=calls,reply=message,inputs=key([past,pool,g]),protocol=sha(OUT/"protocol.json")))
        child.stdin.close()
        require(child.wait()==0,"worker error")

def unpack(packed):
    return np.frombuffer(zlib.decompress(base64.b64decode(packed)),dtype="<u2").reshape(6,4096)

def grade():
    from .device import task,assess
    p=freeze()
    files={f"{style}/{i:03}.json":sha(CACHE/style/f"{i:03}.json")for style in STYLES for i in range(len(p["seeds"]))}
    seal(OUT/"predictions.json",files)
    results=defaultdict(Counter)
    ledger=[]
    for name,hsh in files.items():
        style,s=name.split("/")
        i=int(s.split(".")[0])
        file=CACHE/name
        r=read(file)
        past,pool,g,opt,m,h,k,w=task(p["seeds"][i],style)
        require(sha(file)==hsh and r["protocol"]==sha(OUT/"protocol.json")and r["inputs"]==key([past,pool,g]),"shift")
        active=np.any(m!=np.arange(4096),axis=1)
        for mode in MODES:
            log=r["calls"][mode]
            require(len(set((a,x)for a,x,y in log))==max(BUDGET)and all(x in pool and x not in h and m[a,x]==y for a,x,y in log),"probes")
            for b in BUDGET:
                packed,paths,n,faults=r["reply"]["result"][mode][str(b)]
                pred=unpack(packed)
                require(faults==sum(pred[a,x]!=y for a,x,y in log[:b]),"mismatch count")
                correct=(pred[active][:,h]==m[active][:,h])
                c=Counter(worlds=1,n=correct.size,exact=int(correct.sum()),complete=int(np.array_equal(pred,m)),
                    roles=n,mismatch=int(faults>0),controls=int(np.array_equal(np.any(pred!=np.arange(4096),axis=1),active)))
                for z in assess(m,g,opt,paths):c.update(z)
                results[f"{style}/{mode}/{b}"].update(c)
                ledger.append(dict(style=style,index=i,arity=k,mode=mode,b=b,stats=c))
    seal(OUT/"results.json",dict(totals=results,ledger=ledger,lock=sha(OUT/"predictions.json")))
    for name,t in results.items():
        if name.endswith("/24"):print(name,t["solved"],t["optimal"],t["complete"])

if __name__=="__main__":
    if sys.argv[1]=="worker":worker()
    elif sys.argv[1]=="grade":grade()
    else:
        freeze()
        with ProcessPoolExecutor(6)as pool:list(pool.map(run_shard,range(6)))
        grade()
