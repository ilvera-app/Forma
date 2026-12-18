"""Repeat a controlled migration of meaning after challenging an unnecessary change."""
from __future__ import annotations

from collections import Counter
import itertools
from pathlib import Path
import tempfile
from types import SimpleNamespace
import sys
import z3

from .recall import ROOT,CACHE,SIZE,WORKERS,BUDGET,inventory,project
from forma import lab,conservation
from forma.proof import python_expression,symbolic
from forma.concepts import INT,Term,arg,literal,same
from forma.imagine import Situation
from forma.engine import Engineer,Settings
from forma.history import History,clone,version
from forma.life import episode
from forma.paths import read,key,digest,require,sha,seal,canonical,HOME,MODELS,STATE
from forma.probe import Interface,choose_inputs

TARGET=ROOT/"conservation"
DATA=CACHE/"conservation"
CONTRACT=Path(__file__).with_name("CONSERVATION.md")


def cases():
    register=read(ROOT/"roster.json")
    require(sha(CACHE/"tasks.json")==register["public"],"New tasks")
    return read(CACHE/"tasks.json")


def try_one(item,engine,db,*,instruction=None,constraints=(),additional=()):
    name=item["later"]
    prompt="Create "+name+".\n"+"\n".join(f"assert {name}({u}, {v}) == {v0}"
                for (u,v),v0 in [*item["seen"],*additional])
    session=engine.live(db,project(item),prompt,Settings(budget=BUDGET,new=True,language="off",
                 parallel=1,dream_steps=0,require_ops=constraints),direction=instruction)
    db.confirm(session)
    result=session.brief
    selection=result["decision"]
    prior=selection["recommendation"]
    chosen=selection["chosen"]
    return dict(selection=chosen and chosen["targets"][0],proposed=prior and prior["targets"][0],
                status=selection["status"],message=selection["reasons"],distinct=selection["disagreement"],
                competition=selection["competing_relations"],memory=result["episode"],explored=result["totals"]["evaluated"])


def repeat(worker):
    model=Engineer()
    original=inventory()
    for item in cases()[worker::WORKERS]:
        j=item["index"]
        root=CACHE/"examples"/str(j)
        seed=original[j][0]
        with tempfile.TemporaryDirectory(dir=CACHE)as folder:
            f=Path(folder)/"reopen.sqlite"
            clone(root/"memory.sqlite",f)
            with History(f)as db:
                db.rollback(seed["to"])
                current=try_one(item,model,db)
                record=dict(fresh=current,revision=version()["local"],original=seed["to"])
                if j==23:
                    former=read(root/"outputs.json")["shared"]["actual"]
                    counter=read(ROOT/"signed.json")["evidence"][j]["claims"]["signed"]["counterexample"]
                    db.rollback(seed["to"])
                    record["human"]=try_one(item,model,db,instruction={item["later"]:former["id"]})
                    db.rollback(seed["to"])
                    record["required"]=try_one(item,model,db,constraints=("abs",))
                    db.rollback(seed["to"])
                    record["ordinary"]=try_one(item,model,db,additional=[(counter["arguments"],counter["expected"])])
                    db.rollback(seed["to"])
                    record["different"]=try_one(item,model,db,additional=[(counter["arguments"],counter["observed"])])
                    record["audit"]=db.audit()["depth"]
        seal(DATA/f"{j}.json",record)
        print(j,len(current["competition"]),current["status"],flush=True)


def paired():
    """The pair of candidates and valid eligibility flags are supplied in this smaller decision test."""
    items=cases()
    result=Counter()
    log=[]
    from forma.transfer import bind
    for j,(receipt,origin)in enumerate(inventory()):
        memory=origin["skills"]
        skill=memory[0]
        direct=bind(skill,[1,0])
        variants=[Term("magnitude",(direct,)),Term("larger",(direct,literal(0)))]
        sit=Situation(items[j]["seen"])
        for alternative in variants:
            def proposal(t):
                return SimpleNamespace(term=t,candidate=t.identity,utility=.5,measures={"method":{"preference":None}})
            candidates=[proposal(alternative),proposal(direct)]
            checks={t.candidate:dict(decision=dict(satisfied=True))for t in candidates}
            require(all(sit.observe(t.term).matches for t in candidates),"Not an unresolved pair")
            board=SimpleNamespace(options=candidates,sit=sit,goal=SimpleNamespace(name="example"),
                  recalled=[dict(scope="episodic",source=skill["ancestry"],prior=skill["id"],plan=direct.identity)])
            require(not conservation.examine(board,checks,[]),"Question fabricated without memory")
            if not conservation.examine(board,checks,memory):
                result["no_proposal"]+=1
                continue
            before=board.options[0]
            comparisons=conservation.reconsider([board],checks,memory)
            question=comparisons[0]["question"]
            result["situations"]+=1
            require(before.term==alternative and board.options[0].term==direct,"Unexpected prior")
            for world in (direct,alternative):
                result["worlds"]+=1
                result["initial_right"]+=int(before.term==world)
                result["memory_right"]+=int(board.options[0].term==world)
                if not question:continue
                args=question["arguments"]
                require(question["answer"]is None and direct.solve(args)!=alternative.solve(args),"No separation")
                value=world.solve(args)
                public=Interface("declared outcome of this synthetic world",[args],[value],key([j,args,value]))
                plans=[v.term for v in board.options]
                answers=choose_inputs(plans,[.5,.5],items[j]["seen"],public,1)
                require(len(answers)==1 and len(answers[0]["contradicted"])==1,"No unique answer")
                chosen=next(t for t in plans if t.identity not in answers[0]["contradicted"])
                result.update(answers=1,solved=int(chosen==world))
                log.append(dict(question=question,answer=answers[0],selected=chosen.identity,goal=world.identity))
    return dict(test=result,record=seal(DATA/"questions.json",log))


def grade():
    rows=[read(DATA/f"{j}.json")for j in range(SIZE)]
    require(all(r["revision"]==version()["local"]for r in rows),"Different implementation")
    stamp=seal(TARGET/"selection.json",dict(files=[sha(DATA/f"{j}.json")for j in range(SIZE)],
                  protocol=sha(CONTRACT),engine=version()["local"],script=sha(__file__)))
    labels=read(CACHE/"truth.json")
    cases_=[]
    counts=Counter()
    for j,(item,entry)in enumerate(zip(cases(),rows,strict=True)):
        chosen=entry["fresh"]["selection"]
        counts["cases"]+=1
        counts["comparisons"]+=len(entry["fresh"]["competition"])
        if not chosen:continue
        counts["selected"]+=1
        name=chosen["name"]
        x,y=z3.Ints("x y")
        a,b,c=labels[j]["map"]
        expr=python_expression(chosen["program"],name,("x0","x1"),(INT,INT))
        predicted,_=symbolic(expr,(x,y),(-100,100),False,z3)
        check=z3.Solver()
        check.set(timeout=1000)
        check.add(predicted!=a*y+b*x+c)
        status=check.check()
        counts["proof"]+=int(status==z3.unsat)
        inputs=list(map(list,itertools.product((-999,-111,-17,-5,-1,0,1,7,23,211),repeat=2)))
        (measurement,),_=lab.execute([chosen["program"]],name,inputs,mode="exact")
        grid=measurement.flags([v*a+u*b+c for u,v in inputs])
        counts.update(witnesses=len(grid),matched=sum(grid))
        cases_.append(dict(index=j,formal=str(status),observed=measurement.summary()))
    focus=rows[23]
    selected=lambda label:focus[label]["selection"]
    comparison=dict(reasons=focus["fresh"]["message"],separation=focus["fresh"]["competition"],
        override=bool(selected("human")and focus["human"]["distinct"]and "abs("in selected("human")["program"]),
        required=bool(selected("required")and "abs("in selected("required")["program"]),
        negative=bool(selected("ordinary") and Term.read(selected("ordinary")["relation"]).solve([5,-8])==-1),
        positive=bool(selected("different") and Term.read(selected("different")["relation"]).solve([5,-8])==1))
    pairs=paired()
    report=dict(counts=counts,challenge=comparison,decision_test=pairs,offer=stamp,script=sha(__file__),
           evidence=seal(DATA/"probes.json",cases_),scope="previously measured cases, paired decision control")
    print(counts,str(comparison)[:560],pairs,flush=True)
    print({k:v for k,v in comparison.items()if type(v)is bool})
    print(seal(TARGET/"summary.json",report))


if __name__=="__main__":
    if sys.argv[1]=="predict":repeat(int(sys.argv[2]))
    if sys.argv[1]=="grade":grade()
