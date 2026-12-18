"""Independent grading, after a single question and its revised proposal have been committed."""
from __future__ import annotations

from collections import Counter
import math,sys
import numpy as np

from forma import targets
from forma.paths import read,key,digest,require,sha,seal,canonical
from forma.concepts import same,execute
from .self_assessment import check,unpack,RISK,SELECTION,POLICIES
from .separate_instruments import load,OUT


def interval(z):return np.percentile(z,[2.5,97.5]).tolist()


def discriminate(p,y):
    # Test probability of placing a later failure ahead of a later success.
    high=p[y>0]
    low=p[y==0]
    return float((np.greater.outer(high,low)+.5*np.equal.outer(high,low)).mean())if len(high)*len(low)else None


def compare(rows,partition):
    n=len(rows)
    y=np.array([not q["all"][0]for q in rows],dtype="d")
    rng=np.random.default_rng(1285)
    idx=rng.integers(0,n,(4096,n))
    methods={}
    priority={}
    r={}
    for k in RISK:
        p=np.array([v["risk"][k]for v in rows])
        errors=(y-p)**2
        r[k]=errors
        m=set(partition[k])
        flags=np.array([q["owner"]in m for q in rows])
        candidates=[q for i,q in enumerate(rows)if flags[i]]
        active=sum(t["questions"]["learned"]["rejected"]for t in candidates)
        queries=sum(bool(q["answers"]["ask_learned"]["present"])for q in candidates)
        final=sum(bool(q["answers"]["ask_learned"]["success"])for q in candidates)
        priority[k]=dict(queries=len(m),later_wrong=int(y[flags].sum()),questions_refuting=active,
                         kept_without_check=n-len(m),wrong_without_check=int(y[~flags].sum()),
                         correct_after=int((1.-y[~flags]).sum())+final,offered_after=n-len(m)+queries)
        methods[k]=dict(brier=float(errors.mean()),risk_mean=float(p.mean()),auc=discriminate(p,y))
    risk_comparison={k:interval((r[k]-r["learned"])[idx].mean(1))for k in RISK if k!="learned"}
    answers={}
    correct={}
    for name in POLICIES:
        trials=[q["answers"][name]for q in rows]
        ok=np.array([int(t["success"])for t in trials])
        correct[name]=ok
        offers=sum(t["present"]for t in trials)
        answers[name]=dict(submitted=offers,correct=int(ok.sum()),wrong=offers-int(ok.sum()),
                recovered=int((ok*y).sum()),lost=int(((1.-ok)*(1.-y)).sum()))
    queries={}
    counter={}
    for k in SELECTION:
        asked=[q["questions"][k]for q in rows]
        contradicted=np.array([int(v["rejected"])for v in asked])
        counter[k]=contradicted
        queries[k]=dict(calls=n,rejected=int(contradicted.sum()),undefined=sum(t["unsupported"]for t in asked),
                  rejected_with_wrong_later=int((contradicted*y).sum()),
                  rejected_despite_passing_later=int((contradicted*(1.-y)).sum()),
                  accepted_but_wrong_later=int(((1-contradicted)*y).sum()))
    cost_impact={k:interval((counter["learned"]-counter[k])[idx].mean(1))for k in SELECTION if k!="learned"}
    post_impact={k:interval((correct["ask_learned"]-correct[k])[idx].mean(1))for k in POLICIES if k!="ask_learned"}
    direct={k:interval((correct["learned"]-correct[k])[idx].mean(1))for k in ("previous","smallest")}
    return dict(n=n,any_correct=sum(any(q["all"])for q in rows),later_wrong=int(y.sum()),
          policies=answers,questions=queries,priorities=priority,risk=methods,difference_control_minus_learned_error=risk_comparison,
          more_refutations=cost_impact,more_correct_asked=post_impact,more_correct_direct=direct)


def audit(part):
    cases,q,pin=check(part)
    saved=OUT/f"replies-{part}.json"
    answers=read(saved)
    require(answers["pin"]==pin,"Changed observations")
    rows=[]
    requests=[]
    costs=[]
    problems=Counter()
    def flush():
        if not requests:return
        def replay(job):
            outputs,measurement=targets.guest().evaluate([t[0]for t in job])
            if measurement["state"]!="ran"and len(job)>1:
                replay(job[:len(job)//2])
                replay(job[len(job)//2:])
                return
            costs.append(dict(n=len(job),**{k:v for k,v in measurement.items()if k!="seconds"}))
            for (unit,wanted,result,position),actual in zip(job,outputs,strict=True):
                theory=execute(unit.term,unit.inputs)
                bound=bool(actual)and bool(theory)and all(same(v,w)for v,w in zip(actual,theory,strict=True))
                passed=bound and all(same(v,w)for v,w in zip(actual,wanted,strict=True))
                if not actual:problems["guest missing or partial"]+=1
                elif not bound:problems["interpreter disagreement or limitation"]+=1
                result["all"][position]=passed
                result["exact"][position]=bound
        replay(requests)
        requests.clear()
    for r,s in cases:
        who=r["owner"]
        if not s["options"]:continue
        proposed=q["choices"][who]["choice"]
        decision=answers["decisions"][who]
        terms=unpack(s)
        require(key([t.code for t in terms])==proposed["keys"],"Candidate identity changed")
        samples=load(part,r,"inputs")["examples"]
        truth=load(part,r,"sealed")
        require(len(truth)==24,"Missing calls")
        x,y=zip(*(samples+truth))
        result=dict(owner=who,all=[None]*len(terms),exact=[None]*len(terms),
                  risk=proposed["estimates"],selected=decision["selection"],questions=decision["questions"])
        rows.append(result)
        for i,t in enumerate(terms):
            unit=targets.Unit("respond",tuple(f"x{n}"for n in range(len(x[0]))),t,x)
            # Avoid exceeding the guest input limit in one batch.
            if len(requests)>=32 or len(canonical(x))>6400:flush()
            requests.append((unit,y,result,i))
            if len(canonical(x))>6400:flush()
    flush()
    for qrow in rows:
        require(None not in qrow["all"]and None not in qrow["exact"],"Missing execution")
        qrow["answers"]={k:dict(present=i is not None,success=bool(i is not None and qrow["all"][i]))
                         for k,i in qrow["selected"].items()}
    report=compare(rows,q["review"])
    counts=dict(jobs=len(cases),attempted=len(rows),unanswered=len(cases)-len(rows),cases=len(rows)*24,
              total_options=sum(len(q["all"])for q in rows),problems=problems,guest_groups=len(costs),
              time_ms=np.percentile([a["ms"]for _,a in cases],[50,95]).tolist(),
              errors=Counter(s["error"]for _,s in cases if s.get("error")),
              effort=sum(sum(x["tries"]for x in q["cost"])for _,q in cases))
    print(counts,flush=True)
    for k in ("policies","risk","questions","priorities"):
        print(k,{j:("correct",v["correct"])if k=="policies"else
                    (round(v["auc"],3),round(v["brier"],3))if k=="risk"and v["auc"]is not None else
                    v["rejected"]if k=="questions"else v.get("later_wrong")for j,v in report[k].items()})
    print(seal(OUT/f"result-{part}.json",dict(stamp=sha(saved),script=sha(__file__),scope=counts,
          analysis=report,execution=costs,ledger=rows)),flush=True)


if __name__=="__main__":audit(sys.argv[1])
