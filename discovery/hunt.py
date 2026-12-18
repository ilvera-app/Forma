"""A fresh issue cohort. Retain only alphabetic title terms and base-side project tests."""
from .review import *
from intent_core.project import tree,modules,roots
from intent_core.guest import run,validate
from intent_core.readout import arrange,repository
import warnings,contextlib,copy,string
from concurrent.futures import ProcessPoolExecutor

F=DATA/"fresh"
R=OUT/"fresh"
TAG="fresh"
PARTS=6


def sanitized(s):
    title=s.splitlines()[0]
    title=re.sub(r"\x60[^\x60]*\x60|\([^()]*\)|'[^']*'|\"[^\"]*\""," ",title)
    return sorted(set(t.lower()for t in re.findall("[a-zA-Z]{3,}",title)))


def words(s):return set(re.findall("[a-zA-Z]{3,}",s.lower()))


def literals(t):
    # Local templates only. Keep the invocation and its dependencies, never an old assertion result.
    env={}
    imports=[n for n in t.body if isinstance(n,(ast.Import,ast.ImportFrom))]
    for fn in ast.walk(t):
        if not isinstance(fn,ast.FunctionDef)or not fn.name.startswith("test"):continue
        statements=imports.copy()
        env.clear()
        for stmt in fn.body:
            for n in ast.walk(stmt):
                if not isinstance(n,ast.Call)or not n.args or len(n.args)>6:continue
                if isinstance(n.func,ast.Attribute)and n.func.attr.startswith("assert"):continue
                if not isinstance(n.func,(ast.Name,ast.Attribute))or "self"in ast.unparse(n.func):continue
                x=n.args[0]
                if isinstance(x,ast.Name):x=env.get(x.id,x)
                if isinstance(x,ast.Constant)and isinstance(x.value,str)and 8<=len(x.value)<=145 and x.value.isprintable():
                    if re.search(r"\b(?:attack|exploit|security|password|credential|injection|malware|weapon|xss|payload|vulnerab\w+)\b",x.value,re.I):continue
                    yield n,x.value,fn.name,statements
            if isinstance(stmt,ast.Assign)and len(stmt.targets)==1 and isinstance(stmt.targets[0],ast.Name):
                env[stmt.targets[0].id]=stmt.value
                statements.append(stmt)


def designs(files):
    ix=repository(files)
    results={}
    for path,s in sorted(files.items()):
        if "test"not in path.lower()or len(s)>400000:continue
        try:t=ast.parse(s)
        except (ValueError,SyntaxError,RecursionError):continue
        for n,value,name,anc in literals(t):
            try:
                target=copy.deepcopy(n)
                target.args[0]=ast.Constant("INTERVENTION_VALUE")
                text=ast.unparse(target)
                if len(text)>350 or text.count("'INTERVENTION_VALUE'")!=1:continue
                setup=arrange(anc,target,ix)
                if len(setup)>1200:continue
                validate(setup,text,ix[0])
                calls=ast.unparse(n.func)
                results.setdefault((setup,text,value),dict(source=path,setup=setup,text=text,x=value,fn=name,operation=calls))
            except (TypeError,ValueError,SyntaxError,RecursionError):continue
        if len(results)>900:break
    return list(results.values())


def candidates(options,title):
    names=Counter(x["operation"]for x in options)
    def score(row):
        return 6*len(title&words(row["operation"]))+3*len(title&words(row["fn"]))+2*len(title&words(row["text"]))+len(title&words(row["x"]))+.45*math.log(1+names[row["operation"]])
    selected=[]
    used=set()
    ordered=sorted(options,key=lambda row:(-score(row),key(row)))
    for row in ordered:
        if row["text"]in used:continue
        used.add(row["text"])
        selected.append(row)
        if len(selected)==6:break
    return selected


def material(row,inp):
    return dict(setup=row["setup"],expr=row["text"].replace("'INTERVENTION_VALUE'",repr(inp)))


def outcome(v):
    if not v or not v.get("hit"):return None
    if v.get("phase")=="value":
        if v["kind"]not in ("str","int","bool","tuple","list","dict","bytes","float"):return None
        val=v["representation"]
        if len(val)>650 or re.search(r" at 0x[\dA-Fa-f]+",val):return None
        return "value:"+val
    if v.get("phase")=="observe"and v.get("error")not in ("ImportError","MemoryError","FileNotFoundError","ModuleNotFoundError","NameError"):
        return "error:"+v["error"] 
    return None


def mutations(seed,other,identity):
    rng=random.Random(int(identity[:14],16))
    vocab=sorted({w for v in other for w in re.findall(r"[^\w\s]+",v)if 0<len(w)<=3})
    if not vocab:vocab=[" "]
    changes=[]
    for j,k in enumerate(rng.sample(range(len(seed)),N)):
        c=seed[k]
        methods=["",c+c," "+c,c+" ",rng.choice(vocab)+c,c.swapcase()if c.isalpha()else c+" "]
        choices=[v for v in methods if v!=c]
        changes.append((k,rng.choice(choices)))
    def build(x):
        s=seed
        for k,v in sorted([q for j,q in enumerate(changes)if x&(1<<j)],reverse=True):
            s=s[:k]+v+s[k+1:]
        return s
    return [build(x)for x in range(U)]


def explore(files,terms,teacher):
    chosen=set(terms)
    options=designs(files)
    picks=candidates(options,chosen)
    if not picks:return dict(status="no action")
    base,status=run(files,[material(x,x["x"])for x in picks])
    good=[(p,outcome(v))for p,v in zip(picks,base)if outcome(v)and outcome(v).startswith("value:")]
    if not good:return dict(status="no runnable action",reason=status)
    act,y=good[0]
    ins=mutations(act["x"],[q["x"]for q in options],key([terms,act]))
    public={q["x"]for q in options}
    def call(xs):
        a,b=run(files,[material(act,ins[i])for i in xs])
        if b!="ok":return []
        return [outcome(v)for v in a]
    v=call(FIRST)
    if len(v)!=len(FIRST)or any(x is None for x in v)or v[0]!=y:return dict(status="unstable initial experiment")
    obs=dict(zip(FIRST,v))
    scores=.04+teacher.predict_proba(factors(obs))[:,1]
    pool=[x for x in range(U)if x not in obs and ins[x]not in public]
    before=[]
    for turn in range(3):
        model=induce(obs)[0]
        predicted=render(model)
        batch=[]
        fake=obs.copy()
        for j in range(5):
            if not pool:break
            x,_=active(fake,pool,scores,True)
            pool.remove(x)
            fake[x]=predicted[x]
            batch.append(x)
        if not batch:break
        replies=call(batch)
        if len(replies)!=len(batch):break
        for x,value in zip(batch,replies):
            if value is None:continue
            before.append(dict(x=x,guess=predicted[x],actual=value,round=turn))
            disagreement(predicted[x],value,x,scores)
            obs[x]=value
    eligible=[t for t in before if t["guess"]!=t["actual"]and t["guess"].startswith("value:")and t["actual"]!=y]
    answer=dict(status="consistent",action=act,n=len(obs),trace=before,initial=v)
    if not eligible:return answer
    # Return one specific surprise with its original prediction. No hindsight editing.
    best=max(eligible,key=lambda t:(t["actual"].startswith("error:"),t["round"],-t["x"].bit_count(),-t["x"]))
    answer.update(status="surprise",probe=material(act,ins[best["x"]]),seed=material(act,ins[0]),seed_y=y,submitted=best)
    return answer


def dataset():
    p=read(OUT/"fresh-data.json")
    rows=read(DATA/"public/fresh.json")
    require(key(rows)==p["public"],"Changed evidence")
    return rows,p


def probe(indices):
    warnings.simplefilter("ignore")
    d,p=dataset()
    teacher=fit()
    for i in indices:
        dest=F/"pred"/f"{i:04}.json"
        if dest.exists():continue
        r=d[i]
        files=tree(r,DATA/"public",p["stores"][r["repo"]][0])
        title=sanitized(r["brief"])
        try:result=explore(files,title,teacher)
        except Exception as e:result=dict(status="error",error=str(e)[:160])
        seal(dest,dict(uid=r["uid"],terms=title,source=key(files),result=result))
        print(i,result["status"],flush=True)


def check(indices):
    d,p=dataset()
    lock=read(R/"lock.json")
    for i in indices:
        f=F/"pred"/f"{i:04}.json"
        require(sha(f)==lock["files"][str(i)],"Changed response")
        q=read(f)["result"]
        dest=F/"grades"/f.name
        if dest.exists():continue
        if q["status"]!="surprise":continue
        r=d[i]
        old,new=[tree(r,DATA/v,p["stores"][r["repo"]][j])for j,v in enumerate(("public","judge"))]
        changed={k for k in set(old)|set(new)if old.get(k)!=new.get(k)}
        logs=[]
        for files in (old,new):
            for _ in range(2):
                ret,why=run(files,[q["seed"],q["probe"]])
                logs.append(dict(status=why,answers=[outcome(x)for x in ret],
                    touch=bool(ret and changed.intersection(k for k,n in ret[-1]["hit"]))))
        a=q["submitted"]
        base=[q["seed_y"],a["actual"]]
        goal=[q["seed_y"],a["guess"]]
        ok=all(z["answers"]==want and z["touch"]for z,want in zip(logs,[base,base,goal,goal]))
        seal(dest,dict(uid=r["uid"],confirmed=ok,logs=logs))


def main():
    d,p=dataset()
    old={x["uid"]for name in ("dev","holdout")for x in read(STATE/"intent_core"/"public"/(name+".json"))}
    require(not old.intersection(row["uid"]for row in d),"Duplicate issue")
    require(sha(DATA/"judge/fresh.json")==p["private"],"Changed comparison")
    seal(R/"protocol.json",dict(source=sha(__file__),n=len(d),data=sha(OUT/"fresh-data.json"),model=sha(OUT/"before.json"),
        criterion="One pre-change forecast. Original call preserved and novel surprise repaired to forecast twice on touched Python path. No code or body from issue in learner."))
    perm=list(range(len(d)));random.Random(42).shuffle(perm)
    with ProcessPoolExecutor(max_workers=PARTS)as pool:
        list(pool.map(probe,[perm[j::PARTS]for j in range(PARTS)]))
        seal(R/"lock.json",dict(files={str(i):sha(F/"pred"/f"{i:04}.json")for i in perm},protocol=sha(R/"protocol.json")))
        print("locked",flush=True)
        list(pool.map(check,[perm[j::PARTS]for j in range(PARTS)]))
    stats=Counter()
    ledger=[]
    for i,r in enumerate(d):
        f=F/"pred"/f"{i:04}.json"
        a=read(f)["result"]
        stats[a["status"]]+=1
        stats["predictions"]+=len(a.get("trace",[]))
        stats["correct"]+=sum(x["actual"]==x["guess"]for x in a.get("trace",[]))
        z=dict(i=i,uid=r["uid"],status=a["status"])
        if a["status"]=="surprise":
            b=read(F/"grades"/f.name)
            z["confirmed"]=b["confirmed"]
            stats["confirmed"]+=int(b["confirmed"])
        ledger.append(z)
    seal(R/"scores.json",dict(stats=stats,ledger=ledger,lock=sha(R/"lock.json")))
    print(stats)


if __name__=="__main__":main()
