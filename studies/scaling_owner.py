"""Anonymous procedural retrieval. Frozen before acquisition. Targets carry new readouts."""
import sys,json,time,zlib,random,subprocess
from statistics import median
from collections import Counter
from itertools import product
from forma.paths import *
from .growth_owner import batch
from .growth_audit import equivalent
from .extension_owner import judge

OUT=HOME/"results/retrieval/scaling"
ARMS=("scan","learned","frozen","arbitrary","all")
N=65536


def sources():
    files=["forma/behavior_index.py","studies/scaling_worker.py","studies/scaling_owner.py","forma/sparse_routes.py","results/retrieval/certified/tasks.z","forma/certified_index.py","results/retrieval/behavior/tasks.z",
        "forma/paths.py","studies/growth_owner.py","studies/growth_audit.py","studies/extension_owner.py"]
    return {f:sha(HOME/f)for f in files}


def generate():
    rng=random.Random(682740133)
    prior=json.loads(zlib.decompress((HOME/"results/retrieval/behavior/tasks.z").read_bytes()))
    seen={bytes(a for row in t for a in row)for t in prior["archive"]+[r["table"]for r in prior["jobs"]if "table" in r]}
    extra=json.loads(zlib.decompress((HOME/"results/retrieval/certified/tasks.z").read_bytes()))
    seen.update(bytes(a for row in t for a in row)for t in extra["archive"]+[r["table"]for r in extra["jobs"]if "table" in r])
    def new(parent=None):
        for _ in range(500):
            if parent:
                t=[list(v)for v in parent]
                t[rng.randrange(16)][rng.randrange(4)]=rng.randrange(16)
            else:
                t=[rng.choices(range(16),k=4)for _ in range(16)]
            order=[0]
            idx={0:0}
            table=[]
            for q in order:
                row=[]
                for dest in t[q]:
                    if dest not in idx:
                        idx[dest]=len(idx)
                        order.append(dest)
                    row.append(idx[dest])
                table.append(row)
            if len(table)!=16:continue
            sig=bytes(a for row in table for a in row)
            if sig not in seen:
                seen.add(sig)
                return table
        raise ValueError("Generator exhausted")
    archive=[]
    jobs=[]
    for group in ("initial","update"):
        families=[]
        for _ in range(N//32):
            parent=new()
            families.extend([new(parent)for _ in range(8)])
        entries=[("related",t)for t in families]+[("independent",new())for _ in range(N//4)]
        rng.shuffle(entries)
        for kind in ("related","independent"):
            ids=[i for i,(tag,t) in enumerate(entries)if tag==kind]
            for j in rng.sample(ids,256):
                jobs.append(dict(group=group,kind=kind,index=len(archive)+j))
        archive.extend(t for tag,t in entries)
    require(len(archive)==N,"Incorrect library size")
    for j in range(256):
        parent=rng.choice(archive)if j%2 else None
        jobs.append(dict(group="absent",kind="related" if parent else "independent",table=new(parent)))
    for i,r in enumerate(jobs):
        r.update(output=rng.choices(range(2 if i%2 else 4),k=16))
    rng.shuffle(jobs)
    # Every solver receives the same measurements, with no path names or state identities.
    refs=[list(x)for n in range(3)for x in product(range(4),repeat=n)]
    while len(refs)<24:
        x=rng.choices(range(4),k=rng.randint(3,10))
        if x not in refs:refs.append(x)
    suffix=[[]]+[list(x)for n in (1,2)for x in product(range(4),repeat=n)]
    while len(suffix)<40:
        x=rng.choices(range(4),k=rng.randint(3,6))
        if x not in suffix:suffix.append(x)
    return dict(archive=archive,prefix=refs,suffix=suffix,jobs=jobs)


def freeze():
    data=generate()
    OUT.mkdir(exist_ok=True,parents=True)
    with (OUT/"tasks.z").open("xb")as f:f.write(zlib.compress(canonical(data)))
    seal(OUT/"before.json",dict(sources=sources(),tasks=sha(OUT/"tasks.z"),arms=ARMS,n=N,
         examples=240,max_distinct=512,posting_limit=24))


def target(data,job):
    return dict(delta=job["table"] if "table" in job else data["archive"][job["index"]],output=job["output"])


def measure(m,x):
    q=0
    for a in x:q=m["delta"][q][a]
    return m["output"][q]


def run(arm,lock,data):
    tables=data["archive"][:N//2] if arm=="frozen" else data["archive"]
    with subprocess.Popen([sys.executable,"-B","-m","studies.scaling_worker"],
            stdin=subprocess.PIPE,stdout=subprocess.PIPE)as p:
        setup=batch(p,dict(archive=tables,prefix=data["prefix"],suffix=data["suffix"],mode=arm))
        rows=[]
        for job in data["jobs"]:
            m=target(data,job)
            initial=[x+z for x in data["prefix"]for z in setup["suffix"]]
            values=[measure(m,x)for x in initial]
            start=time.perf_counter_ns()
            response=batch(p,values)
            events=[]
            while "query" in response:
                x=response["query"]
                require(all(len(pth)<=36 and all(a in range(4)for a in pth)for pth in x),"Unbudgeted probe")
                y=[measure(m,pth)for pth in x]
                events.extend([p1,y1]for p1,y1 in zip(x,y))
                require(len({tuple(w)for w in initial})+len(events)<=512,"Exceeded budget")
                response=batch(p,y)
            packet=response["result"]
            require(events==packet["probes"],"Bad observation log")
            rows.append(dict(packet,wall=time.perf_counter_ns()-start))
        p.stdin.close()
    require(p.returncode==0,"Worker error")
    seal(OUT/f"{arm}.json",dict(setup=setup,rows=rows,build=key(lock)))
    print(arm,setup["build"]/1e9)


def grade(lock,data):
    seal(OUT/"lock.json",{a:sha(OUT/f"{a}.json")for a in ARMS})
    summary={}
    scores={}
    for arm in ARMS:
        doc=read(OUT/f"{arm}.json")
        require(doc["build"]==key(lock),"Modified experiment")
        summary[arm]={}
        records=[]
        for r,v in zip(data["jobs"],doc["rows"],strict=True):
            i=v["index"]
            require(i is None or 0<=i<doc["setup"]["size"],"Not in archive")
            if arm!="scan":require(v["verified"]<=v["touched"]<=v["visited"]<=24,"Overflow")
            code=dict(delta=data["archive"][i],output=v["output"]) if i is not None else None
            m=target(data,r)
            result=judge(m,code)
            require(result==equivalent(m,code),"Judge disagreement")
            require(all(measure(m,x)==y for x,y in v["probes"]),"Ledger disagreement")
            if code:
                require(all(measure(m,x+z)==measure(code,x+z) for x in data["prefix"]for z in doc["setup"]["suffix"]),
                        "Training disagreement")
            records.append(dict(group=r["group"],kind=r["kind"],status=result,found=i is not None and i==r.get("index"),
                touched=v["touched"],ns=v["ns"],wall=v["wall"],tried=v["verified"],probes=v["observations"]))
        scores[arm]=records
        for g in ("all","available","initial","update","absent","related","independent"):
            rows=[r for r in records if g=="all" or g==r["group"] or (r["group"]!="absent" and g in ("available",r["kind"]))]
            counts=Counter(r["status"]for r in rows)
            summary[arm][g]=dict(counts,n=len(rows),right_id=sum(r["found"] for r in rows),
               mean_probes=sum(r["probes"]for r in rows)/len(rows),mean_touched=sum(r["touched"]for r in rows)/len(rows),max_touched=max(r["touched"]for r in rows),
               median_us=median(r["ns"]for r in rows)/1e3,total_s=sum(r["ns"]for r in rows)/1e9,
               wall_s=sum(r["wall"]for r in rows)/1e9,build_s=doc["setup"]["build"]/1e9)
        print(arm,summary[arm]["available"],summary[arm]["absent"].get("wrong",0))
    seal(OUT/"scores.json",scores)
    seal(OUT/"summary.json",summary)


if __name__=="__main__":
    cmd=sys.argv[1]
    if cmd=="freeze":freeze()
    else:
        lock=read(OUT/"before.json")
        require(lock["sources"]==sources() and lock["tasks"]==sha(OUT/"tasks.z"),"Different build")
        data=json.loads(zlib.decompress((OUT/"tasks.z").read_bytes()))
        if cmd=="grade":grade(lock,data)
        else:run(ARMS[int(cmd)],lock,data)
