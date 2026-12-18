"""Fresh relation tasks with separate learner and withheld project-derived graphs."""
import ast,sys,json,subprocess,random
from collections import Counter
from forma import dimension_search as search
from forma.paths import *
from . import relation_data as env
from .dimension_owner import measure,testset

BASE=HOME/"results/procedures"
OUT=BASE/"challenge"
MODES=("initial","random","active")

def sources():
    files=["studies/CHALLENGE.md","studies/challenge_owner.py","studies/challenge_worker.py",
        "forma/procedures.py","forma/procedure_memory.py","forma/dimension_search.py",
        "forma/gap_search.py","studies/relation_data.py","studies/dimension_owner.py","results/procedures/skills.json"]
    return {f:sha(HOME/f) for f in files}


def projects():
    files=sorted((HOME/"forma").glob("*.py"))
    names={f.stem for f in files}
    graph={v:set() for v in names}
    for path in files:
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8-sig"))):
            if isinstance(node,ast.ImportFrom):
                found=[]
                if node.level==1:
                    found=[node.module.split(".")[0]] if node.module else [a.name for a in node.names]
                elif node.module=="forma":found=[a.name for a in node.names]
                elif (node.module or "").startswith("forma."):found=[node.module.split(".")[1]]
                graph[path.stem].update(v for v in found if v in names and v!=path.stem)
    roots=sorted(names,key=lambda q:(-len(graph[q]),q))[:12]
    result=[]
    for root in roots:
        queue=[root]
        for x in queue:
            for y in sorted(graph[x]):
                if y not in queue:queue.append(y)
            if len(queue)>=24:break
        for x in sorted(names):
            if x not in queue and set(queue)&graph[x]:queue.append(x)
            if len(queue)>=24:break
        nodes=queue[:24]
        require(len(nodes)==24,"Too few modules")
        edges={(i,j)for i,x in enumerate(nodes)for j,y in enumerate(nodes)if y in graph[x]}
        result.append(dict(root=root,nodes=nodes,input=env.encode(edges,24)))
    return result


def freeze():
    rng=random.Random(437921)
    existing={t["signature"] for f in (BASE,BASE/"dimensions")for t in read(f/"before.json")["tasks"]}
    existing.update(v["signature"] for v in read(BASE/"skills.json")["examples"])
    tasks=[]
    for label in ("three","four","fork","nested"):
        for j in range(20):
            while True:
                spec=[label,rng.choices(range(18),k=3 if label=="three" else 4) if label in ("three","four") else
                    [rng.choices(range(18),k=2),rng.choices(range(18),k=1 if label=="fork" else 2),rng.randrange(4)]]
                sig=key([[measure(spec,n,x)for x in env.inputs(n,24,51166+n)] for n in (5,7)])
                if sig not in existing:break
            existing.add(sig)
            tasks.append(dict(spec=spec,signature=sig))
    rng.shuffle(tasks)
    seal(OUT/"before.json",dict(tasks=tasks,sources=sources(),projects=projects()))


def collect(i,t,proc):
    x=env.inputs(7,24,947281+i)
    pairs=[[v,measure(t["spec"],7,v)]for v in x]
    rows={}
    def send(data):
        proc.stdin.write(canonical(data)+b"\n")
        proc.stdin.flush()
    for arm in random.Random(9711+i).sample(MODES,len(MODES)):
        send(dict(pairs=pairs,mode=arm,seed=315901+i))
        asked=[]
        while True:
            msg=json.loads(proc.stdout.readline())
            if "query" not in msg:
                require(msg.get("questions",[])==asked and len(asked)==(0 if arm=="initial" else 6),"Lost questions")
                rows[arm]=msg
                break
            v=msg["query"]
            require(len(asked)<6 and type(v)is int and 0<=v<1<<121 and v not in [w for w,y in asked],"Bad query")
            value=measure(t["spec"],11,v)
            asked.append([v,value])
            send(value)
    require(rows["initial"]["program"]==rows["active"]["first"]==rows["random"]["first"],"Unequal starting points")
    return seal(OUT/f"{i:02}.json",dict(rows=rows,demonstrations=pairs))


def grade(i,t,h,projects):
    path=OUT/f"{i:02}.json"
    require(sha(path)==h,"Changed capture")
    doc=read(path)
    batches=[(n,testset(i+901,n)) for n in (8,13,16)]
    batches.append((24,[item["input"]for item in projects]))
    tests=[(n,xs,[measure(t["spec"],n,x)for x in xs])for n,xs in batches]
    out={}
    for arm,r in doc["rows"].items():
        code=r["program"]
        hits=real=0
        if code:
            for n,pairs in ((7,doc["demonstrations"]),(11,r.get("questions",[]))):
                if pairs:require(search.execute(code,n,[x for x,y in pairs])==[y for x,y in pairs],"Unsupported answer")
            for n,xs,labels in tests:
                pred=search.execute(code,n,xs)
                if pred is None:continue
                matched=sum(u==v for u,v in zip(pred,labels))
                if n==24:real=matched
                else:hits+=matched
        out[arm]=dict(solved=int(hits+real==72),wrong=int(bool(code) and hits+real!=72),held=int(not code),
                synthetic=int(hits==60),project=int(real==12),hits=hits,real=real,refuted=int(r.get("refuted",False)),
                tried=r["tried"],elapsed=r["elapsed"])
    return dict(group=t["spec"][0],rows=out)


def main(cmd):
    if cmd=="freeze":return freeze()
    protocol=read(OUT/"before.json")
    require(protocol["sources"]==sources(),"Different experiment")
    if cmd=="grade":
        stamps={}
        for i in range(4):stamps.update(read(OUT/f"part{i}.json"))
        seal(OUT/"lock.json",dict(sources=sources(),archives=stamps))
        data=[grade(i,t,stamps[str(i)],protocol["projects"])for i,t in enumerate(protocol["tasks"])]
        seal(OUT/"scores.json",data)
        summary={}
        for label in ("all","three","four","fork","nested"):
            summary[label]={}
            for arm in MODES:
                totals=Counter()
                for r in data:
                    if label=="all" or r["group"]==label:totals.update(r["rows"][arm])
                summary[label][arm]=dict(totals)
            print(label,[(a,v["solved"],v["wrong"],v["refuted"])for a,v in summary[label].items()])
        seal(OUT/"summary.json",summary)
    else:
        j=int(cmd)
        stamps={}
        with subprocess.Popen([sys.executable,"-B","-m","studies.challenge_worker"],stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE) as proc:
            try:
                for i in range(j,80,4):
                    stamp=collect(i,protocol["tasks"][i],proc)
                    stamps[str(i)]=stamp
                    print(i,flush=True)
            finally:proc.stdin.close()
        seal(OUT/f"part{j}.json",stamps)

if __name__=="__main__":main(sys.argv[1])
