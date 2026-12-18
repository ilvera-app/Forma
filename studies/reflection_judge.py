"""Apply unchanged promotion tests and an independent count of disprovable beliefs."""
from __future__ import annotations

from collections import Counter,defaultdict
from types import SimpleNamespace
import time
import numpy as np
from forma import coach,education
from forma.joint import Joint,QUESTIONS
from forma.reliability import Relation
from forma.paths import read,key,digest,require,sha,seal,save,canonical
from .reflection import ROOT,POOL,SEED,CAPS,MAIN,pins


class Frozen:
    def __init__(self,probabilities):
        self.by_id=probabilities

    def read(self,q,x):
        return SimpleNamespace(p=self.by_id[(q,id(x))])


def evaluate():
    receipt=ROOT/"committed.json"
    frozen=read(receipt)
    require(frozen["source"]==pins()and sha(POOL/"subjects.json")==frozen["subjects"],"Changed lessons")
    plans={role:{q:Relation(**knowledge)for q,knowledge in values.items()}for role,values in frozen["schedules"].items()}
    reference=Joint()
    held,proof=coach.validation()
    earlier=set(read(POOL/"subjects.json"))
    after={r.group for v in held.values()for r in v}
    require(not earlier&after,"Overlapping evidence")
    posterior={m:{}for m in plans}
    per_arm={m:defaultdict(Counter)for m in plans}
    calls=Counter()
    time_before=time.perf_counter()
    for q,examples in held.items():
        for r in examples:
            name=coach.question(q,r)
            idx=q,id(r.x)
            before=reference.read(q,r.x)
            raw=before.p.astype("d")
            y=r.y.astype("d")
            total=float(y.sum())
            baseline=float(np.mean((raw-y)**2))
            order=np.argsort(-raw,kind="stable")
            for m,rulebook in plans.items():
                policy=rulebook[q]
                start=time.perf_counter()
                p=policy.read(raw)
                elapsed=time.perf_counter()-start
                calls[m]+=elapsed
                posterior[m][idx]=p
                bad=not policy.accepts(total)
                increased=float(np.mean((p-y)**2))>baseline+1.e-10
                require(bad or not increased,"A valid hypothesis increased error")
                require((np.diff(p[order])<=1.e-12).all(),"Rank inversion")
                per_arm[m][name].update(decisions=1,alternatives=r.size,
                         adjusted=int(not np.allclose(p,raw,rtol=0,atol=1.e-7)),
                         false_assumptions=int(bad),worse=int(increased),
                         changed_first=int(order[0]!=int(p.argmax())),
                         better=int(np.mean((p-y)**2)<baseline-1.e-10))
    candidates={k:Frozen(v)for k,v in posterior.items()}
    blocks={}
    for budget in CAPS:
        group={k:candidates[k if k=="old"else k+str(budget)]for k in ("old","student","random")}
        local=[]
        for i in range(education.BUCKETS):
            report=coach.judge(group,held,i,SEED+i)
            local.append(dict(gate=education.ruling(report),detail=report))
        blocks[str(budget)]=local
    aggregate={}
    for m in candidates:
        by=defaultdict(lambda:defaultdict(list))
        for q,examples in held.items():
            for r in examples:
                estimates=posterior[m][q,id(r.x)]
                by[coach.question(q,r)][r.group].append(float(np.mean((estimates-r.y)**2)))
        groups={q:{g:float(np.mean(d))for g,d in v.items()}for q,v in by.items()}
        aggregate[m]=groups
    all_groups=sorted(after)
    rng=np.random.default_rng(SEED)
    by_name={}
    for m,results in aggregate.items():
        raw={q:float(np.mean(list(v.values())))for q,v in results.items()}
        summary=Counter()
        for v in per_arm[m].values():summary.update(v)
        score=float(np.mean(list(raw.values())))
        by_name[m]=dict(score=score,outcomes=raw,counts=dict(summary),by_question=per_arm[m],elapsed=calls[m])
        print(m,round(score,7),summary["adjusted"],summary["false_assumptions"],summary["worse"],
               summary["changed_first"],flush=True)
    improvement={}
    focus="student"+str(MAIN)
    for m in ("old","random96","foreign","simple"):
        # Resample whole group identities together across questions with positive random weights.
        run=np.zeros(2000)
        weights=rng.exponential(1.,size=(2000,len(all_groups)))
        positions={g:i for i,g in enumerate(all_groups)}
        for q,old in aggregate[m].items():
            reductions=np.array([v-aggregate[focus][q][k]for k,v in old.items()])
            selected=weights[:,[positions[g]for g in old]]
            run+=(selected@reductions)/selected.sum(1)
        run/=len(aggregate[m])
        improvement[m]=dict(difference=by_name[m]["score"]-by_name[focus]["score"],
                 reweighting=np.percentile(run,[2.5,97.5]).tolist())
    print("gate",[v["gate"]["decision"]for v in blocks[str(MAIN)]],improvement["old"],flush=True)
    sealed=seal(ROOT/"results.json",dict(pin=sha(receipt),primary=MAIN,control=sha(coach.__file__),judge=proof,
        script=sha(__file__),groups=len(after),scenarios=sum(len(v)for v in held.values()),
        variants=by_name,improvement=improvement,partitions=blocks,permission=None,automatic_release=False,
        scope="previously measured development judge and known capabilities",elapsed=time.perf_counter()-time_before))
    print(sealed,flush=True)


if __name__=="__main__":evaluate()
