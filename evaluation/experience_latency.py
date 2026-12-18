"""Median and p90 per single-case CPU call. No model changes."""
from .shared_score import protocol,jobs,case
from discovery.experience_mind import ExperienceMind,torch
from discovery.relation_runtime import RelationMind
from forma.paths import *
import numpy as np,time
if __name__=="__main__":
    torch.set_num_threads(1)
    model=ExperienceMind()
    frozen=RelationMind()
    rng=np.random.default_rng(99172)
    records={k:[]for k in ["previous","dense","bounded"]}
    cases=list(jobs(protocol()))
    for i,idx in enumerate(rng.choice(len(cases),55,replace=False)):
        data=[v[None]for v in case(*cases[idx])[0]]
        for k in rng.permutation(list(records)):
            t=time.perf_counter()
            if k=="previous":frozen.predict(*data)
            else:model.decide(*data,small=k=="bounded")
            if i>=5:records[k].append(1000*(time.perf_counter()-t))
    stats={k:dict(median=float(np.median(v)),p90=float(np.percentile(v,90)))for k,v in records.items()}
    save(HOME/"results/recurrent-v1/latency.json",dict(stats=stats,ms=records))
    print(stats)
