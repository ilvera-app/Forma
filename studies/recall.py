"""Transfer observed intermediate relations to a different procedure in one project."""
from __future__ import annotations

from collections import Counter
from pathlib import Path
import random
import sys
import time
import numpy as np

from forma import lab
from forma.engine import Engineer,Settings
from forma.project import Project
from forma.sweep import SearchLimits
from forma.paths import read,key,digest,require,sha,seal,save,canonical,HOME,MODELS,STATE
from forma.history import History,version
from forma.life import episode
from forma.mind import Mind
from forma.transfer import Library

ROOT=HOME/"results"/"recall"
CACHE=STATE/"recall"
PLAN=Path(__file__).with_name("RECALL.md")
SIZE=24
BUDGET=420
WORKERS=3


def schedule():
    rng=random.Random(9651)
    tasks=[]
    space=[]
    source=set()
    for i in range(SIZE):
        while True:
            a,b=rng.sample(range(3,14),2)
            c=rng.randrange(3,15)
            if (a,b,c) not in source and (b,a,c) not in source:break
        scale=rng.randrange(2,7)
        source.add((a,b,c))
        name=key(["origin",i])[:8]
        target="compute_"+name
        x,y="v"+name,"m"+name
        sample=key(["fresh",i])[:10]
        word="measure_"+sample
        change=list(rng.sample(range(2,10),3))
        older=[(2,3),(7,1),(3,2),(4,7),(9,2),(0,0)]
        later=[(change[0],change[0]),(change[1],change[2])]
        facts=[([u,v],(a*u+b*v+c)*scale)for u,v in older]
        new=[([u,v],a*v+b*u+c)for u,v in later]
        text=f"def {target}({x}, {y}):\n    subtotal = {x} + {y}\n    return subtotal * {scale}\n"
        test=f"from ledger import {target}\n\ndef test_amount():\n"+"".join(
              f"    assert {target}({u}, {v}) == {total}\n"for (u,v),total in facts)
        tasks.append(dict(index=i,label="studio-"+name,target=target,files={"ledger.py":text,"test_record.py":test},
                          later=word,seen=new))
        space.append(dict(index=i,map=[a,b,c],multiplier=scale))
    stamp=seal(CACHE/"tasks.json",tasks)
    target=seal(CACHE/"truth.json",space)
    print(seal(ROOT/"roster.json",dict(version=version()["local"],protocol=sha(PLAN),script=sha(__file__),
              n=SIZE,public=stamp,concealed=target,seed=9651,budget=BUDGET)))


def known():
    data=read(ROOT/"roster.json")
    require(version()["local"]==data["version"]and sha(CACHE/"tasks.json")==data["public"]and
            data["protocol"]==sha(PLAN)and data["script"]==sha(__file__),"Procedure or evidence changed")
    return read(CACHE/"tasks.json")


def project(t):
    return Project.from_text(t["label"],t["files"])


def teach(i):
    start=time.monotonic()
    agent=Engineer()
    for item in known()[i::WORKERS]:
        j=item["index"]
        root=CACHE/"examples"/str(j)
        receipt=ROOT/f"learn-{j}.json"
        if receipt.exists():continue
        p=project(item)
        store=root/"memory.sqlite"
        require(not store.exists(),"Use a clean project")
        with History(store)as db:
            base=agent.sweep(db,p,limits=SearchLimits(parallel=1,checks_only=True))
            revision=db.tip
            require(not db.recall(p.name,"procedure",[]),"Prior skill")
            decision=agent.sweep(db,p,limits=SearchLimits(parallel=1,discover=True))
            after=db.tip
            output=decision.brief
            db.confirm(decision)
            state=episode(db)[1]
            candidate=output["decision"]["chosen"]
            skills=db.recall(p.name,"procedure",[])
            provenance=state["remember"][0].get("discoveries",[])
            echo=seal(root/"episode.json",dict(result=output,skills=skills,evidence=provenance,
                        edit=decision.files.get("preview/ledger.py",b"").decode()))
            audit=db.audit()
        seal(receipt,dict(from_state=revision,to=after,artifact=echo,observations=audit["depth"],skills=len(skills),
                status=output["decision"]["status"],adopted=bool(candidate),ms=decision.times["total"]))
        print(j,len(skills),bool(candidate),round(time.monotonic()-start,1),flush=True)


def inventory():
    prior=[]
    for i in range(SIZE):
        f=ROOT/f"learn-{i}.json"
        trial=read(f)
        path=CACHE/"examples"/str(i)/"episode.json"
        require(trial["artifact"]==sha(path),"Stale demonstration")
        prior.append((trial,read(path)))
    return prior


class Switched:
    def __init__(self,library,other):
        self.original=library
        self.meta=library.meta
        self.records=library.records
        self.other=other

    def suggest(self,brain,sit,phrase_view=None,recent=(),**kwargs):
        return self.original.suggest(brain,sit,phrase_view,self.other,**kwargs)


def request(item,agent,db,p,*,method="shared",amend=False,user="owner"):
    name=item["later"]
    prompt="Create "+name+".\n"+"\n".join(f"assert {name}({u}, {v}) == {v0+int(amend)}"for (u,v),v0 in item["seen"])
    session=agent.live(db,p,prompt,Settings(budget=BUDGET,new=True,method=method,language="off",
                         parallel=1,dream_steps=0),person=user)
    db.confirm(session)
    answer=session.brief
    decision=answer["decision"]
    result=decision["chosen"]
    target=result["targets"][0]if result else None
    state=episode(db)[1]["imagine"][0]
    recall=state["plans"][0]["recalled"]if state.get("plans")else []
    link=[a for a in recall if a["scope"]=="episodic"]
    evidence=dict(status=decision["status"],actual=target,link=link,performance=session.times,
                  work=answer["totals"],id=answer["episode"],tip=db.tip)
    return evidence


def use(i):
    agent=Engineer()
    snapshots=inventory()
    start=time.monotonic()
    for item in known()[i::WORKERS]:
        j=item["index"]
        receipt=ROOT/f"offers-{j}.json"
        if receipt.exists():continue
        root=CACHE/"examples"/str(j)
        p=project(item)
        record,case=snapshots[j]
        switched=Switched(agent.library,snapshots[(j+7)%SIZE][1]["skills"])
        control=Engineer(agent.mind,switched,agent.panel)
        def run(previous=False,**kw):
            if previous:
                require(key(db.recall(p.name,"procedure",[]))==key(case["skills"]),"Wrong memory")
            return request(item,agent,db,p,**kw)
        offers={}
        with History(root/"memory.sqlite")as db:
            require(db.tip==record["to"],"Unexpected history")
            offers["shared"]=run(True)
            db.rollback(record["to"])
            offers["removed"]=run(True,method="no_memory")
            db.rollback(record["to"])
            offers["foreign"]=request(item,control,db,p)
            db.rollback(record["to"])
            offers["another_project"]=request(item,agent,db,Project("other-"+p.name,p.files))
            db.rollback(record["to"])
            offers["another_person"]=run(True,user="visitor")
            db.rollback(record["to"])
            offers["changed"]=run(True,amend=True)
            db.rollback(record["from_state"])
            require(not db.recall(p.name,"procedure",[]),"Rollback retained a skill")
            offers["rollback"]=run()
            ledger=db.audit()
        with History(root/"cold.sqlite")as db:
            offers["cold"]=run()
        stamp=seal(root/"outputs.json",offers)
        seal(receipt,dict(selection=stamp,base=sha(ROOT/f"learn-{j}.json"),
                  swapped=sha(ROOT/f"learn-{(j+7)%SIZE}.json"),audit=ledger["depth"]))
        print("revisited",j,bool(offers["shared"]["actual"]),len(offers["shared"]["link"]),
               round(time.monotonic()-start,1),flush=True)


def commit():
    settings=known()
    offers={}
    for i in range(SIZE):
        submission=ROOT/f"offers-{i}.json"
        require(read(submission)["selection"]==sha(CACHE/"examples"/str(i)/"outputs.json"),"Missing prediction")
        offers[str(i)]=sha(submission)
    print(seal(ROOT/"commit.json",dict(offers=offers,n=len(settings),original=sha(ROOT/"roster.json"))))


if __name__=="__main__":
    if sys.argv[1]=="schedule":schedule()
    if sys.argv[1]=="teach":teach(int(sys.argv[2]))
    if sys.argv[1]=="use":use(int(sys.argv[2]))
    if sys.argv[1]=="commit":commit()
