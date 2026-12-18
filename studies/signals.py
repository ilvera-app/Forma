"""Causal removal at identical pre-decision state, with visible outcomes only."""
from __future__ import annotations

import sys,time,math
from pathlib import Path
from collections import Counter
import itertools
import numpy as np

from .retest import BASE,PUBLIC,RESERVED
from forma import agency,deliberate
from forma.agency import TENDENCIES,Character,Experience,calibrate,self_estimate
from forma.deliberate import imagine,register
from forma.world import Scene
from forma.concepts import Term,same
from forma.mind import Mind
from forma.engine import Engineer
from forma.intent import Goal
from forma.transfer import phrase
from forma.requirements import read_limits,obligations
from forma.targets import guest,Unit
from forma.paths import read,key,digest,require,sha,seal,atomic,canonical,HOME,MODELS,STATE,save

REPORT=HOME/"results"/"signals"
POOL=STATE/"signals"
JOBS=4
NAMES=tuple(TENDENCIES)
LABELS=("normal",*NAMES,"silent","fixed")
CAP=320


def profile():
    return dict(code={p:sha(HOME/"forma"/(p+".py"))for p in ("agency","engine","world","quality","deliberate",
        "transfer","construct","requirements","concepts","mind","joint","imagine","perception","targets","reason")},
        models={p:sha(MODELS/p)for p in ("whole.npz","generalize.npz","whole-concepts.npz","binding.npz",
                "effect-words.npz","observers-code-50.npz")},script=sha(__file__),budget=CAP,
        data=sha(PUBLIC),plan=sha(Path(__file__).with_name("SIGNALS.md")))


def question(agent,t,character,outlook):
    name=t["name"]
    inputs=t["rows"]
    goal=Goal(name,"proposed/"+name+".py",tuple(f"x{i}"for i in range(len(inputs[0][0]))),inputs,
              [dict(kind="public",source=key(t))]*len(inputs),assisted=True)
    words=t["prompt"]
    vector=phrase(words)
    reading=read_limits(words)
    hard=obligations(reading)
    forecast=self_estimate(outlook,"fit")["estimated"]
    character.feel(Experience(1.,.5,.5,.75,forecast,None))
    choices={}
    for label in LABELS:
        muted=()if label in ("normal","fixed")else NAMES if label=="silent"else(label,)
        state=Character(character.memory(),muted)
        controls=state.control(maximum=CAP)
        if label=="fixed":
            controls.update(attempts=CAP,exploration=.5,verify=.5,innovation=.5)
        start=time.perf_counter()
        board=imagine(goal,agent.mind,agent.library,None,words,vector,controls,
                  "signals",agent.panel,None,[],maximum=6,requirements=hard,readings=reading)
        scene=Scene("control",key(t),goal.identity,agent.mind.identity)
        brief=scene.relate("request","source",dict(statement=words))
        register(scene,brief,board)
        proposal=board.options[0]if board.options else None
        require(board.search.evaluated<=CAP,"Overspend")
        choices[label]=dict(program=proposal.program if proposal else None,term=proposal.term.code if proposal else None,
             steps=board.search.evaluated,options=len(board.options),control=controls,
             timing=1000*(time.perf_counter()-start))
    base=choices["normal"]
    observed=int(base["program"]is not None)
    felt=character.feel(Experience(1.,0.,min(1.,base["options"]/6.),.75,forecast,observed,
                                     obstruction=1.-observed,chance_to_learn=.85))
    after=calibrate(outlook,"fit",forecast,observed)
    return dict(id=t["id"],source=key(t),entry=name,params=goal.names,results=choices,
                signals=felt,memory=character.memory(),diary=after)


def predict(shard):
    politics=profile()
    agent=Engineer()
    profile_before=seal(REPORT/f"lock-{shard}.json",politics)
    tasks=read(PUBLIC)
    character=Character()
    outlook={}
    pins=[]
    start=time.perf_counter()
    for i,t in enumerate(tasks[shard::JOBS]):
        entry=POOL/(str(t["id"])+".json")
        before=key([character.memory(),outlook])
        if not entry.exists():
            record=question(agent,t,character,outlook)
            atomic(entry,canonical(dict(record,pin=profile_before,previous=before)))
        row=read(entry)
        require(row["pin"]==profile_before and row["previous"]==before and row["source"]==key(t),"Changed task")
        character=Character(row["memory"])
        outlook=row["diary"]
        pins.append(dict(id=t["id"],answer=sha(entry)))
        if i%10==0:print("predicted",shard,i+1,round(time.perf_counter()-start,1),flush=True)
    require(profile()==politics,"Profile changed")
    seal(REPORT/f"run-{shard}.json",dict(version=profile_before,decisions=pins))
    print("sealed",shard,len(pins),flush=True)


def gather():
    lock=key(profile())
    files={}
    for i in range(JOBS):
        section=read(REPORT/f"run-{i}.json")
        require(section["version"]==lock,"Crossed code versions")
        for r in section["decisions"]:
            require(r["id"]not in files,"Duplicate")
            files[r["id"]]=r["answer"]
    rows=[]
    for t in read(PUBLIC):
        f=POOL/(str(t["id"])+".json")
        require(sha(f)==files[t["id"]],"Different answer")
        rows.append((t,read(f)))
    require(len(rows)==161,"Incomplete control")
    return rows,lock


def grade():
    rows,lock=gather()
    require(read(BASE/"assignment.json")["reserved"]==sha(RESERVED),"Changed tests")
    hidden={t["id"]:t["later"]for t in read(RESERVED)if not t["unsupported"]}
    runs={}
    for item,q in rows:
        calls=[a for a,y in item["rows"]+hidden[q["id"]]]
        for k,r in q["results"].items():
            if r["program"]:
                u=Unit(q["entry"],q["params"],Term.read(r["term"]),calls)
                require(u.text()==r["program"],"Broken program binding")
                runs[u.receipt()]=u
                r["unit"]=u.receipt()
    answers={}
    def run(tags):
        outs,charge=guest().evaluate([runs[t]for t in tags])
        if charge["state"]!="ran" and len(tags)>1:
            j=len(tags)//2
            run(tags[:j]);run(tags[j:])
        else:
            answers.update(zip(tags,outs))
    ids=list(runs)
    for i in range(0,len(ids),10):run(ids[i:i+10])
    report={}
    full=None
    rng=np.random.default_rng(3499)
    draw=rng.integers(len(rows),size=(4000,len(rows)))
    groups={}
    for label in LABELS:
        hits=[]
        paid=[]
        predicted=[]
        changed=0
        timing=[]
        for item,q in rows:
            r=q["results"][label]
            changed+=r["program"]!=q["results"]["normal"]["program"]
            predicted.append(bool(r["program"]))
            timing.append(r["timing"])
            paid.append(r["steps"])
            actual=answers.get(r.get("unit"))
            desired=item["rows"]+hidden[q["id"]]
            hits.append(int(actual is not None and all(same(v,t)for v,(x,t)in zip(actual,desired,strict=True))))
        h=np.array(hits)
        calls=int(sum(paid))
        n=int(h.sum())
        if full is None:full=h
        delta=full-h
        base=report.get("normal",dict(correct=n,effort=calls))
        earned=(n>0 and base["correct"]>=n*1.1)or(base["effort"]<=calls*.9 and base["correct"]>=n)
        report[label]=dict(correct=n,effort=calls,changed=changed,eligible=sum(predicted),
                    wrong=sum(predicted)-n,hold=len(rows)-sum(predicted),removed_loses=int((delta==1).sum()),
                    removed_wins=int((delta==-1).sum()),difference_interval=np.quantile(delta[draw].mean(1),[.025,.975]).tolist(),
                    clears_diagnostic=bool(earned),median_ms=float(np.median(timing)))
        groups[label]=dict(correct=hits,paid=paid,submitted=predicted)
        print(label,n,calls,changed,earned)
    save(REPORT/"results.json",dict(version=lock,decisions=len(rows),outcomes=report,programs=len(runs),raw=groups,
                 claim="Retrospective intervention on proposal selection. No fresh qualification."))


if __name__=="__main__":
    if sys.argv[1]=="grade":grade()
    else:predict(int(sys.argv[1]))
