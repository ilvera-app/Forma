"""Can repeated changes be bound into one variable? Frozen comparisons on new tasks."""
from .time_trial import *
import itertools
from .streams import compile_graph
from .concepts import routes
OUT=DEST/"relations"
GROUPS=("independent","coupled","unrelated","no_hint")
MODES=("cold","replay","radius","learned","bound")
def prepare():
    files={s:sha(HOME/"discovery"/(s+".py"))for s in ["time_trial","temporal","streams","concepts","relation_trial"]}
    path=OUT/"trial.json"
    if not path.exists():
        seal(path,dict(seeds=[secrets.randbits(48)for _ in range(32)],groups=GROUPS,modes=MODES,files=files,
            budgets=[180,400,1200],primary="exact reconstruction in episodes without incident reports"))
    pin=read(path)
    require(pin["files"]==files,"changed protocol")
    return pin

def series(seed,group):
    r=random.Random(seed)
    for block in range(2):
        n=r.randint(8,14)
        template=r.choices(range(4),k=n)
        fields=r.sample(range(n),r.randint(2,4))
        symbols=[r.sample(range(4),4)for _ in fields]
        for j in range(4):
            w=template.copy()
            for i,f in enumerate(fields):
                w[f]=symbols[0 if group=="coupled"else i][j]
            if group=="unrelated":w=r.choices(range(4),k=n)
            pattern=tuple(w)
            def step(q,a):
                v=q+(a,)
                while v and v!=pattern[:len(v)]:v=v[1:]
                return v
            m=compile_graph((),step,lambda q:int(q==pattern))
            reported=j<2 and group!="no_hint"
            incident=[tuple(r.choices(range(4),k=r.randint(6,17)))+pattern]if reported else []
            yield m,incident

def bound(lib):
    # Anti-unify the two most recent successful paths. If the same ordered pair
    # recurs at multiple positions, test one bound variable before independent edits.
    out={}
    if len(lib.records)>=2:
        for y,w in lib.records[-1].items():
            old=lib.records[-2].get(y,())
            if len(old)!=len(w):continue
            groups={}
            for j,(a,b)in enumerate(zip(old,w)):
                if a!=b:groups.setdefault((a,b),[]).append(j)
            if not 1<=len(groups)<=4:continue
            for linked in [True,False]:
                slots=list(groups.values())if linked else [[i]for g in groups.values()for i in g]
                if len(slots)>4:continue
                for assignment in itertools.product(range(4),repeat=len(slots)):
                    v=list(w)
                    for f,a in zip(slots,assignment):
                        for i in f:v[i]=a
                    out[tuple(v)]=None
    if lib.records:
        for w in lib.records[-1].values():
            for i in range(len(w)):
                for a in range(4):out[w[:i]+(a,)+w[i+1:]]=None
    return list(out)[:320]+list(lib.memory)[:16]

def run_sequence(i):
    p=prepare()
    data=[]
    for group in GROUPS:
        libs={a:Archive()for a in MODES}
        for j,(m,incident)in enumerate(series(p["seeds"][i],group)):
            for mode in MODES:
                lib=libs[mode]
                bank=bound(lib)if mode=="bound"else lib.propose(mode)
                calls=[]
                def probe(w):
                    calls.append(w)
                    return run(m,w)
                res=explore(probe,1200,i*331+j,bank,incident)
                require(len(calls)==1200 and len(set(calls))==1200,"budget")
                lib.update(res)
                data.append(dict(group=group,j=j,mode=mode,bank=bank,versions=res["versions"],calls=key(calls)))
    atomic(BANK/"relations"/f"{i:02}.bin",zlib.compress(canonical(dict(data=data,pin=sha(OUT/"trial.json"))),1))

def grade():
    pin=prepare()
    fs=[BANK/"relations"/f"{i:02}.bin"for i in range(len(pin["seeds"]))]
    lock=[sha(f)for f in fs]
    seal(OUT/"lock.json",lock)
    total=defaultdict(Counter)
    ledger=[]
    for i,f in enumerate(fs):
        r=json.loads(zlib.decompress(f.read_bytes()))
        require(sha(f)==lock[i]and r["pin"]==sha(OUT/"trial.json"),"changed predictions")
        truth={s:list(series(pin["seeds"][i],s))for s in GROUPS}
        for z in r["data"]:
            m,incident=truth[z["group"]][z["j"]]
            if incident:continue
            c=Counter(n=1)
            for b in pin["budgets"]:
                model=next(g for q,g,s in reversed(z["versions"])if q<=b)
                c[str(b)]=int(compare(m,model)is None)
            c["fixed_steps"]=int(compare(m,next(g for q,g,s in reversed(z["versions"])if s<=6000))is None)
            total[z["group"]+"/"+z["mode"]].update(c)
            ledger.append(dict(i=i,group=z["group"],mode=z["mode"],j=z["j"],stats=c))
    seal(OUT/"results.json",dict(totals=total,ledger=ledger,lock=sha(OUT/"lock.json")))
    for group in GROUPS:print(group,[(mode,list(total[group+"/"+mode].values()))for mode in MODES])
if __name__=="__main__":
    prepare()
    if sys.argv[1]=="run":
        with ProcessPoolExecutor(6)as pool:list(pool.map(run_sequence,range(32)))
    grade()
