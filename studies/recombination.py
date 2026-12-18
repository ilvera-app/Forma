"""Held calls for two previously measured effects in a new relationship."""
from __future__ import annotations

from collections import Counter
import itertools,random,time,sys
import numpy as np

from forma import targets
from forma.recombine import solve,under
from forma.concepts import arg,same,canonical,Term,execute
from forma.imagine import Situation
from forma.meaning import index,signature
from forma.joint import Joint
from forma.quality import plan,default_models
from forma.paths import read,key,digest,require,sha,seal,HOME
from .extract import BASE,RESULT,STUDY
from .teach_effect import generate
from .outcomes import curriculum

ROUTES="previous","single","effects","types","frequency","random"
SOURCE=BASE/"effects.npz"
PROTOCOL=HOME/"studies/RECOMBINATION.md"
BUDGET=420


def policy():
    sources=[HOME/"forma"/(s+".py")for s in ("meaning","recombine","concepts","interface",
             "quality","imagine","construct","targets","joint","mind","python_edge")]
    return dict(code=sha(__file__),weights=sha(SOURCE),files={p.name:sha(p)for p in sources},
               routes=ROUTES,contract=sha(PROTOCOL),budget=BUDGET)


def known(model,n):
    for k in range(1,n+1):
        for order in itertools.permutations(range(n),k):
            for i in model.n[k]:
                yield model.terms[i].substitute([arg(j)for j in order])


def answers(t,rows):
    for row,y in rows:
        try:v=t.solve(row)
        except (ValueError,TypeError,ArithmeticError,IndexError):return False
        if not same(v,y):return False
    return True


def paired(model):
    lookup={n:list(known(model,n))for n in (1,2)}
    ids={t.identity for t in lookup[2]}
    inner=[(k[:-1],k[-1],i)for k,idx in model.by_type.items()if len(k)in (2,3)for i in idx
           if k[-1]in model.by_input and model.terms[i].size<=7]
    rng=random.Random(137803)
    result=[]
    claims=Counter()
    seen=set()
    for attempt in range(8500):
        tags,observed,i=rng.choice(inner)
        second_tag=rng.choice(model.by_input[observed])
        j=rng.choice(model.by_type[second_tag])
        if i==j:continue
        one=model.terms[i]
        two=model.terms[j]
        if two.size>7:continue
        combined=under(two,[one])
        if not combined or combined.size>18 or combined.identity in seen or combined.identity in ids:continue
        seen.add(combined.identity)
        calls=generate(tags,"further-"+str(attempt),108)
        table={}
        for row in calls:
            try:out=combined.solve(row)
            except (ValueError,TypeError,ArithmeticError,IndexError):continue
            table[key(row)]=row,out
            if len(table)==24:break
        if len(table)<24:continue
        pairs=list(table.values())
        if len(set(key(y)for a,y in pairs[:8]))<2:continue
        if any(answers(arg(a),pairs)for a in range(len(tags)))or answers(one,pairs):continue
        if any(answers(t,pairs)for t in lookup[len(tags)]):
            claims["explainable"]+=1
            continue
        signature_id=key([v for a,v in pairs])
        if signature_id in seen:continue
        seen.add(signature_id)
        claims[tags]+=1
        result.append(dict(group="mixture",source=combined.identity,tags=tags,rows=pairs[:8],
                 later=pairs[8:],truth=combined.code,first=one.identity,last=two.identity))
        if len(result)==160:break
    print(len(result),attempt,claims,flush=True)
    return result


def setup():
    tasks=paired(index(SOURCE))
    import statistics
    print("New median size",statistics.median(Term.read(a["truth"]).size for a in tasks))
    for example in curriculum("development"):
        if len(example["rows"])>=3:
            tasks.append(dict(group="development",source=key(example["subject"]),rows=example["rows"][:2],
                              later=example["rows"][2:3]))
    roster=[]
    for i,c in enumerate(tasks):
        public={"group":c["group"],"source":c["source"],"rows":c["rows"]}
        private={k:v for k,v in c.items()if k not in public}
        roster.append(dict(task=seal(BASE/"pairs"/f"{i}.json",public),
                   later=seal(BASE/"later"/f"{i}.json",private)))
    print(len(tasks),seal(RESULT/"mixtures.json",dict(pin=key(policy()),roster=roster)),flush=True)


def candidates(brain,model,method,rows):
    sit=Situation(rows)
    if method=="previous":
        (g,_)=default_models()
        basket,_=plan(brain,sit,"",None,budget=BUDGET,models=(g,brain.branch("survive")))
    else:
        basket=solve(sit,budget=BUDGET,mode="effects"if method=="single"else method,model=model,compose=method!="single")
    require(basket.evaluated<=BUDGET,"Too many observations")
    best=basket.matches[0]if basket.matches else None
    return dict(used=basket.evaluated,matched=len(basket.matches),program=best.t.code if best else None,
              route=best.route if best else None)


def plan_cases():
    task=read(RESULT/"mixtures.json")
    require(key(policy())==task["pin"],"Protocol or engine changed")
    return task


def select(worker):
    fixed=plan_cases()
    engine=Joint()
    model=index(SOURCE)
    begin=time.monotonic()
    for i,r in enumerate(fixed["roster"]):
        if i%4!=worker:continue
        outcome=BASE/"predicted"/f"{i}.json"
        if outcome.exists():
            require(read(outcome)["pin"]==fixed["pin"],"Old result")
            continue
        f=BASE/"pairs"/f"{i}.json"
        require(sha(f)==r["task"],"Wrong source")
        data=read(f)
        decisions={}
        sequence=list(ROUTES)
        random.Random(i+631).shuffle(sequence)
        for k in sequence:
            start=time.monotonic()
            try:c=candidates(engine,model,k,data["rows"])
            except (ValueError,IndexError,TypeError,KeyError,OverflowError)as err:
                c=dict(program=None,error=type(err).__name__+": "+str(err)[:300])
            decisions[k]=dict(c,ms=round(1000*(time.monotonic()-start),5))
        seal(outcome,dict(pin=fixed["pin"],source=r["task"],decisions=decisions))
        if (i//4)%10==0:print(worker,i,round(time.monotonic()-begin,3),flush=True)
    require(fixed==plan_cases(),"Changed version")


def commit():
    fixed=plan_cases()
    responses=[]
    for i,r in enumerate(fixed["roster"]):
        out=BASE/"predicted"/f"{i}.json"
        v=read(out)
        require(v["pin"]==fixed["pin"]and v["source"]==r["task"],"Bad result")
        responses.append(sha(out))
    print(seal(RESULT/"bound.json",dict(pin=fixed["pin"],decisions=responses)))


def grade():
    fixed=plan_cases()
    bound=read(RESULT/"bound.json")
    require(bound["pin"]==fixed["pin"],"Unbound")
    grades=[]
    queue={}
    def flush():
        if not queue:return
        units,expected,slots=zip(*queue.values())
        outputs,report=targets.guest().evaluate(units)
        if report["state"]!="ran":
            outputs=[targets.guest().evaluate([u])[0][0]for u in units]
        for u,wanted,rows,observed in zip(units,expected,slots,outputs,strict=True):
            actual=execute(u.term,u.inputs)
            agrees=bool(observed)and bool(actual)and all(same(v,w)for v,w in zip(observed,actual,strict=True))
            ok=agrees and all(same(v,w)for v,w in zip(observed,wanted,strict=True))
            for r in rows:r.update(success=ok,consistent=agrees,readout=key(observed))
        queue.clear()
    for i,r in enumerate(fixed["roster"]):
        f=BASE/"predicted"/f"{i}.json"
        g=BASE/"later"/f"{i}.json"
        public=BASE/"pairs"/f"{i}.json"
        require(sha(f)==bound["decisions"][i]and sha(g)==r["later"]and sha(public)==r["task"],"Changed evidence")
        decisions=read(f)["decisions"]
        q=read(public)
        grade=dict(group=q["group"],source=q["source"],scores={})
        pairs=q["rows"]+read(g)["later"]
        rows,y=zip(*pairs)
        if grade["group"]=="mixture":
            truth=Term.read(read(g)["truth"])
            require(answers(truth,pairs),"Bad generator")
        for method,d in decisions.items():
            w=dict(answer=bool(d["program"]),success=False,ms=d["ms"],error=d.get("error"),cost=d.get("used",0),
                   route=d.get("route"))
            grade["scores"][method]=w
            if not d["program"]:continue
            t=Term.read(d["program"])
            unit=targets.Unit("f",tuple("x"+str(j) for j in range(len(rows[0]))),t,rows)
            k=unit.receipt(),key(y)
            queue.setdefault(k,(unit,y,[]))[2].append(w)
        grades.append(grade)
        if len(queue)>=30:flush()
    flush()
    summary={}
    for group in ("mixture","development"):
        comparison={}
        for method in ROUTES:
            x=[a["scores"][method]for a in grades if a["group"]==group]
            row=dict(n=len(x),answered=sum(v["answer"]for v in x),solved=sum(v["success"]for v in x),
                     usage=sum(v["cost"]for v in x),median_ms=float(np.median([v["ms"]for v in x])),
                     errors=Counter(v["error"]for v in x if v["error"]))
            print(group,method,row,flush=True)
            comparison[method]=row
        summary[group]=comparison
    print(seal(RESULT/"result.json",dict(pin=fixed["pin"],predictions=sha(RESULT/"bound.json"),groups=summary,ledger=grades)))


if __name__=="__main__":
    if sys.argv[1]=="predict":select(int(sys.argv[2]))
    else:{"setup":setup,"commit":commit,"grade":grade}[sys.argv[1]]()
