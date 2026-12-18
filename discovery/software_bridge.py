"""Learn a standalone decoder diagnostic from public calls. Enumerate state only during grading."""
from .bridge_trial import *
from .bridge import compile_python,learn
from .unified import Session,Empty
import codecs
from collections import deque
OUT=DEST/"software"
CACHE=STORE/"software"
ENC=["utf-8","utf-16-le","gb18030","shift_jis","big5","euc_jp"]
METHODS=["reuse","diagram","wide","table"]

class Dense(Session):
    def lookup(self,w):
        return ["local",list(range(8)),[self.ask(w,x)for x in range(256)]]
    def ask(self,w,x):return super().ask(w,x&255)

def baseline(observe,seed):
    engine=Dense(observe,1104,seed,"table")
    m=engine.train()
    from .unified import run
    errors=sum(run(m,w,x)!=y for w,c in engine.log.items()for x,y in c.items())
    varied=len({v for c in engine.log.values()for v in c.values()})>1
    rng=random.Random(seed+87713)
    misses=0
    engine.budget=1200
    while engine.n<1200:
        w=tuple(rng.choices(range(4),k=rng.randint(0,20)))
        x=rng.randrange(4096)&255
        if x not in engine.log.get(w,{}):misses+=run(m,w,x)!=engine.ask(w,x)
    return dict(model=m,release=varied and not misses and not errors,errors=errors,misses=misses)

def protocol():
    f=OUT/"trial.json"
    files={s:sha(HOME/"discovery"/(s+".py"))for s in ["unified","bridge","software_bridge","reason","temporal","transfer_rules"]}
    if not f.exists():
        seal(f,dict(seeds=[secrets.randbits(48)for _ in range(16)],methods=METHODS,files=files,runtime=sys.version,
          benchmark="emit a standalone replacement-character diagnostic for every next byte after any history over four bytes"))
    p=read(f)
    require(p["files"]==files and p["runtime"]==sys.version,"changed study")
    return p

def alphabet(seed):
    r=random.Random(seed)
    data=[r.randrange(48,58),r.randrange(0x80,0xa0),r.randrange(0xa0,0xe0),r.randrange(0xe0,0xf5)]
    r.shuffle(data)
    return data

def source(model):
    return compile_python(model).replace("def predict(actions, flags):","def predict(actions, byte):\n    flags = byte")

def episode(i):
    p=protocol()
    for k,name in enumerate(ENC):
        file=CACHE/name/f"{i:02}.bin"
        if file.exists():continue
        factory=codecs.getincrementaldecoder(name)
        data=alphabet(p["seeds"][i]+k)
        result={}
        for arm in METHODS:
            calls=[]
            def oracle(w,flag):
                x=flag&255
                decoder=factory("replace")
                decoder.decode(bytes(data[a]for a in w))
                value=int("\ufffd"in decoder.decode(bytes([x])))
                calls.append((w,x,value))
                return value
            seed=37411+i
            answer=baseline(oracle,seed)if arm=="table"else learn(oracle,seed,arm)
            require(len(calls)==1200,"budget")
            result[arm]=dict(model=answer["model"],program=source(answer["model"]),release=answer["release"],
                 misses=answer["misses"],errors=answer["errors"],calls=calls)
        atomic(file,zlib.compress(canonical(dict(result=result,data=data,trial=sha(OUT/"trial.json"))),1))

def check(factory,data,record):
    # Compare emitted code against the real public API for every reachable
    # (decoder state, generated state) and every terminal byte.
    model=record["model"]
    code=record["program"]
    require(code==source(model),"unexpected program")
    env={"__builtins__":dict(sum=sum,enumerate=enumerate)}
    exec(compile(code,"<locally generated predicate>","exec"),env)
    fn=env["predict"]
    q=deque([((),0)])
    seen=set()
    while q:
        w,i=q.popleft()
        d=factory("replace")
        prefix=bytes(data[a]for a in w)
        d.decode(prefix)
        pair=(d.getstate(),i)
        if pair in seen:continue
        seen.add(pair)
        require(len(seen)<10000,"state bound exceeded")
        for b in range(256):
            ref=factory("replace")
            ref.decode(prefix)
            want=int("\ufffd" in ref.decode(bytes([b])))
            if fn(w,b)!=want:return [w,b,want]
        for a,t in enumerate(model["edges"][i]):q.append((w+(a,),t))
    return None

def grade():
    pin=protocol()
    files={f"{kind}/{i:02}.bin":sha(CACHE/kind/f"{i:02}.bin")for kind in ENC for i in range(len(pin["seeds"]))}
    seal(OUT/"lock.json",files)
    totals=defaultdict(Counter)
    ledger=[]
    for path,h in files.items():
        name,base=path.split("/")
        i=int(base[:2])
        r=load(CACHE/path)
        require(sha(CACHE/path)==h and r["trial"]==sha(OUT/"trial.json"),"changed record")
        factory=codecs.getincrementaldecoder(name)
        for arm,record in r["result"].items():
            witness=check(factory,r["data"],record)
            release=record["release"]
            c=Counter(n=1,exact=int(witness is None),correct=int(release and witness is None),
                wrong=int(release and witness is not None),held=int(not release),
                distinct=len({(tuple(w),x)for w,x,v in record["calls"]}))
            totals[arm].update(c)
            totals[name+"/"+arm].update(c)
            ledger.append(dict(name=name,i=i,method=arm,stats=c,witness=witness,data=r["data"]))
    seal(OUT/"scores.json",dict(totals=totals,ledger=ledger,lock=sha(OUT/"lock.json")))
    for name in [""]+ENC:
        print(name,[(a,t["correct"],t["wrong"],t["exact"])for a in METHODS for t in [totals[(name+"/"if name else "")+a]]])

if __name__=="__main__":
    protocol()
    if sys.argv[1]=="run":
        with ProcessPoolExecutor(6)as pool:list(pool.map(episode,range(16)))
    grade()
