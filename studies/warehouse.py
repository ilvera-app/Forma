"""Replay a project skill across actual restarts, scope changes, reversal and new evidence."""
from __future__ import annotations

import itertools
from pathlib import Path
import random
import sys
import time

from forma import lab,motion,sequence
from forma.engine import Engineer,Settings
from forma.sweep import SearchLimits
from forma.project import Project
from forma.history import History,version,clone
from forma.life import episode
from forma.paths import read,key,digest,require,sha,seal,canonical,HOME,STATE,component_name
from forma.concepts import Term,execute
from forma.python_edge import definition
from forma.world import Scene

FIXTURE=HOME/"examples"/"warehouse"
PRESENT=[([],0),([1],1),([2,1],5),([3,-1,4],11),([1,1,1,-1],8)]


def ask(engine,h,p,subject,extra=None):
    rows=[*PRESENT]
    if extra:rows.append(extra)
    name="stock_days"
    request="Create "+name+".\n"+"\n".join(f"assert {name}({w!r}) == {y}"for w,y in rows)
    trial=engine.work(h,p,request,Settings(new=True),person=subject)
    proof=h.confirm(trial)
    Scene.verify(read_bytes(trial.files["world.json"]))
    chart=episode(h)[1]["imagine"][0]["plans"][0]
    decision=trial.brief["decision"]
    selected=decision["chosen"]["targets"][0]if decision["chosen"]else None
    if selected:
        path="preview/"+selected["path"]
        require(trial.files[path].decode()==selected["program"],"Unexpected final bytes")
        t=Term.read(selected["relation"])
        require(t.identity==selected["id"]and all(t.solve([w])==y for w,y in rows),"Changed measurement")
    links=[x for x in chart["recalled"]if x["scope"]=="new projection of previous state"]
    return trial,dict(scope=proof,proposal=selected,adapted=links,decision=decision["status"],
                      comparisons=decision["competing_relations"],work=chart["search"]["evaluated"])


def read_bytes(data):
    import json
    return json.loads(data)


def run(label):
    output=HOME/"results"/"warehouse"/component_name(label)
    state=STATE/"warehouse"/label
    main=state/"memory.sqlite"
    require(not main.exists()and not output.exists(),"Choose a fresh diagnostic")
    code=version()["local"]
    engineer=Engineer()
    p=Project.scan(FIXTURE,"warehouse")
    with History.workspace(main,separate=True)as db:
        initial=engineer.sweep(db,p,limits=SearchLimits(parallel=1,checks_only=True))
        first=db.confirm(initial)
        initial.export(output/"initial")
        start=db.tip
        observed=engineer.sweep(db,p,limits=SearchLimits(parallel=1,checks_only=True,study=1))
        second=db.confirm(observed)
        observed.export(output/"experience")
        learned=observed.brief["learning"]
        require(learned and learned["retained"]==1,"Missed observation")
        operation=db.recall(p.name,"procedure",[])[-1]
        require(not operation["authority"],"Improperly promoted observation")
        learned_at=db.tip
    scores={}
    for mode in ("learned","other_user","other_project","rollback","changed","cold","new_version"):
        f=state/(mode+".sqlite")
        if mode!="cold":clone(main,f)
        with History.workspace(f,separate=True)as db:
            if mode=="rollback":
                require(db.tip==learned_at,"Wrong history")
                db.rollback(start)
            subject="another"if mode=="other_user"else "owner"
            sample=p if mode!="other_project"else Project.scan(FIXTURE,"elsewhere")
            if mode=="new_version":
                sample=p.imagine(p.revision,[("other.py",None,"def known():\n    return 17\n")])
            extra=([-1,4],3)if mode=="changed"else None
            result,details=ask(engineer,db,sample,subject,extra)
            result.export(output/mode)
            details["audit"]=db.audit()["depth"]
            scores[mode]=details
            print(mode,details["decision"],len(details["adapted"]),details["work"],flush=True)
    require(Project.scan(FIXTURE,"warehouse").revision==p.revision and code==version()["local"],"Modified original")
    record=seal(output/"proposals.json",dict(cases=scores,source=p.revision,release=code,study=sha(__file__),
              statements=PRESENT,cold=first,experience=second,operation=operation,learning=learned))
    require(all(not scores[k]["adapted"]for k in ("cold","other_user","other_project","rollback","changed")),
              "Old information crossed a disallowed boundary")
    positive=scores["learned"]
    require(positive["adapted"]and positive["proposal"]and positive["work"]<=420,"Missing new readout")
    target=positive["proposal"]
    artist=Term.read(target["relation"])
    require(artist.name=="history","Did not use the learned loop")
    require(" // 1)"not in target["program"]and "for "in target["program"],"No compact emitted loop")
    facts=[]
    r=random.Random(74189)
    for count in range(7,103):
        w=[r.randint(-17,17)for _ in range(count)]
        # Independently weight deliveries by number of days in the store.
        truth=sum((count-i)*a for i,a in enumerate(w))
        facts.append(([w],truth))
    rows=[x for x,y in facts]
    expected=[y for x,y in facts]
    program=target["program"]
    (actual,),charge=lab.execute([program],"stock_days",rows,mode="exact")
    require(actual.matched(expected)and key(execute(artist,rows))==key(expected),"Signed probe failure")
    mathematically=motion.Machine((1,0,0),(((1,0,0),(0,1,1),(0,0,1)),
                   ((0,1,1),(0,0,0),(0,0,0))),1,(0,0,1),1)
    model=motion.unpack(artist.atom)
    proof=motion.compare(mathematically,model)
    require(proof["equivalent"],"Unexpected history law")
    checked=seal(state/"verification.json",dict(probes=facts,execution=actual.summary()))
    print(seal(output/"result.json",dict(proposal=record,observations=checked,n=len(expected),bound=proof,
        measured=charge,cells=model.width,max_length=len(rows[-1][0]),script=sha(__file__),program=key(program),
        role="Controlled warehouse demonstration. Costs and examples were supplied.")),flush=True)


if __name__=="__main__":
    run(sys.argv[1])
