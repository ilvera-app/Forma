"""Audit disjointness and replay the real decision pipeline without labels."""
from concurrent.futures import ProcessPoolExecutor
from .focus_sources import OUT,LOCAL
from .focus_teacher import examples,world
from .falsify_predict import init,predict
from forma import focus_trial as trial,focus_review as review
from forma.paths import *
import sys

def order():
    require(sha(LOCAL/"review.json")==read(OUT/"review-freeze.json")["answers"],"Changed answers")
    saved=read(LOCAL/"review.json");inputs=read(LOCAL/"challenge.json")
    with ProcessPoolExecutor(4,initializer=init)as pool:
        second=dict(zip(inputs,pool.map(predict,[r[::-1]for r in inputs.values()]),strict=True))
    require(key(saved)==key(second),"Order matters")
    print(seal(OUT/"order.json",dict(code=sha(__file__),n=len(inputs),digest=key(second))))

def smoke():
    from .falsify_grade import gather
    p=trial.Project.scan(HOME/"examples/ferry")
    request="Calculate the total charge for a wait at the given rate."
    result=trial.explore(p,request,[])
    require(result["status"]=="research preview"and result["replay"]["ok"]and result["external_changes"]==0,"Preview")
    protected=trial.explore(p,request,[result["path"]])
    require(protected["status"]=="hold"and "function"not in protected,"Protection failed")
    require(trial.Project.scan(HOME/"examples/ferry",p.name,p).revision==p.revision,"Changed demo")
    require(review.screen([0,1,2],[[True,False],[None,True],[True,True]])==
            (2,[dict(index=0,refuted=True,call=1),dict(index=1,refuted=False,call=None)]),"Refutation")
    require(review.screen([0,1],[[None],[False]])[0]is None,"Failed open")
    require(review.screen([],[])[0]is None,"Empty")
    checks=gather("checks")
    plans=read(LOCAL/"decisions.json")
    for k,item in read(LOCAL/"review.json").items():
        require(item["used"]<=420,"Over budget")
        for t in ("simple","focus","within"):
            index=plans[k][t]["selected"]
            expected=next((i for i in item[t]if all(checks[k][i])),None)
            require(index==expected,"Different selection")
    print(seal(OUT/"smoke.json",dict(code=sha(__file__),cli=sha(trial.__file__),decision_checks=len(plans)*3,
         trial=result,protected=protected["reason"])))

def strict():
    seen=set();tables=set()
    def remember(rows):
        seen.update(key(q)for q in rows)
        tables.add(key(sorted(key(q)for q in rows)))
    for n,p,rows in examples():remember(rows)
    for i in range(4):
        for j,rows in read(LOCAL/f"scenarios-{i}.json"):remember(rows)
    for j in range(9000,12200):
        task=world(j)
        if task:remember(task[0])
    summary={}
    for version in (1,2):
        second=version==2
        visible=read(LOCAL/("challenge.json"if second else "visible.json"))
        reserved=read(LOCAL/("verification.json"if second else "later.json"))
        labels=read(OUT/("challenge-tasks.json"if second else "tasks.json"))
        clean=[];shared=0
        for r in labels:
            i=r["task"if second else "id"];extra=reserved[i]
            rows=visible[i]+(extra["check"]+extra["final"]if second else extra["later"])
            require(key(sorted(key(q)for q in rows))not in tables,"Duplicate training task")
            if any(key(q)in seen for q in rows):
                shared+=1;continue
            if second and r["source"][1].startswith("sorts/"):continue
            clean.append(r)
        if second:
            detail={t:[sum(r[t][s]for r in clean)for s in ("all_before","after","wrong_after")]
                  for t in ("simple","focus","within")}
        else:
            detail={t:sum(r["ok"][t]for r in clean)for t in ("simple","old","plain","first","focus")}
        summary[str(version)]=dict(n=len(clean),shared=shared,results=detail)
    print(summary,seal(OUT/"strict.json",summary))

if __name__=="__main__":{"order":order,"smoke":smoke,"strict":strict}[sys.argv[1]]()
