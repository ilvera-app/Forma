"""Verify live single-context decisions against the batched lock. CPU inference only."""
from discovery.continual_policy import ContinualPolicy,torch
from evaluation.coordinate_trial import cases,DOMAINS
from forma.paths import *
import numpy as np,time

def run():
    torch.set_num_threads(1)
    d=HOME/"results/coordinate-v1"
    p=STATE/"coordinate-v1"
    s=read(d/"release/protocol.json")
    f=p/"release/answers.json"
    require(read(d/"release/lock.json")==dict(version=key(s),answers=sha(f)),"lock changed")
    jobs=s["jobs"]["original"]
    answers=read(f)["original"]["release"]
    m=ContinualPolicy()
    rows=[]
    for name in DOMAINS:
        for i in [i for i,(tag,_)in enumerate(jobs)if tag==name][:20]:
            item=next(cases("original",[jobs[i]]))[1][0]
            rows.append((item,answers[i]))
    m.choose(*rows[0][0])
    times=[]
    changed=0
    for public,old in rows:
        t=time.perf_counter()
        v=int(m.choose(*public)[0])
        times.append((time.perf_counter()-t)*1e3)
        changed+=int(v!=old)
    out=dict(checked=len(times),different=changed,median_ms=float(np.median(times)),p90_ms=float(np.percentile(times,90)),
        source=sha(__file__),runtime=sha(HOME/"discovery/continual_policy.py"))
    print(out)
    save(d/"release/runtime.json",out)
if __name__=="__main__":run()
