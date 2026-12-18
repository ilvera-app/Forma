"""Reopen a conflicting goal, revise its boundaries and replay the recorded reasons."""
from __future__ import annotations

from pathlib import Path
import tempfile
import numpy as np
from forma import agenda
from forma.agency import Character,goal
from forma.engine import Engineer,Settings
from forma.history import History
from forma.paths import HOME,STATE,read,sha,key,require,save
from forma.life import rethink,episode
from forma.project import Project
from forma.walkthrough import EXAMPLE
from forma.sweep import SearchLimits


def focus(history,name):
    return [q for q in history.recall(name,"prospective",[])if q.get("status","active")=="active"]


def test_reopen():
    name="now"
    engine=Engineer()
    p=Project.scan(EXAMPLE,name)
    with tempfile.TemporaryDirectory(dir=STATE)as root:
        path=Path(root)/"test.sqlite"
        with History(path,inherit=False)as memory:
            prior=engine.work(memory,p,"Fix charge. Keep billable unchanged.",protected=("ferry/wait.py",))
            d=prior.brief["decision"]
            require(d["status"]=="hold"and not d["chosen"]and d["permission"]is None,"Protected choice escaped")
            declarations=d["counterexamples"]
            require(declarations[0]["claim"]["name"]=="billable"and declarations[0]["protected"]
                    and declarations[1]["claim"]["name"]=="invoice" and declarations[1]["dependency"]
                    and declarations[1]["claim"]["observed"]==35 and declarations[1]["claim"]["expected"]==15,
                    "Unexplained discrepancy")
            before=memory.tip
            first=focus(memory,name)
            marker=first[0]["question"]
            require("billable"in marker and "protected" in marker,"No follow-up")
            revised=engine.work(memory,p,"Fix charge and billable.")
            require(revised.brief["decision"]["status"]=="checked preview","No new option")
            changed=memory.tip
            require(all(q["question"]!=marker for q in focus(memory,name)),"Question leaked into new task")
            active=memory.recall(name,"prospective")
            require(any(q.get("status")=="shelved"and q["question"]==marker for q in active),"Past question lost")
            next_result=rethink(memory,p,engine,limit=1)
            require(next_result.brief["brief"]!=marker,"Worked on the wrong task")
            after=memory.tip
        with History(path,inherit=False)as memory:
            require(memory.tip==after and memory.confirm(revised),"Could not reopen decision")
            require(all(q["question"]!=marker for q in focus(memory,name)),"Wrong recalled question")
            memory.rollback(before)
            require(key(focus(memory,name))==key(first),"Question unavailable after restore")
            current=rethink(memory,p,engine,limit=1)
            require(current.brief["brief"]==marker,"Wrong historical focus")
            audit=memory.audit()
    return dict(blocked=d["reasons"],revised=True,historical=True,earlier=before,later=changed,
                audited=audit["depth"],source_unchanged=Project.scan(EXAMPLE,name).revision==p.revision)


def test_scopes():
    rng=np.random.default_rng(1083)
    p=Project.from_text("question",{"a.py":"# 0\n"})
    pool=[]
    count=0
    for i in range(500):
        person=str(int(rng.integers(10)))
        if i%7==0:
            p=Project.from_text("question",{"a.py":f"# {i}\n"})
        context=agenda.frame(p,str(i),person,[("a.py",str(i%3))],key(i%4))
        a=Character()
        new=[goal(f"Would change {j} help?",str(i),str(i),.5)for j in range(int(rng.integers(1,6)))]
        state=agenda.update(a,context,pool,new)
        require(len(state.focus)==len(new)and len(state.queue)<=48,"Lost new goal")
        for t in state.focus:
            require(t["source"]==str(i) and t["context"]==context,"Stale task")
            count+=1
        question=state.focus[0]
        updated=agenda.update(a,context,state.queue,new,worked=question["id"])
        require(next(v for v in updated.focus if v["id"]==question["id"])["cost"]==2,"Repetition never decayed")
        pool=updated.queue
    return dict(changes=500,questions=count,people=10,cap=48)


def test_discovery():
    engine=Engineer()
    p=Project.scan(HOME/"examples/stockroom","inventory")
    with tempfile.TemporaryDirectory(dir=STATE)as root,History(Path(root)/"test.sqlite")as memory:
        a=engine.sweep(memory,p,limits=SearchLimits(parallel=1,learn_changes=True))
        require(a.brief["decision"]["chosen"]and b"+="in a.files["proposal.patch"],"Broken stockroom preview")
        b=rethink(memory,p,engine)
        result=engine.work(memory,p,"Repair units_received.",settings=Settings(learn_changes=True),force=True)
        require(not result.brief["decision"].get("permission"),"No effect allowed")
        c=rethink(memory,p,engine)
        return dict(inspection=a.brief["decision"]["status"],first=b.brief["decision"]["reason"],
                    directed=result.brief["decision"]["status"],second=c.brief["decision"]["reason"],
                    audit=memory.audit()["depth"])


if __name__=="__main__":
    result=dict(rotation=test_scopes(),switch=test_reopen(),inspection=test_discovery())
    print(result,flush=True)
    save(HOME/"results/history/questions.json",result)
