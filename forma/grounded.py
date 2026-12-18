"""Experimental knowledge for deterministic resettable devices with bit-valued sensors."""
import itertools
import random

from . import agency, dynamics as d
from .paths import key, require
from .world import Scene


def combine(parts):
    """Compile the reachable joint states of predicted observations, without a hidden-state map."""
    if len(parts)==1:
        return parts[0]
    queue=[(0,)*len(parts)]
    index={queue[0]:0}
    out,edges=[],[]
    for state in queue:
        out.append(sum(m.output[q]<<i for i,(m,q) in enumerate(zip(parts,state))))
        row=[]
        for a in range(parts[0].width):
            after=tuple(m.transitions[q][a] for m,q in zip(parts,state))
            if after not in index:
                if len(queue)>=512:
                    return None
                index[after]=len(queue)
                queue.append(after)
            row.append(index[after])
        edges.append(tuple(row))
    return d.Dynamics(tuple(out),tuple(edges))


def select(student, rng, preference, control):
    """Compete local alias checks against exploratory paths and predicted goal effects."""
    reader=student.reader
    choices=list(itertools.islice(student.challenges(2),4))
    for _ in range(4):
        path=tuple(rng.choices(student.alphabet,k=rng.randint(3,12)))
        if path not in reader.responses:
            choices.append(path)
    if not choices:
        return None
    def score(x):
        y=student.model.forecast(x)
        impact=float(preference is not None and preference==y)
        # A long extrapolation competes with a cheap, close check of a state merge.
        explore=min(1.,len(x)/10)
        value=control["exploration"]*explore+control["verify"]*(impact+1-explore)
        return value+.32*rng.random()
    return max(choices,key=score)


def learn(project,revision,width,bits,observe,budget,preference,*,mode="live",prior=None,seed=1):
    """Acquire one additional budget. Only observations in this exact scope may be reused."""
    require(mode in ("whole","split","goal","live"),"Unknown learning mode")
    require(1<=bits<=8 and 0<=preference<2**bits,"Unknown sensor interface")
    scope=dict(project=project,revision=revision,width=width,bits=bits,mode=mode)
    old=unpack(prior,scope) if prior else {}
    records=old.get("records",[])
    rng=random.Random(key([seed,len(records)]))
    def checked(x):
        y=d.effect(observe(x))
        require(y<2**bits,"Unexpected sensor value")
        return y
    instrument=d.Instrument(width,checked,revision,len(records)+budget)
    instrument.responses={d.word(x,width):d.effect(y) for x,y in records}
    require(len(instrument.responses)==len(records),"Duplicate history")
    person=agency.Character(old.get("person"))
    fixed=agency.Character().control()
    count=1 if mode=="whole" else bits
    dims=list(old.get("dimensions",[[] for _ in range(count)]))
    metrics=[]
    previous=[None]*count
    def project_value(y,i):
        return y if mode=="whole" else (y>>i)&1
    # Round-robin access to one shared instrument. A query always updates all sensors.
    turn=0
    while instrument.cost<instrument.budget:
        i=turn%count
        turn+=1
        limit=min(instrument.budget,instrument.cost+24)
        view=d.Instrument(width,lambda x:project_value(instrument(x),i),revision,limit)
        view.responses={x:project_value(y,i) for x,y in instrument.responses.items()}
        s=d.Student(view,dimensions=dims[i])
        target=project_value(preference,i) if mode in ("goal","live") else None
        begin=instrument.cost
        try:
            s.close()
            s.reconcile()
            while instrument.cost<limit:
                control=person.control() if mode=="live" else fixed
                path=select(s,rng,target,control)
                if path is None:
                    break
                expected=s.model.forecast(path)
                actual=view(path)
                wrong=actual!=expected
                impact=float(target==expected)
                person.feel(agency.Experience(min(1.,len(path)/10),float(wrong),
                        1/(1+len(s.access)),impact,1.,float(not wrong),obstruction=float(wrong)))
                metrics.append([i,path,expected,actual,control["exploration"],control["verify"]])
                if wrong:
                    s.split(path,"failed local forecast")
                    s.reconcile()
        except d.Exhausted:
            pass
        dims[i]=s.dimensions
        if s.model is not None:
            previous[i]=s.model
        if instrument.cost==begin:
            break
    # Include evidence acquired by the last sensor in every model. No more queries.
    for i in range(count):
        view=d.Instrument(width,lambda x:None,revision,instrument.cost)
        view.responses={x:project_value(y,i) for x,y in instrument.responses.items()}
        s=d.Student(view,dimensions=dims[i])
        s.learn(method="stream")
        if s.model is not None:
            previous[i]=s.model
        dims[i]=s.dimensions
    parts=previous
    model=combine(parts) if all(parts) else None
    conflicts=[x for x,y in instrument.responses.items() if not model or model.forecast(x)!=y]
    knowledge=dict(scope=scope,records=instrument.transcript()["observations"],
            person=person.memory(),dimensions=dims,parts=[m.pack() if m else None for m in parts],
            conflicts=len(conflicts),first=next(iter(conflicts),None),probes=metrics,steps=instrument.events,
            added=instrument.cost-len(records),preference=preference,parent=prior["content"] if prior else None)
    scene=Scene(key([scope,knowledge["parent"],seed,budget,preference]),project,revision,"bit-forecast-v1")
    goal=scene.relate("preferred observation","intent",dict(target=preference))
    evidence=scene.relate("reset observations","experience",dict(hash=key(knowledge["records"])))
    scene.relate("predictive knowledge","hypothesis",knowledge,dict(evidence=evidence,goal=goal))
    return scene.publish()


def unpack(snapshot,scope):
    Scene.verify(snapshot)
    rows=[n for n in snapshot["nodes"].values() if n["relation"]=="predictive knowledge"]
    require(len(rows)==1 and rows[0]["origin"]=="hypothesis","Ambiguous model")
    k=rows[0]["detail"]
    require(k["scope"]==scope and snapshot["scope"]["project"]==scope["project"]
            and snapshot["scope"]["revision"]==scope["revision"],"Knowledge outside source scope")
    require(key(k["records"])==snapshot["nodes"][rows[0]["roles"]["evidence"]]["detail"]["hash"],
            "Evidence changed")
    return k


def restore(snapshot,scope):
    k=unpack(snapshot,scope)
    model=combine([d.Dynamics.restore(p) for p in k["parts"]]) if all(k["parts"]) else None
    errors=sum(not model or model.forecast(x)!=y for x,y in k["records"])
    require(errors==k["conflicts"],"Invalid conflict count")
    return k,model


def propose(model,conflicts,start,needs,limit=5):
    if model is None or conflicts:
        return dict(plan=None,unresolved="Incomplete or contradicted knowledge")
    return d.policy(model,[start],needs,range(model.width),limit=limit)
