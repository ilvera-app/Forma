"""Use changing observations as training pairs for the ordinary expression learner."""
from __future__ import annotations

import itertools
import random
import time
from functools import lru_cache

from .concepts import Term,Outside,same,arg,literal,execute
from .imagine import Situation,ATOMS
from .joint import Joint
from .paths import require,sha,key
from . import lab,sequence,partition,targets


def positions():
    r=random.Random(8227)
    words=[()]
    words.extend((x,)for x in (-7,-4,-3,-2,-1,0,1,2,3,4,7))
    words.extend(itertools.product(range(-3,4),repeat=2))
    while len(words)<128:
        trial=tuple(r.randint(-8,8)for _ in range(9))
        # Prefixes must be present before any longer history is introduced.
        for n in range(1,len(trial)+1):
            t=trial[:n]
            if t not in words:words.append(t)
            if len(words)==128:break
    return words


def distant():
    # Include longer sequences and different value distributions. Exclude the
    # diagnostic grading band entirely, including the previous short challenge.
    r=random.Random(71101)
    out=[]
    for j,n in enumerate((13,16,19,23,25,27,64,71,83,98,127,150,192,257,391,512)):
        mode=j%4
        if mode==0:w=tuple(r.randint(-6,6)for _ in range(n))
        elif mode==1:w=tuple(r.randint(1,8)for _ in range(n))
        elif mode==2:w=tuple(r.randint(-8,-1)for _ in range(n))
        else:w=tuple(r.randint(-1,1)for _ in range(n))
        out.append(w)
    return out


@lru_cache(maxsize=1)
def model():return Joint()


def valid(x):
    return type(x)is int and x.bit_length()<=128


def pairs(words,outputs):
    """Infer sufficient observed state, or surface an actual conflict."""
    require(len(words)==len(outputs)and all(valid(z)for z in outputs[1:]),"Unknown nonempty training response")
    seen=dict(zip(words,outputs,strict=True))
    require(len(seen)==len(words)and ()in seen,"Missing empty history experiment")
    environment={}
    one=[]
    for w,y in seen.items():
        if not w:continue
        if len(w)==1:one.append(([w[0]],y))
        if not valid(seen[w[:-1]]):continue
        pair=(seen[w[:-1]],w[-1])
        if pair in environment and environment[pair]!=y:
            return dict(conflict=dict(previous=pair[0],event=pair[1],outcomes=[environment[pair],y]))
        environment[pair]=y
    return dict(observed=[(list(x),y)for x,y in environment.items()],initial=one,empty=seen[()])


def infer(records,brain,learned=True):
    if records.get("conflict"):return None,records
    seed=records["empty"]
    nonempty=not valid(seed)
    note=dict(source=key(records),budget=1536,nonempty=nonempty,basis=brain.identity,
              learned=learned,cases=len(records["observed"]),used=0)
    if nonempty:
        candidates,work=partition.infer(Situation(records["initial"]),brain,budget=256,learned=learned)
        note.update(first=work,used=work["evaluated"])
        if not candidates:return None,note
        first=candidates[0].t.substitute([arg(14)])
    else:
        if not any(same(seed,p)for p in ATOMS):return None,{**note,"unavailable_initial":True}
        first=literal(seed)
    if len(records["observed"])<8:return None,note
    candidates,work=partition.infer(Situation(records["observed"]),brain,
                        budget=note["budget"]-note["used"],learned=learned)
    note.update(change=work,used=work["evaluated"]+note["used"])
    require(note["used"]<=note["budget"],"Exceeded repair budget")
    if not candidates:return None,note
    transition=candidates[0].t.substitute([arg(15),arg(14)])
    t=Term("from_first" if nonempty else "accumulate",(arg(0),first,transition),records.get("boundary"))
    require(t==Term.read(t.code),"Invalid transition")
    return t,note


def start(text,name,rows):
    """The observation stream may be shared across policies on one exact task."""
    require(sequence.suitable(rows),"Unsupported inputs")
    scene=[]
    words=positions()
    observed,ref=sequence.instrument(text,name,scene)(words)
    return dict(trace=scene,words=words,observed=observed,ref=ref,name=name,source=key(text),
                observation=key(rows))


def test(text,name,rows,*,practice=None,learned=True,brain=None):
    begun=time.perf_counter()
    reports=[]
    response=dict(learned=None,trace=reports,outcome="hold",reason=None,authority=None)
    try:
        practice=practice or start(text,name,rows)
        require(key(rows)==practice["observation"]and name==practice["name"] and key(text)==practice["source"],
                              "Different observation owner")
        reports.extend(practice["trace"])
        words=practice["words"]
        observed=practice["observed"]
        require(key(words)==key(positions())and len(reports)==1 and practice["ref"]==reports[0]["id"]
           and reports[0]["id"]==key({k:v for k,v in reports[0].items()if k!="id"})
           and key([[list(w)]for w in words])==key(reports[0]["calls"])
           and key(observed)==key([t["value"]if t["ran"]else None for t in reports[0]["reading"]["observed"]]),
           "Altered prefix data")
        rec=pairs(words,observed)
        if rec.get("conflict") and any(same(observed[0],x)for x in ATOMS):
            # A state observed before any event may differ from one with
            # the same reading later. Demand consistency on every later pair.
            rec=pairs(words,[None,*observed[1:]])
            rec["boundary"]=observed[0]
        term,study=infer(rec,brain or model(),learned)
        response["study"]=study
        require(term is not None,"Observed response is insufficient for a consistent update")
        response["proposal"]=term.code
        locked={}
        for w,y in [*zip(words,observed,strict=True),*((tuple(a[0]),b)for a,b in rows)]:
            if not w and not valid(y):continue
            require(valid(y) and locked.get(w,y)==y,"Contradictory earlier observation")
            locked[w]=y
        require(len(set(locked.values()))>1,"Only constant evidence")
        probes=[w for w in distant()if w not in locked]
        require(len(probes)>=8,"Insufficient independent observations")
        calls=list(locked)+probes
        results,ref=sequence.instrument(text,name,reports)(calls)
        require(len(results)==len(calls)and all(valid(y)for y in results),"Incomplete second measurement")
        require(results[:len(locked)]==list(locked.values()),"Conflicting prior observation")
        unit=targets.Unit("evaluate",("events",),term,tuple([list(w)]for w in calls))
        simulated=execute(term,unit.inputs)
        (actual,),receipt=targets.guest().evaluate([unit])
        response.update(recheck=dict(inputs=len(calls),earlier=len(locked),novel=len(probes),program=unit.text(),
                        reference=ref,observed=actual,simulated=simulated,receipt=receipt))
        require(actual and simulated,"Missing response")
        for a,b,y,w in zip(simulated,actual,results,calls,strict=True):
            if not same(a,y)or not same(b,y):
                response["counterexample"]=dict(word=w,observed=y,prediction=a,emitted=b)
                raise Outside("A replay or a challenge disagrees")
        response.update(learned=term.code,outcome="measured on these observations")
    except (ValueError,TypeError,SyntaxError,RecursionError,OverflowError,IndexError)as exc:
        response["reason"]=str(exc)[:180]
    response["ms"]=round(1000*(time.perf_counter()-begun),3)
    return response


def study(text,name,rows,*,brain=None,learned=False):
    first=sequence.experiment(text,name,rows,check_words=distant())
    if first.get("proposal")or first.get("learned"):return first
    other=test(text,name,rows,brain=brain,learned=learned)
    other["earlier"]={k:v for k,v in first.items()if k!="trace"}
    other["trace"]=first["trace"]+other["trace"]
    other["ms"]+=first["ms"]
    return other
