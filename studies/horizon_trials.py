"""Build public packets and lock predictions before any held-out scoring."""
from .horizon_assess import *
from .operation_prior import PRIOR
from .operation_audit import changed
from forma.operations import operation,parse
from forma import lab
import ast

WORKERS=4
FILES={"projects":ROOT/"projects/completion.json","cs":ROOT/"cs/completion.json","contracts":ROOT/"projects/tasks.json"}
ARMS={"repair":["original","fixed","trained","wide","cautious"],"creation":["original","adaptive","integrated","solver"],"diagnosis":["prior","trained"]}
APP_LIMIT=64


def population(kind):
    tasks=[]
    for group,path in FILES.items():
        if group=="contracts" and kind!="creation":continue
        samples=read(path)["tasks"]
        for pos,t in enumerate(sorted(samples,key=lambda t:key(["order-v1",t["id"]]))):
            if len(t["rows"])<3:continue
            rows=[r[:2]for r in t["rows"]]
            require(len({key(x)for x,y in rows})==len(rows),"Duplicate input")
            multi=group=="contracts" or pos<APP_LIMIT
            tasks.append(dict(t,group=group,rows=rows,multi=multi))
    if kind=="diagnosis":
        tasks=faults(tasks)
    return sorted(tasks,key=lambda t:key(["mixed-v1",t["group"],t["id"]]))


def faults(tasks):
    from forma.operations import FAMILIES,holes,operation
    from forma.horizon_repair import edit
    rng=random.Random(9388152)
    selected=[]
    for group in ("cs","projects"):
        samples=[t for t in tasks if t["group"]==group]
        rng.shuffle(samples)
        occupied=set()
        for count in (2,1):
            n=0
            for t in samples:
                if n>=48:break
                if t["id"] in occupied:continue
                choices=[]
                for pos,(node,k)in enumerate(holes(ast.parse(t["raw"]))):
                    v=operation(node,k)
                    if v not in FAMILIES[k]:continue
                    alternatives=[a for a in FAMILIES[k]if a!=v and a not in ("Pow","LShift","MatMult")]
                    if k=="method"and isinstance(node.func.value,ast.Name)and node.func.value.id=="math":
                        import math
                        alternatives=[a for a in alternatives if hasattr(math,a)]
                    if alternatives:choices.append((pos,rng.choice(alternatives)))
                if len(choices)<count:continue
                damaged=edit(t["raw"],rng.sample(choices,count))
                selected.append(dict(t,damaged=damaged,edits=count))
                occupied.add(t["id"])
                n+=1
    return selected


def visible(t):
    return t["rows"][:min(8,max(2,len(t["rows"])//2))]


def job(t,kind):
    if kind=="diagnosis":return dict(text=t["damaged"],name=t["name"],brief=t["brief"])
    if kind=="repair":return {k:t[k]for k in ("brief","name","masked","hole","kind")}
    if "signature"in t:sig=t["signature"]
    else:
        f=next(a for a in ast.parse(t["masked"]).body if isinstance(a,ast.FunctionDef))
        sig=[a.arg for a in f.args.posonlyargs+f.args.args]
    n=len(t["rows"][0][0])
    sig=sig[:n]+["arg_"+str(i)for i in range(len(sig),n)]
    return dict(name=t["name"],signature=sig,brief=("Implement "+t["name"]+". "+t["brief"]).strip())


def arms(t,kind):
    return ["solver"] if kind=="creation" and not t["multi"] else ARMS[kind]


def trial(kind,j):
    ready()
    d=STORE/kind
    tasks=population(kind)
    stamps={}
    with subprocess.Popen([sys.executable,"-B","-u","-m","studies.horizon_worker"],
                           stdin=subprocess.PIPE,stdout=subprocess.PIPE)as p:
        p.stdin.write(canonical(dict(kind=kind,index=read(PRIOR)["index"] if kind!="creation" else None))+b"\n")
        p.stdin.flush()
        for i in range(j,len(tasks),WORKERS):
            t=tasks[i]
            path=d/f"{i:04}.json"
            if path.exists():
                stamps[str(i)]=sha(path)
                continue
            order=list(arms(t,kind))
            random.Random(i+537130).shuffle(order)
            results={}
            public=visible(t)
            request=job(t,kind)
            for a in order:
                x=dict(job=request,arm=a,visible=public)
                p.stdin.write(canonical(x)+b"\n")
                p.stdin.flush()
                line=p.stdout.readline()
                require(line,"Worker exited")
                r=json.loads(line)
                if r.get("code"):require(r["observed"]==key(public),"Changed calls")
                results[a]=r
            stamps[str(i)]=seal(path,dict(lock=sha(RESULT/"lock.json"),public=key([request,public]),results=results))
            if len(stamps)%10==0:print(kind,j,len(stamps),flush=True)
        p.stdin.close()
    require(p.returncode==0,"Worker error")
    seal(d/f"shard{j}.json",stamps)


def grade(kind):
    ready()
    tasks=population(kind)
    d=STORE/kind
    hashes={k:v for j in range(WORKERS)for k,v in read(d/f"shard{j}.json").items()}
    require(len(hashes)==len(tasks),"Missing cases")
    seal(RESULT/(kind+"-lock.json"),hashes)
    totals={}
    ledger=[]
    for start in range(0,len(tasks),48):
        queued=[]
        saved=[]
        for i in range(start,min(start+48,len(tasks))):
            t=tasks[i]
            f=d/f"{i:04}.json"
            response=read(f)
            require(hashes[str(i)]==sha(f)and response["lock"]==sha(RESULT/"lock.json")and
                    response["public"]==key([job(t,kind),visible(t)]),"Changed test inputs")
            guesses=response["results"]
            require(set(guesses)==set(arms(t,kind)),"Missing arm")
            if kind=="diagnosis":guesses["unchanged"]=dict(code=t["damaged"])
            elif kind=="repair":guesses["unchanged"]=dict(code=t["masked"])
            else:
                sig=job(t,kind)["signature"]
                guesses["identity"]=dict(code="def "+t["name"]+"("+", ".join(sig)+"):\n    return "+sig[0]+"\n")
            cache={}
            extra=changed(t) if "raw"in t else []
            inputs=[x for x,y in t["rows"]]+extra
            def add(code,target):
                if not code:return
                if (code,target)not in cache:
                    try:lab.limits(code,target)
                    except Exception:return -1
                    cache[code,target]=len(queued)
                    queued.append((code,target,inputs))
                return cache[code,target]
            ref=add(t["raw"],t["name"])if extra else None
            lookups={a:add(g.get("code"),"compute" if a=="solver"else t["name"])for a,g in guesses.items()}
            saved.append((i,t,guesses,ref,lookups))
        replies,bill=lab.group(queued,size=12)
        for i,t,guesses,ref,lookups in saved:
            expected=[y for x,y in t["rows"]]
            n=len(expected)
            visible_n=len(visible(t))
            contrast={}
            if ref is not None:
                require(ref>=0,"Failed reference validation")
                truth=replies[ref].results
                contrast={j:y["value"]for j,y in enumerate(truth)if j>=n and y["ran"]}
            out=dict(index=i,group=t["group"],package=t["package"],category=t.get("kind"),id=t["id"],
                     public=visible_n,hidden=n-visible_n,extra=len(contrast),multi=t["multi"],arms={})
            if kind=="diagnosis":out["damage"]=t["edits"]
            if kind=="repair":out["operation"]=operation(*parse(t["raw"],t["hole"])[2:])
            for a,g in guesses.items():
                idx=lookups[a]
                status="error" if "error"in g or idx==-1 else "hold"
                measurements=Counter()
                if idx is not None and idx>=0:
                    resp=replies[idx].results
                    def check(j,y):
                        return j<len(resp) and resp[j]["ran"] and lab.equal(resp[j]["value"],y)
                    primary=all(check(j,y)for j,y in enumerate(expected))
                    strong=all(check(j,y)for j,y in contrast.items())
                    measurements["primary"]+=int(primary)
                    measurements["refuted"]+=int(primary and not strong)
                    status="pass" if primary and strong else "wrong"
                    if kind=="creation" and a in ("original","adaptive","integrated"):
                        lines=[s[1:]for s in g["patch"].splitlines() if s.startswith("+")and not s.startswith("+++")]
                        if "\n".join(lines).strip()!=g["code"].strip():status="patch_error"
                measurements[status]+=1
                measurements["n"]+=1
                measurements["ns"]+=g.get("elapsed",0)
                measurements["work"]+=g.get("work",g.get("search_work",0))+g.get("evaluated",0)+g.get("extra",0)
                measurements["expanded"]+=int(len(g.get("steps",g.get("decisions",[])))>1 or
                                                any(len(q["stages"])>1 for q in g.get("trace",[])))
                if kind=="diagnosis":
                    measurements["exact"]+=int(status=="pass" and g.get("code")==t["raw"])
                    measurements["joint"]+=int(len(g.get("edits",()))==2)
                    measurements["expanded"]+=int(len(g.get("stages",()))>1)
                if kind=="repair":
                    measurements["exact"]+=int(status=="pass" and g.get("op")==out["operation"])
                    measurements["prior"]+=int(g.get("first")==out["operation"])
                out["arms"][a]=dict(status=status,measures=measurements,reason=g.get("error",g.get("reason")))
                for group in ["all",t["group"]]+([str(t["edits"])]if kind=="diagnosis"else [])+(["matched"]if t["multi"]else []):
                    totals.setdefault(group,{}).setdefault(a,Counter()).update(measurements)
            ledger.append(out)
    seal(RESULT/(kind+".json"),dict(totals=totals,ledger=ledger))
    print(kind,totals["all"])


if __name__=="__main__":
    kind,command=sys.argv[1:]
    if command=="grade":grade(kind)
    else:trial(kind,int(command))
