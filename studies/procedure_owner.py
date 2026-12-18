"""Oracle for graph transformation transfer. Names and hidden cases stay in this process."""
import random,sys,subprocess
from collections import Counter
from forma import procedures as p
from forma.paths import *
from . import relation_data as env

OUT=HOME/"results/procedures"
ARMS=("straight","scratch","always","fixed","shuffle","learned")
GROUPS=("two","three","branch","named")
NAMES=("upstream only","weak component","strict weak component","other members of SCC",
 "cycle edges","nodes on cycles","isolates","nonterminal nodes","source vertices",
 "sinks","two distinct intermediates","odd number of intermediates","common successor without direct edge",
 "feedback edges with a detour","strictly more than two hops","mixed-direction two-hop")
def sources():
    files=["studies/PROCEDURES.md","studies/procedure_owner.py","studies/procedure_worker.py",
           "studies/relation_data.py","studies/discover_procedures.py","forma/procedure_memory.py",
           "forma/procedures.py","results/procedures/skills.json"]
    return {f:sha(HOME/f) for f in files}


def named(j,e,n):
    r=env.reverse(e)
    reach=env.paths(e,n)
    diag={(x,x)for x in range(n)}
    if j==0:return env.reverse(reach)-reach
    if j==1:return env.paths(e|r,n)|diag
    if j==2:return env.paths(e|r,n)-diag
    if j==3:return (reach&env.reverse(reach))-diag
    if j==4:return {(a,b)for a,b in e if (b,a)in reach}
    if j==5:return reach&diag
    if j==6:return diag-{(v,v)for t in e for v in t}
    if j==7:return {(a,a)for a,b in e}
    if j==8:return diag-{(b,b)for a,b in e}
    if j==9:return diag-{(a,a)for a,b in e}
    if j in (10,11):
        counts=Counter((a,d)for a,b in e for c,d in e if b==c)
        return {k for k,v in counts.items() if (v>1 if j==10 else v%2==1)}
    if j==12:return env.join(e,r)-e
    if j==13:return e&env.join(r,r)
    if j==14:return reach-(e|env.join(e,e))
    return env.join(r,e)^env.join(e,r)

def measure(spec,n,x):
    kind,recipe=spec
    if kind=="named":return env.encode(named(recipe,env.decode(x,n),n),n)
    if kind=="branch":
        a,b,j=recipe
        u,v=env.measure(a,n,x),env.measure(b,n,x)
        return [u&v,u|v,u^v,u&~v][j]
    return env.measure(recipe,n,x)


def specs():
    rng=random.Random(2961736)
    train={row["signature"] for row in read(OUT/"skills.json")["examples"]}
    seen=set(train)
    tasks=[]
    def add(spec):
        h=key([[measure(spec,n,x)for x in env.inputs(n,24,51166+n)]for n in (5,7)])
        if h in seen:return False
        seen.add(h)
        tasks.append(dict(spec=spec,signature=h))
        return True
    # Reserve the named cases first. A collision substitutes another independently defined transformation.
    for j in range(len(NAMES)):add(("named",j))
    for label,length,total in (("two",2,32),("three",3,24),("branch",0,24)):
        count=0
        while count<total:
            recipe=rng.choices(range(18),k=length) if length else [rng.choices(range(18),k=2),rng.choices(range(18),k=1),rng.randrange(4)]
            count+=int(add((label,recipe)))
    require(len(tasks)==96,"Named question overlaps training")
    rng.shuffle(tasks)
    return tasks


def collect(i,t,proc):
    rng=random.Random(5811623+i)
    x=env.inputs(5,24,732901+i)
    pairs=[[v,measure(t["spec"],5,v)]for v in x]
    order=list(ARMS)
    rng.shuffle(order)
    rows={}
    for mode in order:
        proc.stdin.write(canonical(dict(mode=mode,pairs=pairs))+b"\n")
        proc.stdin.flush()
        k=json.loads(proc.stdout.readline())
        require(k["tried"]<=12000,"Exceeded search")
        rows[mode]=k
    return seal(OUT/f"{i:02}.json",dict(demonstrations=pairs,rows=rows))


def testset(i,n):
    values=env.inputs(n,16,781668+n*1000+i)
    for k in (1,2,3,4):
        if k==1:edges={(a,(a+1)%n)for a in range(n)}
        if k==2:edges={(a,a+1)for a in range(n-1)}
        if k==3:edges={(a,b)for a in range(n)for b in range(n)if a%2==0 and b%2==1}
        if k==4:edges={(a,0)for a in range(n)}|{(0,a)for a in range(n)}
        values.append(env.encode(edges,n))
    return values


def uses(t):
    return not isinstance(t,str) and (t[0]=="call" or any(uses(j) for j in t[1:]))

def grade(i,t,h):
    path=OUT/f"{i:02}.json"
    require(sha(path)==h,"Changed learner")
    doc=read(path)
    pairs=doc["demonstrations"]
    hidden=[]
    for n in (6,9,15):
        values=testset(i,n)
        hidden.append((n,values,[measure(t["spec"],n,x)for x in values]))
    out={}
    for mode,r in doc["rows"].items():
        code=r["program"]
        hits=0
        if code:
            require(p.execute(code,5,[x for x,y in pairs])==[y for x,y in pairs],"Bad demonstration fit")
            for n,x,labels in hidden:
                answers=p.execute(code,n,x)
                if answers is not None:hits+=sum(a==b for a,b in zip(answers,labels))
        out[mode]=dict(solved=int(hits==60),wrong=int(bool(code) and hits!=60),held=int(not code),
             hits=hits,reused=int(bool(code) and uses(code)),loop=int(bool(code)and bool(p.loops(code))),
             tried=r["tried"],elapsed=r["elapsed"])
    return dict(group=t["spec"][0],rows=out)


def main(cmd):
    protocol=read(OUT/"before.json")
    require(protocol["sources"]==sources(),"Different experiment")
    if cmd=="grade":
        stamps={}
        for i in range(4):stamps.update(read(OUT/f"part{i}.json"))
        seal(OUT/"lock.json",dict(sources=sources(),archives=stamps))
        data=[grade(i,t,stamps[str(i)]) for i,t in enumerate(protocol["tasks"])]
        seal(OUT/"scores.json",data)
        summary={}
        for label in ("all",*GROUPS):
            summary[label]={}
            for a in ARMS:
                totals=Counter()
                for r in data:
                    if label=="all" or r["group"]==label:totals.update(r["rows"][a])
                summary[label][a]=dict(totals)
            print(label,[(a,v["solved"],v["wrong"],round(v["elapsed"]/1e9,2))for a,v in summary[label].items()])
        seal(OUT/"summary.json",summary)
    else:
        j=int(cmd)
        stamps={}
        with subprocess.Popen([sys.executable,"-B","-m","studies.procedure_worker"],stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE) as proc:
            try:
                for i in range(j,96,4):
                    stamp=collect(i,protocol["tasks"][i],proc)
                    stamps[str(i)]=stamp
                    print(i,flush=True)
            finally:proc.stdin.close()
        seal(OUT/f"part{j}.json",stamps)

if __name__=="__main__":
    if sys.argv[1]=="freeze":seal(OUT/"before.json",dict(sources=sources(),tasks=specs()))
    else:main(sys.argv[1])
