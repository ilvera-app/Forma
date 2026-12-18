"""Teach an operation from an observed project and use its state as hypotheses in future work."""
from __future__ import annotations

import random
import time

from . import induction,lab,motion,targets
from .concepts import Term,Outside,arg,execute,same
from .imagine import Situation
from .paths import key,sha,require,digest
from .transfer import record


def suitable(rows):
    return bool(rows)and len(rows)<=128 and all(len(args)==1 and type(args[0])is list
            and len(args[0])<=512 and all(type(x)is int and x.bit_length()<=128 for x in args[0])
            and type(v)is int and v.bit_length()<=128 for args,v in rows)


def challenge(seed=5321):
    r=random.Random(seed)
    return [tuple(r.randint(-3,3)for j in range(k))for k in range(13,29)]


def instrument(text,target,sink):
    signature=digest(text.encode())
    def observe(words):
        calls=[[list(w)]for w in words]
        (answer,),bill=lab.execute([text],target,calls,mode="exact")
        require(answer.source==signature and answer.name==target and answer.origin["mode"]=="exact"
                and key(calls)==key(answer.calls),"Measurement belongs to different code")
        receipt=dict(reading=answer.summary(),calls=calls,bill=bill)
        receipt["id"]=key(receipt)
        sink.append(receipt)
        actual=[row["value"] if row["ran"] else None for row in answer.results]
        return actual,receipt["id"]
    return observe


def experiment(text,target,rows,*,budget=256,check_words=None):
    """No AST or program-derived metadata enters induction. Proposals earn a new replay."""
    measure=[]
    output=dict(learned=None,trace=measure,outcome="hold",reason=None,authority=None)
    start=time.perf_counter()
    try:
        require(suitable(rows),"Need a single sequence of integers and an integer response")
        raw=instrument(text,target,measure)
        seed=[(args[0],y)for args,y in rows]
        m,study,trial=induction.acquire(raw,examples=seed,budget=budget)
        output.update(study=study)
        if not m:raise Outside(study["reason"])
        term=m.as_term(arg(0))
        require(term.size<=128 and term==Term.read(term.code),"Transition is too large to retain")
        output.update(proposal=term.code)
        # Re-measure every experiment together in one unaltered guest. Also test a
        # separately chosen set that had no part in constructing the hypothesis.
        previous=list(trial.known)
        later=[w for w in (challenge() if check_words is None else check_words)if w not in trial.known]
        require(len(set(later))>=8 and len(previous)+len(later)<=512,"Insufficient independent checks")
        words=previous+later
        values,witness=raw(words)
        if len(values)!=len(words)or any(type(x)is not int for x in values):
            raise Outside("The challenge did not produce all integer results")
        require(all(y==trial.known[w]for w,y in zip(previous,values[:len(previous)],strict=True)),
                    "Replay contradicts prior measurements")
        unit=targets.Unit("evaluate",("events",),term,tuple([list(w)]for w in words))
        predicted=execute(term,unit.inputs)
        (observed,),receipt=targets.guest().evaluate([unit])
        output["recheck"]=dict(inputs=len(words),earlier=len(previous),novel=len(later),program=unit.text(),
             reference=witness,observed=observed,simulated=predicted,receipt=receipt)
        if not predicted or not observed:raise Outside("Incomplete program execution")
        disagreement=[dict(word=list(w),observed=a,prediction=b,emitted=c)
                  for w,a,b,c in zip(words,values,predicted,observed,strict=True)if not same(a,b)or not same(a,c)]
        output["counterexample"]=disagreement[0]if disagreement else None
        if disagreement:raise Outside("Contradicted by an independent trial")
        require(len(set(values))>=2,"Constant observations supply no identified internal change")
        output.update(learned=term.code,outcome="measured on these observations")
    except (ValueError,TypeError,SyntaxError,RecursionError,OverflowError,IndexError)as exc:
        output.update(reason=str(exc)[:180])
    output["ms"]=round(1000*(time.perf_counter()-start),3)
    return output


def discover(collection,survey,limit,episode,person):
    from .restart import verified
    from .trajectory import study
    eligible=[j for j,v in collection.contracts.items()
              if suitable(v.examples)and verified(survey.records[j],v)]
    # Select owned, fully observed functions by amount of existing evidence.
    eligible.sort(key=lambda i:(-len(collection.contracts[i].examples),i))
    learned=[]
    records={}
    for i in eligible[:limit]:
        view=collection.contracts[i]
        trial=study(view.unit.source,view.unit.name,view.examples,learned=False)
        records[i]=dict(subject=i,owned=view.claim,report=trial)
        if not trial["learned"]:continue
        origin=dict(episode=episode,subject=i,claim=view.claim,version=view.unit.identity,
                observation=key(survey.records[i]),source=key(trial),permission=None,
                limit="A predictive hypothesis tested on the measured sequences. New uses require new evidence.")
        term=Term.read(trial["learned"])
        skill=record(Situation(view.examples),term,episode,"observed sequence update")
        skill.update(person=key(person),source=view.unit.identity,confirmation=key(origin))
        learned.append(dict(skill=skill,confirmed=origin))
    result=dict(eligible=len(eligible),attempted=len(records),confirmed=len(learned),
                claims=[dict(subject=i,name=collection.contracts[i].unit.name,
                     dimension=r["report"].get("study",{}).get("dimension",1 if r["report"]["learned"]else None),
                     family=(r["report"].get("learned")or[None])[0],
                     calls=sum(len(t["calls"])for t in r["report"]["trace"]),
                     status=r["report"]["outcome"],reason=r["report"]["reason"])for i,r in records.items()],
                authority=None)
    return learned,records,result


def adapt(sit,memories,cap,deadline=None):
    """New task. Hold the acquired motions fixed and try learning a different readout."""
    from .conservation import grounded
    if cap<1 or len(sit.rows)<3 or not all(type(y)is int for y in sit.target):return [],[],0
    slots=[i for i,c in enumerate(sit.columns)if all(type(v)is list and
                all(type(q)is int for q in v)for v in c)]
    proposals=[]
    reasons=[]
    tested=set()
    used=0
    for v in reversed(memories[-40:]):
        if not grounded(v)or v.get("relation",[None])[0]!="history":continue
        concept=Term.read(v["relation"])
        require(concept.identity==v["id"],"Changed state relation")
        if concept.args!=(arg(0),):continue
        m=motion.unpack(concept.atom)
        for k in slots:
            if used>=cap or (deadline and time.monotonic()>deadline):return proposals,reasons,used
            if (m.tag,k)in tested:continue
            tested.add((m.tag,k))
            used+=1
            try:
                new=induction.project(m,zip(sit.columns[k],sit.target,strict=True))
                if not new or new.tag==m.tag:continue
                term=motion.compact(new).as_term(arg(k))
                if term.size>128:continue
            except Outside:continue
            proposals.append(term.code)
            reasons.append(dict(scope="new projection of previous state",source=v["ancestry"],prior=v["id"],
                  roles=[k],dimension=m.width,observations=len(sit.rows),plan=term.identity,
                  response=key([new.readout,new.scale]),verified_here=False,authority=None))
    return proposals,reasons,used
