"""Use a learned distinction for acceptance, synthesis of a continuation and differential testing."""
from __future__ import annotations

from collections import Counter,deque
from functools import lru_cache
import random
import sys
import time
import fnmatch
from pathlib import Path
from statistics import median

from .future_inputs import REPORT,PROTOCOL,OUTPUT,CHARS,BUDGET
from forma.dynamics import Dynamics,Instrument,Student
from forma.paths import read,save,sha,key,require,seal,canonical,atomic
from forma import dynamics

ORDS=range(len(CHARS))
METHODS=("demonstrated","uniform","alone","initial","suffix","lookup","source")


def symbols(text,alphabet=CHARS):
    return tuple(alphabet.index(x)for x in text)


def as_text(seq,alphabet=CHARS):
    return "".join(alphabet[x]for x in seq)


def normalize(m,alphabet):
    # Align action ordinals for comparison across interfaces. The learner had no token strings.
    if not m:return None
    ids=symbols(CHARS,alphabet)
    return Dynamics(m.output,tuple(tuple(row[i]for i in ids)for row in m.transitions))


def pins():
    m=read(REPORT/"manifest.json")
    require(m["learner"]==sha(dynamics.__file__)and m["contract"]==sha(PROTOCOL)
            and m["cost"]==BUDGET and m["labels"]==CHARS,"Changed experiment")
    return m,dict(data=sha(REPORT/"manifest.json"),policy=sha(__file__))


def learn(item):
    rng=random.Random(item["seed"])
    order="".join(rng.sample(CHARS,len(CHARS)))
    given=symbols(item["accepted"],order)
    def respond(t):
        return int(fnmatch.fnmatchcase(as_text(t,order),item["pattern"]))
    def describe(m):
        return normalize(m,order).pack()if m else None
    predictions={}
    for method in METHODS[:3]:
        start=time.perf_counter()
        source=Instrument(len(order),respond,item["uid"],BUDGET)
        student=Student(source)
        m=student.learn("uniform"if method=="uniform"else"adaptive",item["seed"],depth=2,
                         examples=[given]if method!="alone"else [])
        # Convert the machine to a common enumeration only after learning.
        predictions[method]=dict(ms=1000*(time.perf_counter()-start),cost=source.cost,events=source.events,
              states=len(m)if m else 0,evidence=key(source.transcript()),summary=student.summary(),model=describe(m))
        if method=="demonstrated":
            predictions["initial"]=dict(model=describe(student.initial),cost=student.changed[0]["cost"])
    return dict(uid=item["uid"],decisions=predictions)


def predict():
    m,lock=pins()
    seal(REPORT/"policy.json",lock)
    out={}
    started=time.perf_counter()
    for i,rec in enumerate(m["targets"]):
        file=OUTPUT/(rec["uid"]+".json")
        if not file.exists():
            atomic(file,canonical(dict(learn(rec),source=lock)))
        row=read(file)
        require(row["uid"]==rec["uid"]and row["source"]==lock,"Old hypothesis")
        out[rec["uid"]]=sha(file)
        if i%10==0:print("predicted",i+1,round(time.perf_counter()-started,2),flush=True)
    require(pins()[1]==lock,"Changed implementation")
    seal(REPORT/"submitted.json",dict(pins=out,profile=lock))
    print("sealed",len(out),flush=True)


def reference(pattern):
    """Independent two-wildcard nondeterministic language, determinized only on demand."""
    count=len(pattern)
    def close(indices):
        states=set(indices)
        for i in range(count):
            if i in states and pattern[i]=="*":states.add(i+1)
        return tuple(sorted(states))
    def advance(states,c):
        found=set()
        for i in states:
            if i==count:continue
            if pattern[i]=="*":found.add(i)
            elif pattern[i]in ("?",c):found.add(i+1)
        return close(found)
    q=close([0])
    todo=deque([q])
    reached={q:0}
    out=[]
    rows=[]
    while todo:
        q=todo.popleft()
        out.append(int(count in q))
        row=[]
        for c in CHARS:
            after=advance(q,c)
            if after not in reached:
                reached[after]=len(reached)
                todo.append(after)
            row.append(reached[after])
        rows.append(tuple(row))
    return Dynamics(tuple(out),tuple(rows))


def minimum(m,q):
    todo=deque([(q,())])
    seen={q}
    while todo:
        state,letters=todo.popleft()
        if m.output[state]:return letters
        for a,b in enumerate(m.transitions[state]):
            if b not in seen:
                todo.append((b,letters+(a,)))
                seen.add(b)
    return None


def tasks(item,m):
    rng=random.Random(93811+item["seed"])
    seen={()}
    demo=symbols(item["accepted"])
    seen.update(demo[:i]for i in range(len(demo)+1))
    # Sample prefixes independently of the models and demonstration.
    while len(seen)<96:
        w=tuple(rng.choices(ORDS,k=rng.randint(1,12)))
        seen.add(w)
    return sorted(seen)


def coverage(actual,pred,prefixes):
    right={q:minimum(actual,q)for q in range(len(actual))}
    plans={q:minimum(pred,q)for q in range(len(pred))}if pred else {}
    stats=Counter()
    for prefix in prefixes:
        q=actual.advance(prefix)
        needed=right[q]
        proposal=plans[pred.advance(prefix)]if pred else None
        stats["n"]+=1
        stats["active"]+=int(bool(needed))
        if not pred:continue
        if proposal is not None and not actual.forecast(proposal,q):
            stats["invalid"]+=1
        good=(proposal is None and needed is None or proposal is not None and needed is not None
              and len(proposal)==len(needed)and actual.forecast(proposal,q))
        stats["correct"]+=int(good)
        if needed:stats["active_correct"]+=int(good)
    return dict(stats)


def assessment(item,record):
    actual=reference(item["pattern"])
    native=0
    for q,prefix in actual.access.items():
        for a in [(),*((t,)for t in ORDS)]:
            seq=prefix+a
            require(bool(actual.forecast(seq))==fnmatch.fnmatchcase(as_text(seq),item["pattern"]),
                    "Source contradicts wildcard semantics")
            native+=1
    sample=item["accepted"]
    suffix=("*"+sample[sample.rindex("."):]) if "."in sample else sample
    models={k:Dynamics.restore(v["model"])if v["model"]else None for k,v in record["decisions"].items()}
    models.update(lookup=reference(sample),suffix=reference(suffix),source=actual)
    cases=tasks(item,actual)
    scores={}
    for name,p in models.items():
        difference=actual.difference(p)if p else None
        if difference is not None:
            require(actual.forecast(difference)==int(fnmatch.fnmatchcase(as_text(difference),item["pattern"])),
                    "False counterexample")
        original=record["decisions"].get(name,{})
        scores[name]=dict(correct=p is not None and difference is None,states=len(p)if p else 0,
            difference=as_text(difference)if difference is not None else None,goals=coverage(actual,p,cases),
            calls=original.get("cost"),events=original.get("events"),ms=original.get("ms"),
            conflicts=original.get("summary",{}).get("remaining_conflicts"))
    return dict(uid=item["uid"],project=item["project"],native=native,scores=scores),models



def changes(previous,new):
    a=previous["source"]
    b=new["source"]
    correct=a.difference(b)
    verdicts={}
    for name in METHODS:
        x,y=previous[name],new[name]
        if x is None or y is None:
            verdicts[name]=dict(correct=False)
        else:
            d=x.difference(y)
            passed=(correct is None and d is None or correct is not None and d is not None
                    and len(d)==len(correct)and a.forecast(d)!=b.forecast(d))
            verdicts[name]=dict(correct=passed,example=None if d is None else as_text(d))
    return dict(correct=None if correct is None else as_text(correct),methods=verdicts)


def judge():
    m,lock=pins()
    submission=read(REPORT/"submitted.json")
    require(submission["profile"]==lock,"Forecast changed")
    scores=[]
    pairs=[]
    previous=None
    for target in m["targets"]:
        uid=target["uid"]
        f=OUTPUT/(uid+".json")
        require(submission["pins"][uid]==sha(f),"Altered answer")
        result,models=assessment(target,read(f))
        scores.append(result)
        if previous:pairs.append(changes(previous,models))
        previous=models
    summary={}
    for name in METHODS:
        selection=[r["scores"][name]for r in scores]
        total=Counter()
        for r in selection:
            total.update(r["goals"])
        values=dict(exact=sum(s["correct"]for s in selection),
              overfit=sum(s["conflicts"]==0 and not s["correct"]for s in selection),
              completion=dict(total),shortest_differences=sum(r["methods"][name]["correct"]for r in pairs))
        for k in ("ms","calls","events","states"):
            v=[s[k]for s in selection if s[k]is not None]
            if v:values[k]=dict(median=median(v),total=sum(v))
        summary[name]=values
        print(name,values["exact"],total["active_correct"],total["active"],values["shortest_differences"])
    save(REPORT/"outcomes.json",dict(summary=summary,results=scores,pairs=pairs,policy=lock,
                submitted=sha(REPORT/"submitted.json"),native=sum(x["native"]for x in scores),tasks=len(scores),
                scope="declared two wildcard language only, not project ignore semantics"))


if __name__=="__main__":
    for job in sys.argv[1:]:
        {"predict":predict,"judge":judge}[job]()
