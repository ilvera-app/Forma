"""Order-sensitive transfer from actual read/seek outcomes on local Python excerpts."""
import random,sys,subprocess,zlib,time,io
from collections import Counter
from statistics import median
from forma.paths import *
from .growth_audit import equivalent
from .growth_owner import batch
from .extension_owner import judge

OUT=HOME/"results/retention/portfolio"
ARMS=("frozen","fifo","lru","lfu","learned","all")
GROUPS=("bursts","drift","frequent","unstructured")
SEED=503076831
FILES=["forma/"+n+".py" for n in ("ordered_pair","procedure_memory","shape_program","dimension_search","latent","hidden_signal","intuition","quick_reason","reflex","paths","algebra_session","extended_algebra","revise_algebra","retention","ordered_retention","trajectory_compiler")]


def sources():
    files=FILES+["studies/portfolio_worker.py","studies/portfolio_owner.py","forma/procedure_portfolio.py","results/retention/confirmation/before.json","forma/trajectory_compiler.py","results/retention/ordered/before.json","forma/retention.py","forma/ordered_retention.py",
        "forma/paths.py","studies/growth_audit.py","studies/growth_owner.py","studies/extension_owner.py"]
    return {f:sha(HOME/f)for f in files}


def run_action(f,a):
    if a==0:f.seek(0)
    elif a==-1:f.seek(max(0,f.tell()-1))
    elif a==-2:f.readline()
    elif a<-2:f.seek(max(0,f.tell()+a))
    else:f.read(a)


def peek(f):
    x=f.read(1)
    if not x:return 4
    if x.isspace():return 0
    if x.isalpha() or x=="_":return 1
    if x.isdigit():return 2
    return 3


def compile_source(text,commands):
    f=io.StringIO(text)
    result=[]
    transitions=[]
    for q in range(len(text)+1):
        f.seek(q)
        result.append(peek(f))
        row=[]
        for a in commands:
            f.seek(q)
            run_action(f,a)
            row.append(f.tell())
        transitions.append(row)
    return dict(delta=transitions,output=result)


def observe(m,x):
    q=0
    for a in x:q=m["delta"][q][a]
    return m["output"][q]


def suite():
    rng=random.Random(SEED)
    code=[(HOME/f).read_text(encoding="utf-8")for f in FILES]
    seen={r["identity"] for s in read(HOME/"results/retention/ordered/before.json")["sessions"]for r in s["cases"]}
    seen.update(r["identity"] for s in read(HOME/"results/retention/confirmation/before.json")["sessions"]for r in s["cases"])
    streams=[]
    for group in GROUPS:
        for i in range(6):
            cases=[]
            def actions(jump):return rng.sample([1,-1,0,jump],4)
            current=actions(rng.choice([2,3,4]))
            bank=[]
            while len(bank)<14:
                proposal=actions(rng.choice([2,3,4,5,6,7]))
                if proposal not in bank+[current]:bank.append(proposal)
            for j in range(66):
                if j<6:ops=current
                elif group=="bursts":
                    ops=rng.choice(bank[:2]) if rng.random()<.6 else rng.choice(bank[2:])
                elif group=="drift":
                    start=((j-6)//15)*3
                    ops=rng.choice(bank[start:start+3])
                elif group=="frequent":
                    ops=rng.choices(bank,weights=[1/(v+1)**1.15 for v in range(len(bank))])[0]
                else:ops=rng.choice(bank)
                for attempt in range(1000):
                    n=rng.randint(9,15) if j<6 else rng.randint(10,35)
                    idx=rng.randrange(len(code))
                    pos=rng.randrange(len(code[idx])-n)
                    excerpt=code[idx][pos:pos+n]
                    if -2 in ops and "\n" not in excerpt:continue
                    m=compile_source(excerpt,ops)
                    signature=key(m)
                    if len(set(m["output"]))<4 or signature in seen:continue
                    seen.add(signature)
                    cases.append(dict(file=FILES[idx],start=pos,n=n,ops=ops,identity=signature,
                                     seed=rng.randrange(2**32)))
                    break
                else:raise ValueError("No unseen window")
            streams.append(dict(group=group,cases=cases))
    rng.shuffle(streams)
    return streams


def get(r):
    text=(HOME/r["file"]).read_text(encoding="utf-8")[r["start"]:r["start"]+r["n"]]
    m=compile_source(text,r["ops"])
    require(key(m)==r["identity"],"Changed source")
    return text,m


def collect(i,s,arm):
    result=[]
    with subprocess.Popen([sys.executable,"-B","-m","studies.portfolio_worker"],stdin=subprocess.PIPE,stdout=subprocess.PIPE)as p:
        p.stdin.write(arm.encode()+b"\n")
        p.stdin.flush()
        require(json.loads(p.stdout.readline())["ready"],"Worker setup failed")
        for r in s["cases"]:
            _,m=get(r)
            start=time.perf_counter_ns()
            response=batch(p,r["seed"])
            events=[]
            steps=0
            while "query" in response:
                x=response["query"]
                steps+=len(x)
                require(len(events)<384 and steps<=2000 and all(type(a)is int and 0<=a<4 for a in x),"Bad probe")
                value=observe(m,x)
                events.append((x,value))
                response=batch(p,value)
            result.append(dict(response["result"],wall=time.perf_counter_ns()-start,events=events))
        p.stdin.write(b"save\n")
        p.stdin.flush()
        saved=json.loads(p.stdout.readline())
        p.stdin.close()
    require(p.returncode==0,"Worker error")
    return dict(trials=result,saved=saved)


def run(b,lock):
    stamps={}
    for i in range(b,len(lock["sessions"]),4):
        order=list(ARMS)
        random.Random(SEED+139+i).shuffle(order)
        for arm in order:
            path=OUT/f"{i:02}-{arm}.z"
            if not path.exists():
                raw=zlib.compress(canonical(collect(i,lock["sessions"][i],arm)))
                with path.open("xb")as f:f.write(raw)
            stamps[path.name]=sha(path)
        print(i,flush=True)
    seal(OUT/f"part{b}.json",dict(stamps=stamps,build=key(lock)))


def grade(lock):
    stamps={}
    for b in range(4):
        ack=read(OUT/f"part{b}.json")
        require(ack["build"]==key(lock),"Changed trials")
        stamps.update(ack["stamps"])
    seal(OUT/"lock.json",stamps)
    scores=[]
    seen=set()
    for i,s in enumerate(lock["sessions"]):
        rows={}
        for arm in ARMS:
            p=OUT/f"{i:02}-{arm}.z"
            require(sha(p)==stamps[p.name],"Changed batch")
            rows[arm]=json.loads(zlib.decompress(p.read_bytes()))["trials"]
        lengths=set()
        for j,r in enumerate(s["cases"]):
            text,m=get(r)
            require(r["identity"] not in seen,"Duplicate case")
            seen.add(r["identity"])
            out={}
            for arm,trials in rows.items():
                p=trials[j]
                code=p["code"]
                require(len(p["events"])==p["probes"]<=384 and sum(len(x)for x,y in p["events"])==p["steps"]<=2000,
                         "Incorrect probe ledger")
                for x,y in p["events"]:
                    f=io.StringIO(text)
                    for a in x:run_action(f,r["ops"][a])
                    require(peek(f)==y and (not code or observe(code,x)==y),"Direct replay mismatch")
                if arm=="frozen" and j>=6:
                    require(p["entries"]==trials[5]["entries"] and p["programs"]==trials[5]["programs"],"Updated frozen bank")
                require(len(p["entries"])<=6 and (arm=="all" or p["programs"]<=3),"Memory overflow")
                status=judge(m,code)
                require(status==equivalent(m,code),"Judge disagreement")
                out[arm]=dict(status=status,**{k:p[k] for k in ("wall","ns","steps","probes","route","programs","evictions","active")})
            scores.append(dict(session=i,trial=j,group=s["group"],fresh=r["n"] not in lengths,rows=out))
            lengths.add(r["n"])
    seal(OUT/"scores.json",scores)
    summary={}
    for group in (*GROUPS,"all","novel_length","warmup"):
        pool=[r["rows"]for r in scores if ((r["trial"]<6) if group=="warmup" else
           r["trial"]>=6 and (group=="all" or group==r["group"] or (group=="novel_length" and r["fresh"])))]
        summary[group]={}
        for a in ARMS:
            c=Counter(row[a]["status"] for row in pool)
            summary[group][a]=dict(c,n=len(pool),total_s=sum(r[a]["wall"]for r in pool)/1e9,
                internal_s=sum(r[a]["ns"]for r in pool)/1e9,steps=sum(r[a]["steps"]for r in pool),
                probes=sum(r[a]["probes"]for r in pool),generated=sum(r[a]["route"] in ("generated","compiled","specialized") and
                   r[a]["status"]=="exact" for r in pool))
        print(group,[(a,v.get("exact",0),v.get("wrong",0),v["generated"],round(v["total_s"],2))for a,v in summary[group].items()])
    seal(OUT/"summary.json",summary)


if __name__=="__main__":
    cmd=sys.argv[1]
    if cmd=="freeze":
        seal(OUT/"before.json",dict(sources=sources(),sessions=suite(),arms=ARMS,warmup=6,probes=384,actions=2000))
    else:
        lock=read(OUT/"before.json")
        require(lock["sources"]==sources(),"Different experiment")
        if cmd=="grade":grade(lock)
        else:run(int(cmd),lock)
