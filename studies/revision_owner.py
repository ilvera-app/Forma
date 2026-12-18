"""Anonymous owner for cold-start and private reciprocal evaluations."""
from collections import Counter
import json,sys,subprocess,zlib,time,random
from itertools import product
from importlib.metadata import version
from forma import dynamics as d
from forma.paths import *
from .coupling_owner import challenges

BASE=HOME/"results/intuition"
ROOT=BASE/"revision"
GROUPS=("renamed","edited","double","novel")
ARMS=dict(mixed=("guard","memory","edit"))
TOTAL=dict(mixed=64)
from . import latent_owner

def sources():
    files=["studies/REVISION_INTUITION.md","forma/local_revision.py","forma/analogical.py","results/intuition/transfer.json","studies/latent_owner.py","studies/INTUITION.md","forma/checked_pair.py","forma/certified.py","studies/revision_owner.py","studies/revision_worker.py",
           "studies/coupling_owner.py","studies/train_intuition.py","studies/train_sizes.py"]
    files+=["forma/"+a+".py" for a in ("intuition","quick_pair","quick_reason","latent","aliases",
           "reciprocal","hidden_signal","factored_memory","dynamics","paths","coordinates","relational")]
    files+=["results/intuition/"+a+".json" for a in ("student","shuffled","shape","shape_shuffle")]
    return dict({f:sha(HOME/f) for f in files},solver=version("python-sat"))


def device(group,i):
    rng=random.Random(49283123+i)
    if i<48:
        m=latent_owner.device(4*((i*17%48)//2)+2+i%2)
        a=rng.sample(range(3),3)
        if a==[0,1,2]:a.reverse()
        y=rng.sample(range(4),4)
        rows=[list(r) for r in m.transitions]
        if i>=16:
            q=max(m.access,key=lambda v:len(m.access[v]))
            j=rng.randrange(3)
            rows[q][j]=rng.choice([v for v in m.access if m.output[v]!=m.output[rows[q][j]]])
            if i>=32:
                q2=max([v for v in m.access if v!=q],key=lambda v:len(m.access[v]))
                a2=rng.randrange(3)
                rows[q2][a2]=rng.choice([v for v in m.access if m.output[v]!=m.output[rows[q2][a2]]])
        return d.Dynamics(tuple(y[t] for t in m.output),tuple(tuple(row[j] for j in a) for row in rows))
    g=i%6

    def table(n):
        def column():
            if rng.random()<.72:return rng.sample(range(n),n)
            return rng.choices(range(n),k=n)
        return list(zip(*(column() for _ in range(3))))
    if g==5:
        n=rng.randint(19,34)
        display=[i%4 for i in range(n)]
        rng.shuffle(display)
        return d.Dynamics(tuple(display),tuple(table(n)))
    def side(n):
        bit=[q%2 for q in range(n)]
        rng.shuffle(bit)
        hidden=bit.copy()
        for j in rng.sample(range(n),rng.randint(1,2)):hidden[j]^=1
        normal,extra=table(n),table(n)
        switch=set(rng.sample(range(3),rng.randint(1,3)))
        modified=[tuple(extra[q][a] if a in switch else row[a] for a in range(3)) for q,row in enumerate(normal)]
        return bit,hidden,(normal,modified)
    a,b=rng.randint(4 if group=="mixed" else 5,7),rng.randint(4 if group=="mixed" else 5,7)
    x,hx,left=side(a)
    y,hy,right=side(b)
    display=rng.sample(range(4),4)
    output=[]
    edges=[]
    for u,v in product(range(a),range(b)):
        l=hy[v] if g==4 else (y[v] if g==2 else 0)
        r=hx[u] if g in (3,4) else (x[u] if g in (1,2) else 0)
        output.append(display[x[u]+2*y[v]])
        edges.append(tuple(left[l][u][j]*b+right[r][v][j] for j in range(3)))
    return d.Dynamics(tuple(output),tuple(edges))


def freeze():
    before=read(BASE/"student.json")
    seen=set(before["prefixes"]) | set(read(BASE/"before.json")["devices"])
    cases=[]
    for group,n in TOTAL.items():
        for i in range(n):
            m=device(group,i)
            signature=key([m.forecast(x) for k in range(5) for x in product(range(3),repeat=k)])
            require(i<48 or signature not in seen,"Duplicate device prefix")
            seen.add(signature)
            cases.append(signature)
    seal(ROOT/"before.json",dict(sources=sources(),devices=cases,arms=ARMS))


def collect(group,i,proc):
    m=device(group,i)
    rng=random.Random(i+(846547 if group=="mixed" else 307146))
    preference=rng.randrange(4)
    seed=rng.randrange(2**32)
    rows={}
    def send(obj):
        proc.stdin.write(canonical(obj)+b"\n")
        proc.stdin.flush()
    order=list(ARMS[group])
    rng.shuffle(order)
    for arm in order:
        start=time.perf_counter_ns()
        send(dict(source=key([seed,preference]),preference=preference,seed=seed,mode=arm))
        data=[]
        cost=0
        while True:
            msg=json.loads(proc.stdout.readline())
            if "frozen" in msg:
                k=msg["frozen"]
                require(k["records"]==data and k["steps"]==cost and k["added"]==len(data),"Ledger mismatch")
                rows[arm]=dict(packet=k,wall=msg["wall"],cpu=msg["cpu"],elapsed=time.perf_counter_ns()-start)
                break
            x=d.word(msg["query"],3)
            cost+=len(x)
            require(cost<=2000 and len(data)<384,"Exceeded allowance")
            value=m.forecast(x)
            data.append([list(x),value])
            send(value)
    p=ROOT/group/f"{i:02}.z"
    raw=zlib.compress(canonical(rows))
    with p.open("xb") as f:f.write(raw)
    return sha(p)


def tasks(group,i,m):
    for j in range(1000):
        try:return challenges((623333 if group=="mixed" else 615422)+i+1000*j,m),j
        except ValueError as ex:
            if str(ex)!="No nontrivial goal":raise
    raise ValueError("No feasible batch")


def grade(group,i,h):
    p=ROOT/group/f"{i:02}.z"
    require(sha(p)==h,"Changed archive")
    rows=json.loads(zlib.decompress(p.read_bytes()))
    m=device(group,i)
    used={tuple(x) for r in rows.values() for x,_ in r["packet"]["records"]}
    goals,retries=tasks(group,i,m)
    paths=d.judge_paths(3,128,excluded=used,seed=9427601+i,shortest=14,longest=32)
    require(all(x not in used and d.policy(m,[x],needs,range(3))["plan"] for x,needs in goals),"Invalid goal")
    out={}
    for arm,row in rows.items():
        k=row["packet"]
        require(k["digest"]==key({a:b for a,b in k.items() if a!="digest"}),"Changed packet")
        model=d.Dynamics.restore(k["model"]) if k["model"] else None
        require(all(m.forecast(x)==y for x,y in k["records"]),"Training mismatch")
        bad=sum(not model or model.forecast(x)!=y for x,y in k["records"])
        require(k["conflicts"]==bad,"Bad inconsistency count")
        def judge(graph,conflicts):
            result=[]
            for x,needs in goals:
                plan=d.policy(graph,[x],needs,range(3)) if graph and not conflicts else None
                if not plan or not plan["plan"]:result.append("-")
                else:result.append("+" if d.enact(m.forecast,x,plan,needs)["passed"] else "!")
            return "".join(result)
        replies=judge(model,bad)
        predictions="".join("1" if model and model.forecast(x)==m.forecast(x) else "0" for x in paths)
        stats=k.get("statistics",{})
        out[arm]=dict(passed=replies.count("+"),wrong=replies.count("!"),held=replies.count("-"),
            exact=int(bool(model and m.difference(model) is None)),hits=predictions.count("1"),
            actions=k["steps"],queries=k["added"],cpu=row["cpu"],wall=row["wall"],elapsed=row["elapsed"],
            results=replies,forecasts=predictions,choice=stats.get("decision"),pruned=stats.get("pruned",0),
            method=k.get("method"),graph=model.identity if model else None,conflicts=bad)
        if "before" in k:
            trial=k["before"]
            g=d.Dynamics.restore(trial["model"]) if trial["model"] else None
            out[arm].update(early=judge(g,trial["conflicts"]).count("+"),early_exact=int(bool(g and m.difference(g)is None)))
    return dict(rows=out,retries=retries,group=GROUPS[i//16] if group=="mixed" else "reciprocal")


def report(group):
    folder=ROOT/group
    stamps={}
    for j in range(4):
        r=read(folder/f"part{j}.json")
        require(r["sources"]==sources(),"Different experiment")
        stamps.update(r["archives"])
    seal(folder/"lock.json",dict(sources=sources(),archives=stamps))
    data=[grade(group,i,stamps[str(i)]) for i in range(TOTAL[group])]
    seal(folder/"scores.json",data)
    report={}
    for label in ("all",*(GROUPS if group=="mixed" else ())):
        subset=[item["rows"] for item in data if label=="all" or item["group"]==label]
        report[label]={}
        for name in ARMS[group]:
            totals=Counter()
            for item in subset:
                totals.update({k:v for k,v in item[name].items() if type(v)==int})
            report[label][name]=dict(totals)
        print(label,[(a,q["passed"],q["exact"],q["wrong"],round(q["wall"]/1e9,2))for a,q in report[label].items()])
    seal(folder/"summary.json",report)


if __name__=="__main__":
    if sys.argv[1]=="freeze":freeze()
    else:
        require(read(ROOT/"before.json")["sources"]==sources(),"Different build")
        name,cmd=sys.argv[1:3]
        if cmd=="grade":report(name)
        else:
            j=int(cmd)
            folder=ROOT/name
            folder.mkdir(exist_ok=True,parents=True)
            stamp={}
            with subprocess.Popen([sys.executable,"-B","-m","studies.revision_worker"],
                        stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
                try:
                    loading=json.loads(proc.stdout.readline())["ready"]
                    for i in range(j,TOTAL[name],4):
                        p=folder/f"{i:02}.z"
                        stamp[str(i)]=sha(p) if p.exists() else collect(name,i,proc)
                        print(i,flush=True)
                finally:proc.stdin.close()
            require(proc.returncode==0,"Worker error")
            seal(folder/f"part{j}.json",dict(sources=sources(),archives=stamp,loading=loading))
