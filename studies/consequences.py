"""Independent replay and controls for the observable state experiment."""
from __future__ import annotations

import itertools
from collections import Counter
import tempfile
import random
from pathlib import Path
import sys
import time
import numpy as np
from forma.dynamics import Dynamics,Instrument,Student,policy,judge_paths,evaluate,enact
from forma.retry_check import close
from forma.paths import key,require,sha,read,save,seal,STATE,HOME,component_name
from forma.history import History
from forma.process import save_experiment
from forma.workload import sandbox,goals,VERSIONS,ACTIONS,MESSAGES
from .assurance import deny
from .retest import sources

SEEDS=(77,311,449,617,1019,3209)
PROTOCOL=Path(__file__).with_name("CONSEQUENCES.md")
WIDTH=len(ACTIONS)


def rate(traces,observe):
    return [(t,observe(t)) for t in traces]


def memory_predict(observations,held):
    scores={}
    for depth in (0,1,2,3,4):
        cells={}
        for x,y in observations.items():
            token=x[-depth:] if depth else ()
            cells.setdefault(token,Counter())[y]+=1
        score=0
        default=Counter(observations.values()).most_common(1)[0][0]
        for x,y in held:
            token=x[-depth:] if depth else ()
            output=cells[token].most_common(1)[0][0]if token in cells else default
            score+=int(y==output)
        scores[str(depth)]=score
    return scores


def choice(m,run):
    answers={}
    spec=goals("confirmed")
    spec.pop("request")
    p=policy(m,**spec)
    verified=[enact(run,t,p,spec["requirements"],spec["throughout"])for t in spec["starts"]]
    return dict(submitted=p["plan"]is not None,verified=all(a["passed"]for a in verified),
                actions=p["plan"]["cost"]if p["plan"]else None)


def pressure(version,older):
    rows=[]
    with sandbox(version) as (origin,run):
        # The model builder never sees scores, a goal, or the database version.
        for seed,limit in itertools.product(SEEDS,(160,420,820,1400)):
            students={}
            exclude=set()
            for label,mode,dimensions in (("adaptive","adaptive",[]),("random","uniform",[]),
                                      ("transfer","adaptive",older.dimensions if older else [])):
                start=time.perf_counter()
                student=Student(Instrument(WIDTH,run,origin,limit),dimensions=dimensions)
                model=student.learn(mode,seed)
                dt=time.perf_counter()-start
                students[label]=(student,dt)
                exclude.update(student.reader.responses)
            # All three models fixed before any privileged or judge observation.
            held=rate(judge_paths(WIDTH,256,excluded=exclude,seed=seed+200000),run)
            for label,(s,seconds)in students.items():
                m=s.model
                record=dict(version=version,seed=seed,limit=limit,method=label,calls=s.reader.cost,
                     events=s.reader.events,work=seconds,fit=s.summary()["remaining_conflicts"],grade=key(held),
                     dimensions=len(s.dimensions),exact=False,valid=False,correct=0,proposed=False,
                     first=0,removed=0,initial_correct=False,output=None,older=None)
                if m:
                    oracle=close(version,run,m)
                    decision=choice(m,run)
                    record.update(states=len(m),output=m.identity,exact=oracle["agrees"],
                       valid=decision["verified"],proposed=decision["submitted"],
                       initial_correct=choice(s.initial,run)["verified"],
                       older=evaluate(older.model,held)["matches"]if older else None,
                       correct=evaluate(m,held)["matches"],first=evaluate(s.initial,held)["matches"],
                       removed=evaluate(m.collapsed(),held)["matches"],
                       witness=oracle["witness"],short=memory_predict(s.reader.responses,held))
                    require(not oracle["implementation_conflict"],"Oracle is contradicted by the instrument")
                rows.append(record)
            print(version,seed,limit,[v["correct"]for v in rows[-3:]],flush=True)
        reference=Student(Instrument(WIDTH,run,origin,1400))
        reference.learn()
        require(close(version,run,reference.model)["agrees"],"No previous reference")
    return rows,reference


def summarize(rows):
    results=[]
    for version,cap,method in itertools.product(VERSIONS,(160,420,820,1400),("adaptive","random","transfer")):
        subset=[r for r in rows if (r["version"],r["limit"],r["method"])==(version,cap,method)]
        n=len(subset)
        require(n==len(SEEDS),"Incomplete comparison")
        result=dict(version=version,method=method,limit=cap,n=n,
               mean_calls=float(np.mean([r["calls"]for r in subset])),
               mean_events=float(np.mean([r["events"]for r in subset])),
               median_ms=round(1000*float(np.median([r["work"]for r in subset])),2),
               score=sum(r["correct"]for r in subset)/(n*256),
               first=sum(r["first"]for r in subset)/(n*256),
               collapsed=sum(r["removed"]for r in subset)/(n*256),
               short={i:sum(r.get("short",{}).get(str(i),0)for r in subset)/(n*256)for i in range(5)})
        for k in ("exact","valid","proposed","initial_correct"):
            result[k]=sum(r[k]for r in subset)
        results.append(result)
    return results


def integrated(directory):
    records=[]
    path=directory/"joined.sqlite"
    saved=None
    for v in VERSIONS:
        for mode in ("confirmed","without-read","offline","publish"):
            with History(path)as h:
                o=save_experiment(h,v,mode)
                info=o.brief
                d=info["decision"]
                expect=not(v=="ordinary"and mode=="without-read")
                require(d["validated"]==expect and d["local_skill"]and info["checks"]["semantics"]["agrees"]
                        and info["checks"]["emitted"]["equivalent"],"Unsafe or missing decision")
                require(info["checks"]["new"]["mistakes"]==0 and info["acquisition"]["remaining_conflicts"]==0,
                        "Promoted a refuted hypothesis")
                if not saved:
                    saved=h.tip
                    earlier=h.recall("Dispatch","dynamics")
                records.append(dict(version=v,mode=mode,summary=info,ms=o.times))
                h.audit()
    with History(path)as h:
        require(h.recall("Dispatch","dynamics")!=earlier,"Failed to revise the version")
        h.rollback(saved)
        require(h.recall("Dispatch","dynamics")==earlier,"Wrong rollback")
        confirmed=h.audit()
    with History(directory/"wrong.sqlite")as h:
        low=save_experiment(h,"ordinary",budget=260)
        require(not low.brief["decision"]["validated"] and not low.brief["decision"]["local_skill"]and
            not h.recall("Dispatch","dynamics") and not low.brief["checks"]["semantics"]["agrees"]
            and any(t["after"]["committed"]>1 for t in low.brief["tests"]),"Contradiction survived")
        too_small=save_experiment(h,"unique",budget=1)
        require(not too_small.brief["decision"]["validated"]and not too_small.brief["checks"],"No model")
        h.audit()
    answers=iter([1,0])
    conflict=Instrument(2,lambda s:next(answers),"volatile",10)
    conflict((0,))
    deny(lambda:conflict((0,),again=True))
    deny(lambda:conflict((0,)))
    return dict(records=records,recovered=confirmed,early=low.brief,absent=too_small.brief["decision"],
                contradiction=conflict.conflict)


def run(name):
    folder=HOME/"results"/component_name(name)
    pins={k:sha(HOME/"forma"/(k+".py"))for k in
            ["dynamics","retry_check","workload","process","transitions","history","world","agency"]}
    mark=seal(folder/"inputs.json",dict(files=pins,script=sha(__file__),contract=sha(PROTOCOL),
                  seed=SEEDS,budgets=[160,420,820,1400],judge=256))
    prior=None
    all_runs=[]
    for v in VERSIONS:
        rows,prior=pressure(v,prior)
        all_runs.extend(rows)
    summary=summarize(all_runs)
    save(folder/"studies.json",dict(comparisons=summary,runs=all_runs,lock=mark))
    with tempfile.TemporaryDirectory(dir=STATE)as t:
        replay=integrated(Path(t))
        require(all(sha(HOME/"forma"/(k+".py"))==v for k,v in pins.items()),"Changed implementation")
        save(folder/"episodes.json",dict(replay,lock=mark))
    print("verified",len(all_runs),"trials and",len(replay["records"]),"joined decisions",flush=True)


if __name__=="__main__":
    run(sys.argv[1])
