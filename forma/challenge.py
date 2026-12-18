"""Expose the smallest useful disagreement and the limits of the current proposal."""
from __future__ import annotations

from functools import lru_cache
import time
import numpy as np

from . import doubt,life
from .concepts import Term,execute,same
from .imagine import Situation
from .paths import sha,key,read,require,MODELS,digest,canonical
from .reason import interventions


@lru_cache(maxsize=1)
def estimator():
    f=MODELS/"doubt.npz"
    rec=read(f.with_suffix(".json"))
    require(rec["weights"]==sha(f),"Different risk readout")
    with np.load(f,allow_pickle=False)as data:
        return rec,{k:data[k]for k in data.files}


def investigate(sit,terms,confidence,*,experimental=False):
    """The learned readout may propose where to look. It never writes an expected answer."""
    pool=interventions(sit,80)
    if not pool:return dict(available=0,different=0,question=None,authority=None)
    rec,w=estimator()
    ids=np.linspace(0,len(pool)-1,min(len(pool),10),dtype=int).tolist()
    ideas=[pool[i]for i in ids]
    a,b,predictions=doubt.represent(sit,terms,confidence,ideas)
    prior,per_call=doubt.result(w,a,b)
    # The metric describes ten interventions. An additional deterministic
    # pass may expose disagreements outside this tiny sample. No new label
    # enters the learner or becomes an observation.
    pairs=[(row,values,float(per_call[0,i]))for i,(row,values)in enumerate(zip(ideas,predictions))]
    if len(terms)>1:
        from .probe import candidate_table
        other=[v for j,v in enumerate(pool)if j not in ids]
        pairs.extend((row,values,None)for row,values in zip(other,candidate_table(other,terms)))
    distinct=[]
    for i,(row,values,estimate)in enumerate(pairs):
        others=[j for j in range(1,len(values))if not same(values[j],values[0])]
        if not others:continue
        rival=min(others,key=lambda j:(values[j]is None,terms[j].size,terms[j].identity))
        p,q=values[0],values[rival]
        valid=p is not None and q is not None
        topic=dict(arguments=list(row),preview=p,alternative=q,candidate=terms[0].identity,
              rival=terms[rival].identity,known=None,authority=None,source="simulation",
              models=len(terms),dissent=len(others),comparable=valid,forecast=estimate)
        # Prefer actual disagreements to unsupported operations. Deterministic
        # short examples are the default after an inconclusive control comparison.
        score=(not valid,-float(estimate or 0.)if experimental else -len(others),len(canonical(row)),i)
        distinct.append((score,topic))
    choice=min(distinct,key=lambda p:p[0])[1]if distinct else None
    return dict(models=len(terms),available=len(pairs),scored=len(ideas),different=len(distinct),question=choice,
        extrapolation=float(prior[0]),model=rec["weights"],evidence=rec["evidence"],
        selection="experimental error estimate"if experimental else "different predicted results",
        scope="Provisional estimate from anonymous example tasks. Does not measure this project's correctness.",
        authority=None)


def look(h,trial,goals,*,experimental=False):
    outcome=trial.brief
    chosen=outcome["decision"].get("chosen")
    if not chosen or not chosen.get("targets"):return []
    scope=h.confirm(trial)
    _,steps=life.episode(h,scope["checkpoint"])
    plans={v["goal"]:v for v in steps["imagine"][-1].get("plans",[])}
    checks=steps["check"][-1].get("units",{})
    verified={v["proof"]["code"]for v in checks.values()if v["decision"]["satisfied"]}
    addresses={(g.path,g.name):g for g in goals}
    reviews=[]
    for item in chosen["targets"]:
        name=item["name"]
        g=addresses.get((item["path"],name))
        board=plans.get(name)
        if not g or not board:continue
        sit=Situation(g.examples)
        previous=board["alternatives"]
        records=[t for t in previous if digest(t["unit"].encode())in verified]
        records.sort(key=lambda t:(t["id"]!=item["id"],-t["utility"],t["id"]))
        terms=[]
        probabilities=[]
        for r in records:
            t=Term.read(r["concept"])
            require(r["id"]==t.identity,"Counterfactual attached to a different candidate")
            pred=execute(t,sit.rows)
            if not pred or not all(same(v,w)for v,w in zip(pred,sit.target,strict=True)):continue
            terms.append(t)
            probabilities.append(float(r["scores"]["estimated_reliability"]))
        if not terms or terms[0].identity!=item["id"]:continue
        result=investigate(sit,terms,probabilities,experimental=experimental)
        reviews.append(dict(result,goal=g.identity,name=name,path=g.path,evidence_origin=scope["checkpoint"],
                           given=len(g.examples),verified_alternatives=[t.identity for t in terms]))
    return reviews
