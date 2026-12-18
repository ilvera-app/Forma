"""A teacher proposes practice, a student changes, and a separate judge can reject both.

No transfer items, current speculative rewards or user project files enter this
experiment. A winner is a versioned research candidate, never a deployment.
"""
from __future__ import annotations

from collections import Counter,defaultdict
from dataclasses import dataclass
import time
import numpy as np

from .learn import fit
from .mind import KINDS,Mind
from .paths import MODELS,key,sha,read,save,require,seal
from .train import corpus

BUCKETS=4


def partition_of(validation):
    # Keep one observer / project change / behavior group in a single bucket.
    # Stratify the order by its source family, including small reader panels.
    groups=defaultdict(set)
    for r in validation:
        groups[r.group.split("/")[0]].add(r.group)
    return {g:i%BUCKETS for roster in groups.values()
            for i,g in enumerate(sorted(roster,key=lambda s:key(["practice.2",s])))}


def family(r):
    return "prefer/"+r.group.split("/")[0]if r.kind=="prefer" else r.kind


def per_decision(model,r):
    q=model.read(r.kind,r.x)
    loss=float(np.mean((q.p-r.y)**2))
    hits=float(r.y[q.order()[0]])if r.y.max()!=r.y.min() else None
    return loss,hits


def curriculum(model,data,focus=None):
    """Prioritize surprising errors with alternatives. Bound weight on outliers and simulations."""
    attention=focus or {}
    w=[]
    mistakes=[]
    for i,r in enumerate(data):
        q=model.read(r.kind,r.x)
        loss=float(np.mean((q.p-r.y)**2))
        ambiguity=float((4*q.p*(1-q.p)).mean())
        missed=r.y.max()>r.y[q.order()[0]]
        interest=.45+(2.25*loss+.50*ambiguity+float(missed))*float(attention.get(r.kind,1))
        w.append(np.clip(interest,.25,3))
        mistakes.append((float(interest),i))
    top=[dict(group=key(data[j].group),question=data[j].kind,source=key(data[j].source),
              urgency=round(w[j],6))for _,j in sorted(mistakes,reverse=True)[:6]]
    return np.array(w),top


def guard(train,validation,materials,judges):
    require(set(materials)==set(judges) and not set(materials.values())&set(judges.values()),"Shared manifest")
    fitted={r.group for r in train}
    held={r.group for r in validation}
    require(fitted and held and not fitted&held,"Train and judge overlap")
    require(all("transfer"not in r.source for r in train),"Evaluation entered practice")
    return dict(train=key(sorted(fitted)),judge=key(sorted(held)),train_groups=len(fitted),judge_groups=len(held),
                training_receipts=materials,judge_receipts=judges,overlap=0)


def table(model,samples):
    out=defaultdict(lambda:defaultdict(list))
    for r in samples:
        out[family(r)][r.group].append(per_decision(model,r))
    return {f:{g:np.mean([p[0]for p in v]) for g,v in by_group.items()}for f,by_group in out.items()}


def assess(models,samples,seed):
    """Equal family and independent-group weight. Positive gain is a reduction in Brier error."""
    tables={label:table(m,samples)for label,m in models.items()}
    keys=sorted(tables["old"])
    require(set(keys)==(set(KINDS)-{"prefer"})|{"prefer/code","prefer/visual","prefer/writing","prefer/arena"},
            "Judge missing a family")
    scores={name:{k:float(np.mean(list(t[k].values())))for k in keys} for name,t in tables.items()}
    group_sizes={k:len(tables["old"][k])for k in keys}
    rng=np.random.default_rng(seed)
    difference={}
    for earlier in ("old","random"):
        matrix=[]
        gains={}
        for k in keys:
            delta=np.array([v-tables["student"][k][g]for g,v in tables[earlier][k].items()])
            wins=delta[rng.integers(len(delta),size=(1200,len(delta)))].mean(1)
            matrix.append(wins)
            gains[k]=float(np.mean(delta))
        low,high=np.quantile(np.mean(matrix,axis=0),[.025,.975])
        difference[earlier]=dict(by_question=gains,average=float(np.mean(list(gains.values()))),
                                 interval=[float(low),float(high)])
    return dict(error=scores,average={n:float(np.mean(list(t.values())))for n,t in scores.items()},
                groups=group_sizes,improvement=difference)


def ruling(data):
    reject=[]
    for earlier in ("old","random"):
        evidence=data["improvement"][earlier]
        if evidence["interval"][0]<=0:
            reject.append("No clear gain over "+earlier)
    for k,v in data["improvement"]["old"]["by_question"].items():
        if v<0:
            reject.append("Higher error on "+k)
    return dict(decision="keep incumbent" if reject else "research candidate",
                reasons=reject,automatic_release=False,permission=None)


def practice(model,round_id=0,steps=144,attention=None,seed=2202,output=None):
    require(0<=round_id<BUCKETS and 8<=steps<=1600,"Bounded practice only")
    output=output or MODELS/"trials"
    run_id=key([model.identity,steps,round_id,seed,attention,sha(__file__)])
    folder=output/run_id[:20]
    path=folder/"decision.json"
    if path.exists():
        record=read(path)
        require(record["id"]==run_id and all(sha(folder/f"{k}.npz")==v for k,v in record["weights"].items()),
                "Cannot reuse a changed observation")
        return record
    start=time.monotonic()
    fit_set,materials=corpus("fit")
    validation,judges=corpus("development")
    separation=guard(fit_set,validation,materials,judges)
    require(model.identity==read(MODELS/"common.json")["sha256"] and
            materials==read(MODELS/"common.json")["materials"],"Changed incumbent or curriculum")
    buckets=partition_of(validation)
    partition=[r for r in validation if buckets[r.group]==round_id]
    separation["partition"]=key(buckets)
    student_seed=seed+round_id
    w,examples=curriculum(model,fit_set,attention)
    # No held examples below this boundary until both new versions are frozen.
    versions={"old":model}
    fit_records={}
    for label,weights in (("student",w),("random",None)):
        trained,info=fit(fit_set,steps=steps,initial=model,seed=student_seed,teacher_weights=weights,rate=.00055)
        trained.save(folder/f"{label}.npz")
        actual=Mind(folder/f"{label}.npz")
        versions[label]=actual
        fit_records[label]=dict(**info,checksum=actual.identity)
    model.save(folder/"old.npz")
    hashes={k:sha(folder/f"{k}.npz")for k in versions}
    require(hashes["old"]==model.identity,"Incumbent changed")
    summary=assess(versions,partition,student_seed)
    decision=ruling(summary)
    snapshot=dict(id=run_id,steps=steps,seed=student_seed,query=round_id,teacher=examples,attention=attention,
                  exposures="development. Reuse never constitutes independent qualification",
                  separation=separation,weights=hashes,students=fit_records,evidence=summary,
                  verdict=decision,seconds=round(time.monotonic()-start,3),incumbent=model.identity)
    seal(path,snapshot)
    return snapshot
