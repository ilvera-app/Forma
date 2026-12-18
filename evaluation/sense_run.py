"""Frozen issue-only repair. No changed locations, revisions or owner test cases."""
from .sense_read import *
from discovery.growth_repairs import catalogue,rank,search
from discovery.structural_growth import features
from discovery.constrained_fit import Constrained
from discovery.issue_analogy import attempt
def restore():
    f=STATE/"structural-v1/restart/constrained-5.npz"
    require(sha(f)==read(f.parent/"pred.json")["constrained"][-1]["sha"],"weights")
    return Constrained.restore(f)
from discovery.growth_rank import Relative
import numpy as np
ARMS=["scratch","previous","trained"]
LIMIT=96
def design():
    hashes=[sha(p)for p in [__file__,HOME/"evaluation/sense_grade.py",HOME/"discovery/structural_growth.py",HOME/"discovery/growth_repairs.py",
           HOME/"results/structural-v1/fit.json",D/"reserve-intake.json",D/"reserve-cases.json",D/"reserve-reader.json",STATE/"delta-v1/curve/relative-6.npz"]]
    return seal(D/"reserve-protocol.json",dict(files=hashes,model=sha(STATE/"structural-v1/restart/constrained-5.npz"),analogy=sha(HOME/"discovery/issue_analogy.py"),limit=LIMIT,arms=ARMS,
        goal="strict repairs on entire reserve; 2x previous nonzero successes. If zero, only absolute gains. One point negligible. No added test input to learner."))
def work(i):
    warnings.simplefilter("ignore")
    f=P/f"reserve-intake/{i}.json"
    require(sha(f)==read(D/"reserve-intake.json")[i],"intake")
    packet=read(f)
    out=P/f"reserve-predictions/{i}.json"
    if out.exists():return sha(out)
    results={}
    n=0
    if "test"in packet:
        row=read(P/"reserve-public.json")[i]
        packet["source"]=project(row)
        data=catalogue(packet)
        entries,x=data
        n=len(entries)
        if n:
            chunks=[]
            paths=list(dict.fromkeys(e["edit"][0]for e in entries))
            order=[]
            for path in paths:
                indexes=[j for j,e in enumerate(entries)if e["edit"][0]==path]
                chunks.append(features(packet["source"][path],None,[entries[j] for j in indexes],x[indexes]))
                order.extend(indexes)
            new=np.vstack(chunks)[np.argsort(order)]
            old=Relative.restore(STATE/"delta-v1/curve/relative-6.npz")
            cache={}
            for arm,net in zip(ARMS,[Relative(),old,restore()]):
                if arm=="trained":
                    proposal=attempt(packet["source"],row["brief"],packet)
                    if proposal["edit"]:
                        results[arm]=dict(edit=proposal["edit"],charged=proposal["n"],log=[],op=proposal["op"])
                        continue
                d=(entries,new)if arm=="trained"else data
                ids=rank(d,net,LIMIT-(proposal["n"]if arm=="trained"else 0))
                results[arm]=search(packet,d,ids,cache)
                if arm=="trained":results[arm]["charged"]+=proposal["n"]
        print(i,n,[bool(v["edit"])for v in results.values()],flush=True)
    return seal(out,dict(n=n,arms=results))
if __name__=="__main__":
    spec=design()
    with ProcessPoolExecutor(4)as pool:outputs=list(pool.map(work,range(read(D/"reserve-cases.json")["n"])))
    seal(D/"reserve-lock.json",dict(protocol=spec,predictions=outputs))
