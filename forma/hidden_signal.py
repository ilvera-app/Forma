"""An internal binary signal synthesized from action history. No state labels or graph supplied."""
import random
from itertools import product
from . import factored_memory as fm,coordinates,dynamics as d
from .paths import key,require


def program(parts):
    return [dict(cut=s.cut,shape=s.th.shape,
                 independent=len(s.th.assumptions)==s.width,driver=bool(s.driver),
                 rules=[[q,y,a,r]for (q,y,a),r in sorted(s.answer.items()) if y>=0],
                 signal=[s.answer[i,-1,-1] for i in range(len(s.th.switches))]) for s in parts]


def acquire(observe,source,preference,seed,*,budget=384,actions=2000,mode="signal",maximum=9,prior=None):
    """Cold or resumed acquisition. All prefixes of a diagnostic sequence cost real measurements."""
    require(mode in ("signal","static","no_probe"),"Unknown mode")
    require(not prior or (prior["source"]==source and prior["mode"]==mode and
            prior["digest"]==key({k:v for k,v in prior.items() if k!="digest"})),"Invalid prior")
    old=prior.get("records",[]) if prior else []
    def checked(x):
        if reader.events+len(x)>actions:raise coordinates.StopActions
        y=d.effect(observe(x))
        require(y<4,"Expected a four-symbol display")
        return y
    reader=d.Instrument(3,checked,source,len(old)+budget)
    reader.responses={d.word(x,3):d.effect(y) for x,y in old}
    require(len(reader.responses)==len(old),"Duplicate measurements")
    rng=random.Random(seed)
    model=None
    learned=None
    spaces={}
    parts=[]
    refinements=[]
    probes=[]
    def check(x):
        for j in range(1,len(x)+1):
            t=x[:j]
            if model.forecast(t)!=reader(t):return True
        return False
    def candidate(cut,driver=None,solo=False):
        driver_id=(driver.cut,driver.th.shape,tuple(driver.answer.items())) if driver else None
        name=(cut,driver_id,solo)
        if name not in spaces:
            spaces[name]=fm.Space(cut,3,maximum,driver=driver,solo=solo)
        s=spaces[name]
        return s if s.fit(reader.responses) else None
    def select():
        if mode!="static":
            for cut in ranked:
                driver=candidate(cut,solo=True)
                if driver:
                    for alt in ranked:
                        if alt==cut:continue
                        other=candidate(alt,driver)
                        if other:return [driver,other]
        pair=[]
        for cut in ranked:
            s=candidate(cut)
            if s:pair.append(s)
            if len(pair)==2:return pair
        return []
    try:
        for n in range(5):
            for x in product(range(3),repeat=n):reader(x)
        ranked=fm.cuts(reader)
        while reader.cost<=reader.budget:
            parts=select()
            if len(parts)<2:break
            assignments=[s.answer for s in parts]
            model=fm.compose(parts,assignments)
            require(all(model.forecast(x)==y for x,y in reader.responses.items()),"Inconsistent composition")
            learned=program(parts)
            refinements.append(dict(cost=reader.cost,states=len(model),shapes=[s.th.shape for s in parts],
                                    driver=bool(parts[1].driver),cuts=[s.cut for s in parts]))
            if reader.cost==reader.budget:break
            questions=[]
            if mode!="no_probe":
                for i,s in enumerate(parts):
                    for alt in s.th.alternatives(s.answer,limit=5)[1:]:
                        query=assignments.copy()
                        query[i]=alt
                        diff=model.difference(fm.compose(parts,query))
                        if diff:questions.append(diff)
            failed=False
            for x in sorted(set(questions),key=lambda t:(len(t),t)):
                probes.append(x)
                if check(x):
                    failed=True
                    break
            if failed:continue
            todo=[x+(a,) for x in model.access.values() for a in range(3)
                  if x+(a,) not in reader.responses]
            rng.shuffle(todo)
            while reader.cost<reader.budget:
                x=todo.pop() if todo else tuple(rng.choices(range(3),k=rng.randint(6,11)))
                if x in reader.responses:continue
                if check(x):break
    except (coordinates.StopActions,d.Exhausted):pass
    finally:
        for s in spaces.values():s.close()
    conflicts=sum(not model or model.forecast(x)!=y for x,y in reader.responses.items())
    out=dict(source=source,mode=mode,records=reader.transcript()["observations"],steps=reader.events,
             added=reader.cost-len(old),conflicts=conflicts,model=model.pack() if model else None,
             refinements=refinements,probes=probes,timeouts=sum(s.timeout for s in spaces.values()),
             program=learned,parent=prior.get("digest") if prior else None)
    return dict(out,digest=key(out))
