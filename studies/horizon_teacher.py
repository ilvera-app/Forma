"""Generate teaching experience before fitting. Outcomes come from separate measurements."""
from collections import Counter,defaultdict
import math,sys,random,time
import numpy as np
from forma import concepts as c,unified_search as u
from forma.adaptive import Adaptive,SAFE
from forma.horizon_features import *
from forma.paths import *
from .horizon_sources import ROOT,OUT

TEACH=ROOT/"teaching"
SHARDS=4
PER=1600
T=c.Term


def samples(rng,k):
    pool=[rng.randint(-18,20),0,1,2,-1,rng.randint(-250,250)]
    if k==0:return rng.choice(pool)
    if k==1:return "".join(rng.choices("abcdXYZ012- _abca",k=rng.randrange(11)))
    if k==2:return rng.choices(pool,k=rng.randrange(9))
    if k==3:return rng.choices(["abc"," B","z","a","A","12","_"],k=rng.randrange(6))
    if k==4:return bool(rng.randrange(2))
    return round(rng.uniform(-12,12),2)


def construct(rng):
    arity=rng.choices([1,2,3],weights=[5,4,1])[0]
    types=rng.choices(range(6),weights=[7,5,4,2,1,1],k=arity)
    if arity>1 and rng.random()<.45:types[1]=types[0]
    examples=[]
    for _ in range(35):
        x=[samples(rng,k)for k in types]
        if x not in examples:examples.append(x)
        if len(examples)>=14:break
    if len(examples)<6:return
    nodes=[(c.arg(i),[x[i]for x in examples])for i in range(arity)]+[(t,[t.atom]*len(examples))for t in u.CONSTANTS]
    candidates=[]
    seedlen=len(nodes)
    for _ in range(22):
        a,b=rng.choice(nodes[:arity]+nodes[seedlen:]),rng.choice(nodes)
        if rng.random()<.42:
            op=u.single(c.kind(a[1][0]))
            if not op:continue
            t=T(rng.choice(op),(a[0],))
        else:
            if rng.random()<.35:a,b=b,a
            op=u.double(c.kind(a[1][0]),c.kind(b[1][0]))
            if not op:continue
            t=T(rng.choice(op),(a[0],b[0]))
        if t.size>11 or not t.uses:continue
        out=[u.eval_term(t,x)for x in examples]
        if None in out or not c.shape(out)or len({key(y) for y in out})<2:continue
        if any(len(canonical(y))>140 for y in out):continue
        if any(all(c.same(a0,b0)for a0,b0 in zip(col,out))for z,col in nodes):continue
        nodes.append((t,out))
        candidates.append((t,out))
    if not candidates:return
    t,out=rng.choice(candidates[-5:])
    return list(zip(examples,out)),t


def generate(shard,count=PER):
    rng=random.Random(9214478+shard)
    assistant=Adaptive()
    bank=read(STATE/"common/fit.json")
    real=list(sorted(bank.items()))
    blocked={key(sorted(key([x,y])for x,y,_ in t["rows"]))for group in ("adaptive","projects")
        for t in read(ROOT/group/"tasks.json")["tasks"]}
    rows=[]
    hits=Counter()
    def observe(data,oracle,origin):
        data=list(data)
        if len(data)<3:return
        if key(sorted(key([x,y])for x,y in data))in blocked:return
        k=min(len(data)-1,rng.choice([2,2,3,4]))
        public=data[:k]
        contrast=data[k:]
        x=measure(public)
        choices,cost=assistant.derive(public,"",rng.choice([550,1050,1600]),12,0)
        features=[]
        verdict=[]
        target=label([p.name for p in oracle.parts()])if oracle else None
        for p in choices[:16]:
            if p.term is None:continue
            ok=all(c.same(u.eval_term(p.term,args),y)for args,y in contrast)
            features.append(proposal(p,len(public[0][0])))
            verdict.append(int(ok))
            if ok and target is None:target=label(p.operations)
        if target is None and not features:return
        group=key(oracle.code)if oracle else key(data)
        rows.append((x,target,features,verdict,group))
        hits[origin]+=1
        hits["candidates"]+=len(verdict)
        hits["good"]+=sum(verdict)
    for j,(sid,v)in enumerate(real):
        if j%SHARDS!=shard:continue
        try:observe(v,None,"archive")
        except SAFE:hits["skipped"]+=1
    started=time.perf_counter()
    attempts=0
    while hits["generated"]<count:
        attempts+=1
        require(attempts<count*5,"Too few valid programs")
        try:
            item=construct(rng)
            if item:observe(*item,"generated")
        except SAFE:hits["skipped"]+=1
        if attempts%300==0:print(shard,hits["generated"],round(time.perf_counter()-started,1),flush=True)
    TEACH.mkdir(parents=True,exist_ok=True)
    with (TEACH/f"part{shard}.npz").open("xb")as f:
        np.savez(f,x=np.stack([r[0]for r in rows]),
             label=np.array([r[1] or [-1]*len(OPS)for r in rows],dtype="int8"),
             features=np.array([v for r in rows for v in r[2]],dtype="float32"),
             verdict=np.array([v for r in rows for v in r[3]],dtype="int8"),
             owner=np.array([i for i,r in enumerate(rows)for _ in r[3]],dtype="int32"),
             group=np.array([int(r[4][:15],16)for r in rows],dtype="int64"))
    seal(TEACH/f"part{shard}.json",dict(source=sha(__file__),stats=hits,file=sha(TEACH/f"part{shard}.npz")))
    print(shard,hits)


def combine():
    values=defaultdict(list)
    offset=0
    for j in range(SHARDS):
        path=TEACH/f"part{j}.npz"
        manifest=read(TEACH/f"part{j}.json")
        require(manifest["source"]==sha(__file__)and manifest["file"]==sha(path),"Stale teacher")
        with np.load(path,allow_pickle=False)as data:
            for k,v in data.items():values[k].append(v+offset if k=="owner" else v)
            offset+=len(data["x"])
    out={k:np.concatenate(v)for k,v in values.items()}
    path=TEACH/"practice.npz"
    with path.open("xb")as f:np.savez(f,**out)
    stats=dict(tasks=offset,candidates=len(out["verdict"]),positive=int(out["verdict"].sum()),
               families=len(set(out["group"])),file=sha(path))
    print(stats)
    seal(OUT/"teaching.json",stats)


if __name__=="__main__":
    if sys.argv[1]=="grade":combine()
    else:generate(int(sys.argv[1]))
