"""Independent implementation check on the local Python codec runtime."""
from .sequence_mind import SequenceMind
from .streams import compare,compile_graph
from .temporal import simulate
from .time_trial import DEST,BANK,HOME,read,sha,seal,require,optimal
from collections import Counter,defaultdict
import random,codecs,secrets,sys
from concurrent.futures import ProcessPoolExecutor

FOLDER=DEST/"software"
ENC=["utf-8","utf-16-le","gb18030","shift_jis","big5","euc_jp"]
def protocol():
    f=FOLDER/"protocol.json"
    files={s:sha(HOME/"discovery"/(s+".py"))for s in ["codec_trial","streams","time_trial","sequence_mind","temporal","concepts","relation_trial","fast","reverse_compile"]}
    if not f.exists():seal(f,dict(files=files,runtime=sys.version,seeds=[secrets.randbits(48)for _ in range(24)],
       encodings=ENC,query_cap=1200,sensor="number of characters emitted by the final byte; replacement enabled"))
    p=read(f)
    require(p["files"]==files and p["runtime"]==sys.version,"changed runtime")
    return p

def inputs(name,seed):
    rng=random.Random(seed)
    # Mix ASCII, a digit, and two upper-half bytes. Different ordering every task.
    data=[rng.randrange(48,58),rng.randrange(65,91),rng.randrange(128,192),rng.randrange(192,256)]
    rng.shuffle(data)
    return [bytes([v])for v in data]

def evaluate(i):
    seed=protocol()["seeds"][i]
    results=[]
    for arm in ["cold","online"]:
        mind=SequenceMind()
        for name in ENC:
            data=inputs(name,seed+ENC.index(name))
            factory=codecs.getincrementaldecoder(name)
            calls=[]
            def real(w):
                decoder=factory("replace")
                n=0
                for a in w:n=len(decoder.decode(data[a]))
                calls.append((w,n))
                return n
            r=mind.learn(real,seed=i,transfer=arm=="online")
            require(len(calls)==1200 and len({w for w,_ in calls})==1200,"probe count")
            rng=random.Random(seed+1)
            for _ in range(64):
                w=tuple(rng.choices(range(4),k=rng.randrange(1024)))
                require(mind.predict(w)==simulate(mind.machine,w),"shortcut discrepancy")
            results.append(dict(name=name,arm=arm,model=r["model"],calls=calls,
                         plans=[mind.plan(t)for t in [(0,1),(0,2),(0,0,1,1)]]))
    seal(BANK/"software"/f"{i:02}.json",dict(pin=sha(FOLDER/"protocol.json"),rows=results))

def oracle(name,data):
    factory=codecs.getincrementaldecoder(name)
    def step(q,a):
        d=factory("replace")
        d.setstate(q[0])
        value=d.decode(data[a])
        return (d.getstate(),len(value))
    return compile_graph((factory("replace").getstate(),0),step,lambda q:q[1])

def grade():
    pin=protocol()
    fs=[BANK/"software"/f"{i:02}.json"for i in range(len(pin["seeds"]))]
    lock=[sha(f)for f in fs]
    seal(FOLDER/"lock.json",lock)
    total=defaultdict(Counter)
    for i,f in enumerate(fs):
        d=read(f)
        require(sha(f)==lock[i]and d["pin"]==sha(FOLDER/"protocol.json"),"changed predictions")
        for r in d["rows"]:
            name=r["name"]
            g=oracle(name,inputs(name,pin["seeds"][i]+ENC.index(name)))
            require(all(simulate(g,w)==v for w,v in r["calls"]),"inconsistent grader")
            c=Counter(n=1,exact=int(compare(g,r["model"])is None),states=len(g["edges"]))
            for t,path in zip([(0,1),(0,2),(0,0,1,1)],r["plans"],strict=True):
                n=optimal(g,t)
                if n is None:
                    c["impossible"]+=1
                    c["false_plan"]+=int(path is not None)
                    continue
                c["possible"]+=1
                if path is None:continue
                k=0
                for j in range(len(path)):
                    if k<len(t) and simulate(g,path[:j+1])==t[k]:k+=1
                c["optimal"]+=int(k==len(t)and n==len(path))
            total[r["arm"]].update(c)
            total[r["arm"]+"/"+name].update(c)
    seal(FOLDER/"results.json",dict(totals=total,lock=sha(FOLDER/"lock.json")))
    print(total["cold"],total["online"])
    for name in ENC:print(name,total["online/"+name])
if __name__=="__main__":
    protocol()
    if sys.argv[1]=="run":
        with ProcessPoolExecutor(5)as pool:list(pool.map(evaluate,range(24)))
    grade()
