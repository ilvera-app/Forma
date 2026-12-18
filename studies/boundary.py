"""Reproduce the two bugs where a later observation could supersede the wrong evidence."""
from __future__ import annotations

from pathlib import Path
import tempfile

from .conservation import cases,inventory,try_one,CACHE,ROOT,project,Term
from .restart_checks import base
from forma import conservation
from forma.engine import Engineer
from forma.history import History,clone,version
from forma.paths import read,key,digest,require,sha,seal,canonical,HOME,MODELS,STATE
from forma.survey import Readings
from forma.sweep import SearchLimits


def repeat(engine,folder):
    item=cases()[23]
    original=inventory()[23][0]
    prior=read(CACHE/"examples"/"23"/"outputs.json")["shared"]["actual"]["id"]
    directed={item["later"]:prior}
    preferences={}
    result={}
    test=[5,-8]
    source=CACHE/"examples"/"23"/"memory.sqlite"
    for after in (0,1,3):
        file=folder/f"memory-{after}.sqlite"
        clone(source,file)
        with History(file)as db:
            db.rollback(original["to"])
            initial=db.recall(project(item).name,"preferences",{})
            def decide(label,actual,preferred,**cues):
                run=try_one(item,engine,db,**cues)
                def outcome(key):
                    require(run[key],"Missing choice")
                    return Term.read(run[key]["relation"]).solve(test)
                require(outcome("selection")==actual and outcome("proposed")==preferred
                         and run["distinct"]==(actual!=preferred),"Unjustified agreement "+label)
                require(all(x["authority"]is None and (x["question"]is None or x["question"]["answer"]is None)
                             for x in run["competition"]),"Hypothesis acquired authority")
                result[f"{after}/{label}"]=dict(selected=actual,advice=preferred,trace=run)
            for i in range(after):decide("before-"+str(i),-1,-1)
            decide("chosen",1,-1,instruction=directed)
            decide("expired",-1,-1)
            decide("mandatory",1,1,constraints=("abs",))
            before=db.tip
        with History(file)as db:
            require(before==db.tip,"History changed on reopen")
            decide("reopened",-1,-1)
            decide("new",1,1,additional=[(test,1)])
            decide("revised",-1,-1,additional=[(test,-1)])
            changed=key(initial)!=key(db.recall(project(item).name,"preferences",{}))
            require(not changed,"Direction became feedback")
            preferences[str(after)]=db.audit()["depth"]
    valid=dict(candidate="measured",support=["one"],authority=None)
    require(conservation.grounded(valid)and conservation.grounded(dict(confirmation="receipt"))
       and not any(map(conservation.grounded,[{},dict(valid,authority=True),dict(valid,candidate=None),
                                dict(valid,support=[]),dict(confirmation=None)])),"Invalid provenance")
    return dict(cases=len(result),audit=preferences,outcomes=result)


def histories(engine,folder):
    reader=Readings()
    comparisons={}
    def one(name,db,task,count,force=False):
        result=engine.sweep(db,task,reader=reader,limits=SearchLimits(parallel=1,checks_only=True,fresh=force))
        db.confirm(result)
        got=result.brief["observed"]["performance"].get("reused",0)
        require(got==count,"Wrong number of restored observations")
        comparisons[name]=dict(observed=got,required=count,history=db.tip)
    with History.workspace(folder/"a.sqlite",separate=True)as db:
        one("empty",db,base(),0)
        first=db.tip
        one("repeat",db,base(),2)
        one("revision",db,base(factor=3,target=9),1)
        db.rollback(first)
        one("another",db,base(factor=3,target=9),1)
        one("fresh",db,base(factor=3,target=9),0,True)
        db.audit()
    with History.workspace(folder/"b.sqlite",separate=True)as db:
        one("detached",db,base(factor=3,target=9),0)
        one("local",db,base(factor=3,target=9),2)
        db.audit()
    return comparisons


def run():
    engine=Engineer()
    with tempfile.TemporaryDirectory(dir=STATE)as f:
        histories_=histories(engine,Path(f))
        print("reader",len(histories_),flush=True)
        directions=repeat(engine,Path(f))
        print("steering",directions["cases"],flush=True)
    return dict(engine=version()["local"],script=sha(__file__),history=histories_,choices=directions)


if __name__=="__main__":
    print(seal(ROOT/"revisit/boundary.json",run()))
