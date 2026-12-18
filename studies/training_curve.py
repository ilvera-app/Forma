"""Read-only learning curves. Never send these scores to the trainer."""
from collections import defaultdict
import sys
import numpy as np
from forma import coach
from forma.paths import read,key,sha,seal,require,component_name
from . import night as n
from .night_review import material


def summary(model,groups):
    by=defaultdict(lambda:defaultdict(list))
    for q,items in groups.items():
        for r in items:
            pred=model.read(q,r.x)
            by[coach.question(q,r)][r.group].append(float(np.mean((pred.p-r.y)**2)))
    score={k:float(np.mean([np.mean(row)for row in v.values()]))for k,v in by.items()}
    return dict(brier=float(np.mean(list(score.values()))),areas=score)


def curve(name):
    folder,meta,exports=material(name)
    held,h=coach.validation()
    seeds=[10178871,10699371]
    fresh=defaultdict(list)
    pins=[]
    blocks=[read(folder/"blocks"/f"{i:05d}.json")for i in range(1,meta["block"]+1)]
    for seed in seeds:
        require(all(r["seed"]!=seed for r in blocks),"Repeated seed")
        test,report=n.generated(seed,120)
        pins.append(report)
        for q,group in test.items():fresh[q].extend(group)
    def assess(m):
        return dict(held=summary(m,held),synthetic=summary(m,fresh))
    initial=assess(exports["old"])
    rows=[]
    for step in blocks:
        item=dict(step=step["global_steps"],block=step["block"])
        for t in n.TRACKS:
            out=step["outputs"][t]
            m=n.Joint(n.ROOT/name/out["name"])
            require(out["hash"]==m.identity,"Unsealed model")
            item[t]=assess(m)
        rows.append(item)
        print(item["step"],*(round(item[t][f]["brier"],7)for t in n.TRACKS for f in ("held","synthetic")),flush=True)
    print("original",initial["held"]["brier"],initial["synthetic"]["brier"])
    print(seal(folder/"curve.json",dict(pin=sha(folder/"finished.json"),judge=h,script=sha(__file__),
                     original=initial,rows=rows,exercise=pins,generated={q:len(v)for q,v in fresh.items()})))


if __name__=="__main__":curve(component_name(sys.argv[1]))
