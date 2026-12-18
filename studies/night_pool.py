"""Post-run diagnostic with every saved block. No new gradients or label access."""
from __future__ import annotations

from collections import Counter
import datetime,sys
import numpy as np
from forma.paths import read,key,sha,seal,atomic,HOME,require,component_name
from forma.joint import Joint,CROSS,LOCAL,translated,QUESTIONS
from . import night,night_review


def combine(name):
    src,state,selected=night_review.material(name)
    out=night.OUT/component_name(name+"-pool")
    policy=HOME/"studies/POOLING.md"
    require(sha(src/"finished.json")==read(src/"audit.json")["pin"],"Unaudited inputs")
    baseline=selected["old"]
    origin=read(src/"frozen.json")
    freeze=seal(out/"frozen.json",dict(origin,source=sha(src/"finished.json"),
            purpose="post-training diagnostic only",pooling=sha(policy),aggregation=sha(__file__)))
    weights=[translated(q)+k for q in QUESTIONS for k in LOCAL]+["global."+k for k in CROSS]
    require(sum(baseline.w[k].size for k in weights)==107473,"Wrong model width")
    versions={"old":baseline.identity}
    atomic(out/"old.npz",(src/"old.npz").read_bytes())
    totals={}
    blocks=[read(src/"blocks"/f"{i:05d}.json")for i in range(1,state["block"]+1)]
    for tag in night.TRACKS:
        values={k:np.zeros_like(baseline.w[k],dtype=np.float64)for k in weights}
        owners={baseline.identity:0}
        hashes=[]
        total=0
        starts=0
        ancestry={}
        for i,rec in enumerate(blocks,1):
            info=rec["outputs"][tag]
            file=night.ROOT/name/info["name"]
            require(rec["block"]==i and sha(file)==info["hash"] and rec["parent"][tag] in owners,
                    "Unknown ancestry")
            starts+=int(rec["parent"][tag]==baseline.identity)
            n=rec["updates_per_track"]
            total+=n
            with np.load(file,allow_pickle=False)as data:
                require(set(data.files)==set(baseline.w),"Different model")
                for k,initial in baseline.w.items():
                    v=data[k]
                    if k in values:
                        require(v.shape==initial.shape and v.dtype==initial.dtype and np.isfinite(v).all(),"Shape changed")
                        values[k]+=n*v.astype(np.float64)
                    else:require(np.array_equal(initial,v),"Changed input basis")
            hashes.append((info["hash"],n))
            owners[info["hash"]]=i
            ancestry[i]=[owners[rec["parent"][tag]],n]
        require(total==state["updates"],"Incomplete average")
        export=dict(baseline.w)
        for k,v in values.items():export[k]=(v/total).astype(baseline.w[k].dtype)
        target=out/(tag+".npz")
        Joint(weights=export).save(target)
        candidate=Joint(target)
        require(all(np.array_equal(v,candidate.w[k])for k,v in export.items()),"Different serialization")
        versions[tag]=candidate.identity
        j=owners[selected[tag].identity]
        kept=[]
        while j:
            parent,count=ancestry[j]
            require(parent<j,"Circular ancestry")
            kept.append([j,count])
            j=parent
        totals[tag]=dict(inputs=key(hashes),blocks=len(hashes),started_at_base=starts,
                weighted_updates=total,selected_lineage=kept,selected_updates=sum(r[1]for r in kept),
                min_loss=float(min(v["outputs"][tag]["loss"]for v in blocks)))
        print(tag,totals[tag],flush=True)
    audit=seal(out/"audit.json",dict(source=sha(src/"audit.json"),pin=freeze,records=totals,versions=versions))
    print(seal(out/"finished.json",dict(pin=freeze,aggregation=audit,stage="finished",versions=versions,
              elapsed=state["elapsed"],timing="Inherited wall budget from the input run. Zero extra training updates.",
              type="diagnostic average of completed snapshots",automatic_release=False)))


if __name__=="__main__":combine(sys.argv[1])
