"""Remeasure the same 24 controlled histories and their paired counterexamples."""
from __future__ import annotations

from collections import Counter
import itertools
from pathlib import Path
import tempfile
import sys
import z3

from .conservation import cases,inventory,try_one,CACHE,ROOT,WORKERS,BUDGET,project
from forma import lab
from forma.engine import Engineer,Settings
from forma.history import History,clone,version
from forma.life import episode
from forma.proof import python_expression,symbolic
from forma.concepts import INT,Term,Outside
from forma.paths import read,key,digest,require,sha,seal,canonical,HOME,MODELS,STATE

FOLDER=CACHE/"revisit"
REPORT=ROOT/"revisit"
PROMISE=Path(__file__).with_name("REVISION.md")


def schedule():
    inputs=[]
    private=[]
    for j,item in enumerate(read(CACHE/"truth.json")):
        a,b,c=item["map"]
        val=-11*a-12*b+c
        require(val<0,"Input does not separate")
        for rule,value in (("magnitude",-val),("truncate",0)):
            code=key((rule,j))
            inputs.append(dict(id=code,task=j,extra=[[-12,-11],value]))
            private.append(dict(id=code,task=j,map=item["map"],kind=rule))
    stamp=seal(REPORT/"protocol.json",dict(version=version()["local"],script=sha(__file__),n=len(inputs),
        contract=sha(PROMISE),earlier=sha(ROOT/"results.json"),
        questions=seal(FOLDER/"problems.json",sorted(inputs,key=lambda x:x["id"])),
        grading=seal(FOLDER/"target.json",private)))
    print(stamp,flush=True)


def attempt(item,engine,db,row,enabled):
    name=item["later"]
    prompt="Create "+name+".\n"+"\n".join(f"assert {name}({u}, {v}) == {v0}"
                for (u,v),v0 in [*item["seen"],row])
    result=engine.live(db,project(item),prompt,Settings(budget=BUDGET,new=True,language="off",
                 parallel=1,dream_steps=0,revisit=enabled))
    db.confirm(result)
    info=result.brief
    decision=info["decision"]
    active=decision["chosen"]
    board=episode(db)[1]["imagine"][0]["plans"][0]
    work=info["totals"]
    require(work["evaluated"]<=BUDGET,"Extra work beyond the budget")
    return dict(result=active and active["targets"][0],outcome=decision["status"],cost=result.times["total"],
                work=work["evaluated"],trace=board["search"],reasons=board["recalled"])


def predict(worker):
    fixed=read(REPORT/"protocol.json")
    require(version()["local"]==fixed["version"]and sha(__file__)==fixed["script"]and
            sha(FOLDER/"problems.json")==fixed["questions"],"Changed setting")
    engine=Engineer()
    origins=inventory()
    challenges=read(FOLDER/"problems.json")
    for item in cases()[worker::WORKERS]:
        j=item["index"]
        root=CACHE/"examples"/str(j)
        start=origins[j][0]
        offers={}
        with tempfile.TemporaryDirectory(dir=CACHE)as folder:
            f=Path(folder)/"reopen.sqlite"
            clone(root/"memory.sqlite",f)
            with History(f)as db:
                db.rollback(start["to"])
                earlier=try_one(item,engine,db)
                base=db.tip
                for question in challenges:
                    if question["task"]!=j:continue
                    trial={}
                    for label in ("off","on"):
                        db.rollback(base)
                        trial[label]=attempt(item,engine,db,question["extra"],label=="on")
                    offers[question["id"]]=trial
                control={}
                if j==23:
                    former=read(root/"outputs.json")["shared"]["actual"]
                    counter=read(ROOT/"signed.json")["evidence"][j]["claims"]["signed"]["counterexample"]
                    for name,options in [
                       ("human",dict(instruction={item["later"]:former["id"]})),
                       ("required",dict(constraints=("abs",))),
                       ("signed",dict(additional=[(counter["arguments"],counter["expected"])])),
                       ("positive",dict(additional=[(counter["arguments"],counter["observed"])]))]:
                        db.rollback(base)
                        control[name]=try_one(item,engine,db,**options)
                audit=db.audit()
        seal(FOLDER/f"answers-{j}.json",dict(earlier=earlier,base=base,trials=offers,original=start["to"],
                check=audit["depth"],protocol=sha(REPORT/"protocol.json"),control=control))
        print(j,len(offers),"decisions",flush=True)


def grade():
    policy=read(REPORT/"protocol.json")
    retained=cases()
    entries={}
    initial=[]
    for j,v in enumerate(retained):
        data=read(FOLDER/f"answers-{j}.json")
        require(data["protocol"]==sha(REPORT/"protocol.json"),"Changed proposals")
        initial.append(data["earlier"])
        entries.update(data["trials"])
    require(len(entries)==policy["n"] and sha(FOLDER/"target.json")==policy["grading"],"Incomplete replay")
    stamp=seal(REPORT/"commit.json",dict(rows=[sha(FOLDER/f"answers-{j}.json")for j in range(len(retained))],
          version=version()["local"],judge=sha(__file__)))
    outcomes={"on":Counter(),"off":Counter(),"initial":Counter()}
    evidence={}
    table=list(map(list,itertools.product((-999,-111,-17,-5,-1,0,1,7,23,211),repeat=2)))
    x,y=z3.Ints("x y")
    def assess(i,label,proposal,weights,goal):
        summary=outcomes[label]
        summary.update(problems=1)
        if not proposal:return
        a,b,c=weights
        fn=proposal["name"]
        source=proposal["program"]
        (log,),_=lab.execute([source],fn,table,mode="exact")
        truth=[a*v+b*u+c for u,v in table]
        expr=a*y+b*x+c
        if goal=="magnitude":
            truth=list(map(abs,truth))
            expr=z3.If(expr<0,-expr,expr)
        elif goal=="truncate":
            truth=[max(v,0)for v in truth]
            expr=z3.If(expr<0,0,expr)
        try:
            actual=python_expression(source,fn,("x0","x1"),(INT,INT))
            predicted,_=symbolic(actual,(x,y),(-100,100),False,z3)
            z=z3.Solver()
            z.set(timeout=1000)
            z.add(predicted!=expr)
            status=str(z.check())
        except Outside:status="unsupported"
        right=log.matched(truth)
        summary.update(submitted=1,correct=int(right),proven=int(status=="unsat"),
                  incorrect=int(not right),unproved=int(status in ("unknown","unsupported")),
                  matching=sum(log.flags(truth)))
        evidence[str(i)+label]=dict(observation=log.summary(),proven=status,task=goal)
    for i,base in enumerate(read(CACHE/"truth.json")):assess(i,"initial",initial[i]["selection"],base["map"],"direct")
    for item in read(FOLDER/"target.json"):
        for label,attempt_ in entries[item["id"]].items():
            assess(item["id"],label,attempt_["result"],item["map"],item["kind"])
            outcomes[label]["budget"]+=attempt_["work"]
    focus=read(FOLDER/"answers-23.json")["control"]
    def got(k):
        proposal=focus[k]["selection"]
        return proposal and Term.read(proposal["relation"]).solve([5,-8])
    controls={n:got(n) for n in focus}
    controls["separate_recommendation"]=focus["human"]["distinct"]
    print(outcomes,controls)
    print(seal(REPORT/"results.json",dict(stamp=stamp,performance=outcomes,
          details=seal(FOLDER/"checks.json",evidence),cases=controls,script=sha(__file__))))


if __name__=="__main__":
    if sys.argv[1]=="schedule":schedule()
    if sys.argv[1]=="predict":predict(int(sys.argv[2]))
    if sys.argv[1]=="grade":grade()
