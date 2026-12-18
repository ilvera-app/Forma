"""Single CPU worker, one case at a time. No grading or feedback."""
from .shared_score import protocol,jobs,case
from discovery.relation_runtime import RelationMind
from discovery.neural_mind import NeuralMind
from forma.paths import *
import numpy as np,time,torch
if __name__=="__main__":
    torch.set_num_threads(1)
    rng=np.random.default_rng(108)
    keys=list(jobs(protocol()))
    indices=rng.choice(len(keys),110,replace=False)
    m=RelationMind()
    old=NeuralMind("cold",m.base)
    logs={"original":[],"relation":[]}
    for i,k in enumerate(indices):
        x,z,r,q=[a[None]for a in case(*keys[k])[0]]
        for name in rng.permutation(list(logs)):
            t=time.perf_counter()
            if name=="original":
                old.observe(x,z,r)
                old.predict(q)
            else:m.predict(x,z,r,q)
            if i>=10:logs[name].append((time.perf_counter()-t)*1000)
    report={k:dict(median_ms=float(np.median(v)),p90_ms=float(np.percentile(v,90)))for k,v in logs.items()}
    print(report)
    save(HOME/"results/relations/latency.json",dict(summary=report,raw_ms=logs,threads=1))
