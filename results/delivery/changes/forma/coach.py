"""Incumbent, challenger and matched practice. All persisted models are research-only.

Training examples and held observations come from distinct groups. A teacher sees
the student on fit data only. It can revisit mistakes. It cannot change a label,
appoint the judge, update the active file, or observe final-test rewards.
"""
from __future__ import annotations

from collections import defaultdict, Counter
import math
import time
import numpy as np

from .joint import Joint,QUESTIONS
from .training import train
from .paths import HOME,MODELS,STATE,key,sha,read,save,seal,require,atomic
from .education import ruling,partition_of,BUCKETS


def attention(incumbent,examples,urgency):
    """Prioritize credible contradictions and uncertainty without discarding earlier skills."""
    distribution={}
    samples=[]
    for q,batch in examples.items():
        w=[]
        for i,row in enumerate(batch):
            score=incumbent.read(q,row.x)
            j=int(score.order()[0])
            delta=float(row.y.max()-row.y[j])
            risk=float(np.mean((score.p-row.y)**2))
            uncertainty=float(np.mean(4*score.p*(1-score.p)))
            # The largest residuals may include label noise. Use a saturating correction.
            value=.62+(.44*delta+.42*uncertainty+.86*min(.25,risk))*float(urgency.get(q,1.))
            w.append(value)
            samples.append((value,q,key(row.source)))
        distribution[q]=np.asarray(w,dtype="d")
    return distribution,[dict(question=q,priority=v,origin=tag)for v,q,tag in sorted(samples,reverse=True)[:8]]


def inventory():
    from .train import corpus
    from .learn import load_lessons
    from .mind import KINDS
    items,pins=corpus("fit")
    banks={k:[r for r in items if r.kind==k]for k in KINDS}
    path=STATE/"chronicles/first/experience.npz"
    early=load_lessons(path)
    banks["site"]=[r for r in early if r.kind=="locate"]
    banks["amend"]=[r for r in early if r.kind=="repair"]
    pins["early"]=sha(path)
    for k,parent in (("survive","grounding/fit-quality.npz"),("follow","chronicles/analogies/relations/fit.npz")):
        path=STATE/parent
        banks[k]=load_lessons(path)
        pins[k]=sha(path)
    require(pins==read(MODELS/"whole.json")["inputs"],"Unauthorized change to practice content")
    return banks,pins


def validation():
    """Generated once in a separate process. No application visits final results."""
    from .learn import load_lessons
    base=STATE/"judge"
    pin=read(base/"locked.json")
    out={}
    for q in QUESTIONS:
        p=base/f"{q}.npz"
        require(pin[q]==sha(p),"Development pool changed")
        out[q]=load_lessons(p)
    return out,sha(base/"locked.json")


def question(q,r):
    return q if q!="prefer"else q+"/"+r.group.split("/")[0]


def divide(held):
    roles=defaultdict(set)
    # Keep the same group together across multiple questions.
    for q,samples in held.items():
        for row in samples:
            roles[row.group].add(question(q,row))
    buckets=defaultdict(list)
    for k,r in roles.items():
        base=("program" if any(q in r for q in ("works","compose","preserve","repair")) else
              "changes" if any(q in r for q in ("site","amend")) else min(r))
        buckets[base].append(k)
    return {k:i%BUCKETS for roster in buckets.values()
            for i,k in enumerate(sorted(roster,key=lambda x:key(["round-v2",x])))}


def judge(variants,held,arm,seed):
    assigned=divide(held)
    runs={}
    for name,m in variants.items():
        groups=defaultdict(lambda:defaultdict(list))
        for q,examples in held.items():
            for r in examples:
                if assigned[r.group]!=arm:
                    continue
                p=m.read(q,r.x)
                groups[question(q,r)][r.group].append(float(np.mean((p.p-r.y)**2)))
        require(len(groups)==len(QUESTIONS)+3,"A required area is absent")
        runs[name]={k:{g:float(np.mean(z))for g,z in d.items()}for k,d in groups.items()}
    keys=sorted(runs["old"])
    summary={name:{k:float(np.mean(list(table[k].values())))for k in keys} for name,table in runs.items()}
    improvements={}
    rng=np.random.default_rng(seed)
    for baseline in ("old","random"):
        samples=[]
        means={}
        for k in keys:
            delta=np.array([v-runs["student"][k][g]for g,v in runs[baseline][k].items()])
            means[k]=float(delta.mean())
            samples.append(delta[rng.integers(len(delta),size=(1200,len(delta)))].mean(1))
        sample=np.array(samples).mean(0)
        improvements[baseline]=dict(by_question=means,average=float(np.mean(list(means.values()))),
                  interval=np.quantile(sample,[.025,.975]).tolist())
    return dict(error=summary,improvement=improvements,groups={k:len(runs["old"][k])for k in keys},
                average={k:float(np.mean(list(v.values())))for k,v in summary.items()})


def study(model,round_id=0,steps=12,urgency=None):
    require(model.identity==sha(MODELS/"whole.npz")and model.mode=="shared","Changed parent")
    require(round_id in range(BUCKETS)and 2<=steps<=32,"Round budget")
    start=time.monotonic()
    work=key([model.identity,round_id,steps,urgency,sha(__file__),sha(HOME/"forma/training.py"),
              sha(STATE/"judge/locked.json")])
    folder=MODELS/"trials"/("assembly-"+work[:16])
    file=folder/"decision.json"
    if file.exists():
        record=read(file)
        require(record["id"]==work and all(sha(folder/f"{k}.npz")==v for k,v in record["weights"].items()),
                "Changed candidate")
        return record
    fit_data,inputs=inventory()
    seed=9604+round_id
    weights,selected=attention(model,fit_data,urgency or {})
    variants={"old":model}
    results={}
    for k,chosen in (("student",weights),("random",None)):
        p=folder/f"{k}.npz"
        network,info=train(fit_data,initial=model,weights=chosen,rounds=steps,seed=seed,rate=.00030)
        network.save(p)
        variants[k]=Joint(p)
        results[k]=info
    atomic(folder/"old.npz",(MODELS/"whole.npz").read_bytes())
    hashes={k:sha(folder/f"{k}.npz")for k in variants}
    # The judge pool is opened only after the two competitors have been frozen.
    held,judge_pin=validation()
    before={r.group for samples in fit_data.values()for r in samples}
    after={r.group for samples in held.values()for r in samples}
    require(not before&after,"Practice group overlap")
    scores=judge(variants,held,round_id,seed)
    decision=ruling(scores)
    record=dict(id=work,incumbent=model.identity,weights=hashes,students=results,teacher=selected,
          evidence=scores,verdict=decision,query=round_id,steps=steps,seed=seed,
          separation=dict(overlap=0,fit=key(sorted(before)),judge=key(sorted(after)),
                   training_receipts=inputs,judge_receipts=judge_pin,partition=key(divide(held))),
          use="development only",seconds=round(time.monotonic()-start,3))
    seal(file,record)
    return record
