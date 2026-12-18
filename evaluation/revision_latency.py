"""Single-thread overhead on the fixed examples. No fitting or scoring."""
from .revision_trial import tasks,make
from discovery.inductive_revision import PartialMind as Predictor,torch,np
from discovery.recurrent_candidate import Verified
from forma.paths import *
import time
if __name__=="__main__":
    torch.set_num_threads(1)
    rng=np.random.default_rng(411)
    old=Verified()
    new=Predictor()
    tests=tasks("v1")
    logs={"conservative":[],"decision":[]}
    for i,index in enumerate(rng.choice(len(tests),55,replace=False)):
        data=make("v1",tests[index])[0]
        for tag in rng.permutation(list(logs)):
            t=time.perf_counter()
            if tag=="decision":new.choose(*data)
            else:old.predict(*(a[None]for a in data))
            if i>=5:logs[tag].append((time.perf_counter()-t)*1000)
    stats={k:dict(median=float(np.median(v)),p90=float(np.percentile(v,90)))for k,v in logs.items()}
    save(HOME/"results/induction-v1/revision/latency.json",dict(stats=stats,ms=logs,threads=1))
    print(stats)
