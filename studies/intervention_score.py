"""Independent syntax scorer. Never execute an original, an edit or a reference."""
from __future__ import annotations

import ast
from collections import Counter
import sys
import time

import numpy as np
from forma.paths import read,key,digest,require,sha,seal,save,canonical
from .public_data import SOURCE,REPORT,corpus
from .contest import load_text
from .transactions import tree
from .interventions import NAMES,CAP,PARTS,directory

AT=(1,8,64)


def verify(part,study):
    root=directory(part,study)
    stamp=root/"commit.json"
    contract=read(stamp)
    require(contract["observations"]==sha(SOURCE/(part+".json")) and contract["part"]==part and
           contract["pins"]["data"]==sha(SOURCE/"sets.json") and contract["names"]==list(NAMES),"Schedule changed")
    for name,pin in contract["files"].items():
        require(sha(root/name)==pin,"Offer changed")
    if part=="transfer":require(contract["chosen"]==sha(root.parent/"choice.json"),"Selection changed")
    return root,sha(stamp)


def grade(source,reference,record):
    goal=tree(reference)
    if not goal:return dict(problem="unreadable target")
    if goal==tree(source):return dict(problem="unchanged tree")
    if "unsupported"in record:return dict(problem="unsupported "+record["unsupported"])
    require(record["source"]==digest(source.encode()),"Wrong question")
    raw=source.encode()
    answers=set()
    invalid=0
    base=record["base"]
    changes=record["interventions"]
    for i,(start,end,new)in enumerate(changes):
        require(0<=start<=end<=len(raw),"Range")
        b=raw[:start]+new.encode()+raw[end:]
        got=tree(b.decode())
        if got is None:invalid+=1
        elif got==goal:answers.add(i)
    order=record["order"]
    rankings={name:next((j+1 for j,t in enumerate(order[name])if t in answers),None)for name in NAMES}
    return dict(base=base,count=len(changes),malformed=invalid,ms=record["ms"],rank=rankings,
                earlier=any(i<base for i in answers),reachable=bool(answers),found=sorted(answers))


def assess(part,study,index):
    before=time.monotonic()
    root,stamp=verify(part,study)
    table=read(root/f"offers-{index}.json")["output"]
    sources={r["id"]:r["source"] for r in read(SOURCE/(part+".json"))if r["state"]=="ready"}
    names={r["id"]:r for r in read(SOURCE/"sets.json")["files"][part]}
    outcomes={}
    with corpus("contest")as z:
        for i,(label,record)in enumerate(table.items()):
            known=load_text(z,names[label],"correct")
            outcomes[label]=grade(sources[label],known,record)
            if (i+1)%25==0:print("audited",index,i+1,round(time.monotonic()-before,1),flush=True)
    require(stamp==verify(part,study)[1],"Inputs altered")
    seal(root/f"audited-{index}.json",dict(stamp=stamp,script=sha(__file__),decisions=outcomes))
    print("checked",index,len(outcomes),round(time.monotonic()-before,1),flush=True)


def report(part,study):
    root,stamp=verify(part,study)
    rows=read(SOURCE/(part+".json"))
    grouped={g:i for i,g in enumerate(sorted(set(q["cluster"]for q in rows)))}
    trials={}
    for i in range(PARTS):
        result=read(root/f"audited-{i}.json")
        require(result["stamp"]==stamp and result["script"]==sha(__file__),"Evaluation drift")
        require(not set(trials)&set(result["decisions"]),"Repeated test")
        trials.update(result["decisions"])
    require(set(trials)=={v["id"]for v in rows if v["state"]=="ready"},"Incomplete")
    answers=[trials.get(v["id"],dict(problem=v["state"]))for v in rows]
    n=len(answers)
    issues=Counter(r["problem"] for r in answers if "problem"in r)
    scored=[r for r in answers if "rank"in r]
    raw=sum(r["base"]for r in scored)
    total=sum(r["count"]for r in scored)
    clocks=np.asarray([r["ms"] for r in scored])
    random=np.random.default_rng(59123)
    clusters=np.asarray([grouped[v["cluster"]]for v in rows])
    reps=random.integers(len(grouped),size=(4000,len(grouped)))
    weights=np.bincount(clusters,minlength=len(grouped))[reps].sum(1)
    def interval(x):
        by_group=np.bincount(clusters,x,minlength=len(grouped))[reps].sum(1)
        return tuple(np.percentile(100*by_group/weights,[2.5,97.5]).round(3))
    scores={}
    for method in NAMES:
        vals=np.asarray([(t.get("rank",{}).get(method)or 9999)for t in answers])
        scores[method]=np.vstack([vals<=k for k in AT]).astype(float)
    earlier=np.asarray([int(t.get("earlier",0))for t in answers])
    potential=np.asarray([int(t.get("reachable",0))for t in answers])
    metrics={}
    for mode,x in scores.items():
        metrics[mode]={str(k):dict(correct=int(v.sum()),pct=round(float(100*v.mean()),3),interval=interval(v),
                net={name:dict(hits=int((v-y[j]).sum()),difference_pp=interval(v-y[j])) for name,y in scores.items()
                     if name in ("previous","shortest","counts","old_extended","natural")})
               for j,(k,v)in enumerate(zip(AT,x))}
    count={m:[int(v.sum())for v in x]for m,x in scores.items()}
    cost={k:np.percentile(v,[50,95]).round(2).tolist()for k,v in zip(
            ("bank","prior","observed","controls","bank_and_observed","total"),[*clocks.T,clocks[:,0]+clocks[:,2],clocks.sum(1)])}
    print(part,n,len(scored),len(grouped),issues)
    print("available",int(earlier.sum()),int(potential.sum()),"from",raw,total,"alternatives")
    for k,v in count.items():print(k,*v)
    print("ms",cost)
    summary=dict(stamp=stamp,script=sha(__file__),total=n,scored=len(scored),problems=len(grouped),issues=issues,
          base=raw,bank=total,malformed=sum(r["malformed"]for r in scored),raw_reachable=int(earlier.sum()),
          reachable=int(potential.sum()),extra_ci=interval(potential-earlier),count=count,metrics=metrics,ms=cost,
          uncertainty="4000 paired percentile resamples of whole problems, in percentage points",
          scope="First raw reversible proposals. Parser errors consume slots. Exact corrected tree, no execution.")
    seal(root/"results.json",summary)


if __name__=="__main__":
    if sys.argv[1]=="assess":assess(sys.argv[2],sys.argv[3],int(sys.argv[4]))
    if sys.argv[1]=="report":report(*sys.argv[2:4])
