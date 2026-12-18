"""Revisit the earlier set. No tuning or selection based on length-30..61 probe labels."""
from __future__ import annotations

from collections import Counter,defaultdict
from pathlib import Path
import sys
import time
import numpy as np

from . import motion_real as previous
from forma import induction,lab,motion,sequence,loop,targets,trajectory,partition,concepts,fold,python_edge
from forma.paths import read,key,digest,require,sha,seal,HOME

LOCAL=previous.LOCAL/"repeat"
OUT=previous.REPORT/"repeat"
GROUPS=4
POLICIES=["longer","learned","ordered"]


def pin():
    raw={x.__name__:sha(x.__file__)for x in (lab,induction,motion,sequence,loop,targets,trajectory,partition,
                                       concepts,fold,python_edge)}
    return dict(models=sha(HOME/"models/whole.npz"),tests=sha(Path(__file__).with_name("CONDITIONAL.md")),
        script=sha(Path(__file__)),implementation=raw,first=sha(previous.REPORT/"results.json"),
        problems=sha(previous.REPORT/"roster.json"),split="same questions after observation")


def inputs():
    source=read(previous.REPORT/"roster.json")
    return source["rows"]


def choose(worker):
    fixed=seal(OUT/"settings.json",pin())
    clock=time.perf_counter()
    for r in inputs()[worker::GROUPS]:
        i=r["index"]
        file=LOCAL/"proposals"/f"{i}.json"
        if file.exists():
            require(read(file)["pin"]==fixed,"Different study")
            continue
        data=previous.source(r)
        args=[a for a,y in data["rows"]]
        expected=[y for a,y in data["rows"]]
        (base,),cost=lab.execute([data["text"]],data["name"],args)
        supported=base.matched(expected)and all(type(o["value"])is int for o in base.results)
        trial=dict(pin=fixed,input=r["input"],original=base.summary(),available=supported,initial=cost,
              first=None,learned=None,ordered=None)
        if supported:
            offered=data["text"],data["name"],data["rows"]
            first=sequence.experiment(*offered,check_words=trajectory.distant())
            trial["first"]=first
            if not first.get("proposal")and not first.get("learned"):
                examples=trajectory.start(*offered)
                for k in ("learned","ordered"):
                    trial[k]=trajectory.test(*offered,practice=examples,learned=k=="learned")
        seal(file,trial)
        print(worker,i,round(time.perf_counter()-clock,2),flush=True)


def commit():
    hashes=[sha(LOCAL/"proposals"/f"{r['index']}.json")for r in inputs()]
    require(read(OUT/"settings.json")==pin(),"Source changed")
    return seal(OUT/"groups.json",dict(pin=sha(OUT/"settings.json"),entries=hashes))


def assess(worker):
    fixed=commit()
    receipt=read(OUT/"groups.json")
    rows=[]
    for r in inputs()[worker::GROUPS]:
        i=r["index"]
        file=LOCAL/"proposals"/f"{i}.json"
        require(sha(file)==receipt["entries"][i],"Different proposal")
        p=read(file)
        data=previous.source(r)
        reference=previous.LOCAL/"private"/f"{i}.json"
        require(sha(reference)==r["unseen"],"Different probes")
        calls=[[w]for w in read(reference)]
        logs=[]
        (base,),usage=lab.execute([data["text"]],data["name"],calls)
        actual={j:v["value"]for j,v in enumerate(base.results)if v["ran"]and trajectory.valid(v["value"])}
        record=dict(index=i,source=r["source"],name=data["name"],supported=p["available"],
                 original=base.summary(),reserved=len(actual),cost=usage,components={})
        programs={}
        for policy in POLICIES:
            extra=p[policy]if policy!="longer"else None
            offer=extra or p["first"]
            effort=([p["first"]]if p["first"]else [])+([extra]if extra else [])
            tested=[key(u)for path in effort for run in path["trace"]for u in run["calls"]]
            require(not set(tested)&{key(x)for x in calls},"Contaminated")
            term=offer.get("learned")if offer else None
            trial=dict(retry=bool(extra),retained=bool(term),supported=p["available"],inputs=len(tested),
                distinct=len(set(tested)),expressions=extra.get("study",{}).get("used",0)if extra else 0,
                reason=offer and offer.get("reason"),correct=0,ok=False,complete=False,failed=False,
                time=sum(t["ms"]for t in effort),term=term)
            if term and actual:
                concept=concepts.Term.read(term)
                rows_=tuple(calls[j]for j in actual)
                unit=targets.Unit("evaluate",("events",),concept,rows_)
                require(unit.text()==offer["recheck"]["program"],"Unexpected change in source")
                program=unit.receipt()
                if program not in programs:
                    (out,),receipt_=targets.guest().evaluate([unit])
                    sim=concepts.execute(concept,rows_)
                    programs[program]=dict(outputs=out,receipt=receipt_,sim=sim)
                confirmation=programs[program]
                n=sum(type(v)is int and v==y for v,y in zip(confirmation["outputs"]or [],actual.values()))
                repeated=key(confirmation["outputs"])==key(confirmation["sim"])and confirmation["sim"]is not None
                trial.update(reference=program,correct=n,ok=repeated and n==len(actual)and n>=8,
                    complete=repeated and n==32,failed=n!=len(actual)or not repeated)
            record["components"][policy]=trial
        record["programs"]=programs
        rows.append(record)
    print(worker,seal(LOCAL/f"verdict-{worker}.json",dict(rows=rows,settings=fixed,code=sha(__file__))),flush=True)


def report():
    fixed=commit()
    entries=[]
    hashes=[]
    for j in range(GROUPS):
        p=LOCAL/f"verdict-{j}.json"
        r=read(p)
        require(r["settings"]==fixed and r["code"]==sha(__file__),"Wrong test")
        entries.extend(r["rows"]);hashes.append(sha(p))
    require(len(entries)==len(set(v["index"]for v in entries))==len(inputs()),"Missing task")
    table={}
    for k in POLICIES:
        groups=defaultdict(Counter)
        for t in entries:
            d=t["components"][k]
            z=groups[t["source"]]
            z.update(cases=1,available=int(t["supported"]),eligible=int(t["reserved"]>=8),extra=int(d["retry"]),
                   retained=int(d["retained"]),correct=int(d["ok"]),full=int(d["complete"]),
                   disagreement=int(d["failed"]),calls=d["inputs"],unique=d["distinct"],programs=d["expressions"])
        totals=sum((groups[a]for a in ("fit","development","keon","algorithms")),Counter())
        print(k,dict(totals),[(s,groups[s]["correct"],groups[s]["disagreement"])
                                    for s in ("library","nonlinear","delayed")],flush=True)
        table[k]=dict(groups=groups,existing=totals,ms=np.percentile([t["components"][k]["time"]for t in entries],
                           [50,95]).tolist())
    print(seal(OUT/"results.json",dict(grade=hashes,decisions=fixed,methods=table)))


if __name__=="__main__":
    if sys.argv[1]=="setup":print(seal(OUT/"settings.json",pin()))
    if sys.argv[1]=="predict":choose(int(sys.argv[2]))
    if sys.argv[1]=="commit":print(commit())
    if sys.argv[1]=="assess":assess(int(sys.argv[2]))
    if sys.argv[1]=="report":report()
