"""A teacher buys observations, a student discovers a constraint and an independent judge checks it."""
from __future__ import annotations

from collections import Counter,defaultdict
from dataclasses import dataclass
from pathlib import Path
import sys
import time

import numpy as np
from forma import coach,education,reliability
from forma.joint import Joint,QUESTIONS
from forma.reliability import Relation,Notebook,describe,transfer
from forma.paths import read,key,digest,require,sha,seal,save,canonical,HOME,MODELS,STATE

ROOT=HOME/"results"/"reflection"
POOL=STATE/"reflection"
PLAN=Path(__file__).with_name("REFLECTION.md")
CAPS=(24,96,384)
SEED=11683
MAIN=96


@dataclass
class Forecast:
    label:int
    group:str
    size:int
    features:np.ndarray
    token:str


def observable(model,question,examples):
    views=[]
    for i,example in enumerate(examples):
        data=model.read(question,example.x)
        tag=key((example.group,question,i,digest(example.x.tobytes())))
        views.append(Forecast(i,example.group,len(example.x),describe(data.p),tag))
    return views


def priorities(views,budget,seed,method):
    """Match the revealed number of complete decisions and alternatives exactly."""
    rng=np.random.default_rng(seed)
    menu={}
    for i in rng.permutation(len(views)):
        candidate=views[int(i)]
        menu.setdefault(candidate.group,candidate)
    offered=list(menu.values())
    if method=="all":return list(views)
    if method=="random":return offered[:budget]
    require(method=="student","Unexpected teacher")
    buckets=defaultdict(list)
    for x in offered:buckets[x.size].append(x)
    picked=[]
    for i,allocation in enumerate(offered[:budget]):
        pool=buckets[allocation.size]
        # Alternate very low versus high total predicted support, and strong ambiguity.
        def anticipated(item):
            f=item.features
            if i%3==0:return -f[1]
            if i%3==1:return f[1]
            return f[4]
        j=max(range(len(pool)),key=lambda j:anticipated(pool[j]))
        picked.append(pool.pop(j))
    require(len(set(a.group for a in picked))==len(picked),"Repeated information group")
    return picked


def lesson(views,observations):
    memory=Notebook()
    for x in views:
        row=observations[x.label]
        require(row.group==x.group and row.size==x.size,"Answer detached from forecast")
        memory.ingest(identity=x.token,group=x.group,total=float(row.y.sum(dtype="d")),size=x.size,origin="fit")
    return memory


def pins():
    return dict(model=sha(MODELS/"whole.npz"),script=sha(__file__),engine=sha(reliability.__file__),
           observer=sha(coach.__file__),decision=sha(education.__file__),registered=sha(PLAN))


def prepare():
    started=time.perf_counter()
    model=Joint()
    before=pins()
    bank,info=coach.inventory()
    schedules={}
    features={}
    practice={}
    costs={}
    for j,q in enumerate(QUESTIONS):
        views=observable(model,q,bank[q])
        frame=np.stack([m.features for m in views])
        features[q]=np.r_[frame.mean(axis=0),frame.std(axis=0)]
        acts={}
        for budget in CAPS:
            lists={s:priorities(views,budget,SEED+j,s)for s in ("student","random")}
            require([v.size for v in lists["student"]]==[v.size for v in lists["random"]],"Unmatched effort")
            for name,data in lists.items():acts[name+str(budget)]=data
        acts["unlimited"]=views
        practices={}
        for student,plans in acts.items():
            state=lesson(plans,bank[q])
            snap=state.checkpoint()
            require(Notebook.reopen(snap).current()==state.current(),"Failed replay")
            filename=POOL/"books"/f"{student}-{q}.json"
            schedules.setdefault(student,{})[q]=state.current()
            costs.setdefault(student,{})[q]=dict(decisions=len(plans),alternatives=sum(p.size for p in plans),
                relation=state.current().label,groups=len(state.groups),book=seal(filename,snap))
        print(q,[(a,schedules[a][q].label)for a in ("student96","random96","unlimited")],flush=True)
    derived={}
    for q in QUESTIONS:
        other={k:v for k,v in schedules["student96"].items()if k!=q}
        require(q not in other,"Question was its own example")
        data={"query":features[q],**{k:features[k]for k in other}}
        rel,ex=transfer(data,other)
        schedules.setdefault("foreign",{})[q]=rel
        derived[q]=dict(relation=rel.label,neighbors=ex)
    for label,conditional in [("old",Relation()),("simple",Relation(True,True))]:
        schedules[label]={k:conditional for k in QUESTIONS}
    require(before==pins(),"Unstable examples")
    mapping={label:{q:h.__dict__ for q,h in group.items()}for label,group in schedules.items()}
    roster=sorted({r.group for samples in bank.values()for r in samples})
    receipt=seal(ROOT/"committed.json",dict(source=before,practice=info,schedules=mapping,costs=costs,
           transfer=derived,teacher_seed=SEED,subjects=seal(POOL/"subjects.json",roster),primary=MAIN))
    print("sealed",receipt,round(time.perf_counter()-started,2),flush=True)


def proof():
    """Test arithmetic and the conditions needed for the non-degradation argument."""
    rng=np.random.default_rng(SEED)
    recorded=0
    outside=Counter()
    tolerances=[]
    for n in (1,2,3,7,18,81,355,1024):
        for law in (Relation(),Relation(True),Relation(False,True),Relation(True,True)):
            for kind in (0,1,2,3):
                for i in range(150):
                    p=rng.random(n)
                    if kind==1:p*=1/n
                    if kind==2:p[:]=i%2
                    if kind==3:p=p**4
                    target=np.zeros(n)
                    count=[min(1,n),0,int(rng.integers(1,n+1))][i%3]
                    target[rng.choice(n,count,replace=False)]=1
                    revised=law.read(p)
                    require(law.accepts(revised.sum())and min(revised)>=0 and max(revised)<=1,"Infeasible")
                    require(np.allclose(law.read(revised),revised,atol=1.e-9)and
                            np.all(np.diff(revised[np.argsort(p)])>=-1.e-9),"Order reversal or unstable")
                    loss=float(np.sum((p-target)**2)-np.sum((revised-target)**2))
                    if law.accepts(target.sum()):
                        recorded+=1
                        residue=loss-float(np.dot(revised-p,revised-p))
                        tolerances.append(residue)
                        require(residue>=-1.e-7,"Projection increased error in scope")
                    else:
                        outside["all"]+=1
                        outside["worse"]+=int(loss<-1.e-8)
    memory=Notebook(support=12)
    for i in range(12):
        memory.ingest(identity=key(i),group=str(i),size=3,total=1,origin="observed")
    require(memory.current()==Relation(True,True),"No pattern learned")
    snapshot=memory.checkpoint()
    for duplicate in (True,False):
        try:memory.ingest(identity=key(0) if duplicate else key("dream"),group="example",size=5,total=0,
                      origin="fit"if duplicate else "simulation")
        except ValueError:pass
        else:raise AssertionError("Invalid source accepted")
    require(snapshot==memory.checkpoint(),"Invalid observation changed memory")
    a=memory.ingest(identity=key("1"),group="other",size=3,total=2,origin="observed")
    b=memory.ingest(identity=key("2"),group="another",size=3,total=0,origin="observed")
    require(a["refuted"]and a["now"]=="at least one"and b["refuted"]and b["now"]=="open" and
            Notebook.reopen(snapshot).current().label=="one","Failed revision")
    print(recorded,dict(outside),min(tolerances))
    seal(ROOT/"arithmetic.json",dict(in_scope=recorded,wrong_scope=outside,smallest_residual=min(tolerances),
             restored=True,rejected=2,source=pins(),updates=[a,b]))


if __name__=="__main__":
    if sys.argv[1]=="prepare":prepare()
    if sys.argv[1]=="proof":proof()
