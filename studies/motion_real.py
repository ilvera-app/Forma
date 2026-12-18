"""Check the predictive mechanism on existing isolated routines, including invalid domains."""
from __future__ import annotations

from collections import Counter,defaultdict
from pathlib import Path
import itertools
import random
import sys
import time

from .motion import CACHE,OUT
from .outcomes import curriculum
from .project_predict import ROOT,reveal
from forma import induction,lab,motion,sequence,loop
from forma.contracts import Collection
from forma.concepts import Term,execute
from forma.paths import read,sha,seal,key,require,HOME
from forma.targets import Unit,guest

LOCAL=CACHE/"actual"
REPORT=OUT/"actual"
PARTS=4


def pinned():
    return dict(boundary=sha(Path(__file__).with_name("MOTION_REAL.md")),script=sha(__file__),
        versions={m.__name__:sha(m.__file__)for m in (lab,induction,motion,sequence,loop)})


def roster():
    inputs=[]
    for group in ("fit","development"):
        for t in curriculum(group):
            if sequence.suitable(t["rows"]):
                inputs.append(dict(source=group,subject=t["subject"],text=t["code"],name=t["function"],rows=t["rows"]))
    for label in ("keon","algorithms"):
        p=reveal(ROOT/"control"/label)
        census=Collection(p)
        for t in census.contracts.values():
            if sequence.suitable(t.examples):
                inputs.append(dict(source=label,subject=t.address,text=t.unit.source,name=t.unit.name,rows=t.examples))
    for label,lines in {
        "library":[
           "return len(xs)", "return sum(xs)", "import math\nreturn math.prod(xs)",
           "return sum(i * i for i in xs)", "return sum(i * i * i for i in xs)",
           "import itertools\nreturn sum(itertools.accumulate(xs))",
           "import itertools\nreturn sum(itertools.accumulate(itertools.accumulate(xs)))",
           "return sum(j * x for j, x in enumerate(xs))",
           "return sum(xs[::2])", "return sum(xs[1::2])",
           "return sum(xs[::3])", "return sum(xs[::4])",
           "return sum(xs) ** 2","return len(xs) * sum(xs)","return (xs or [0])[-1]"],
        "nonlinear":[
           "return max(xs,default=0)", "return min(xs,default=0)","return sum(abs(x) for x in xs)",
           "return sum(x > 0 for x in xs)", "return len(set(xs))", "return sum(xs) // 3",
           "return sum(xs) % 5","return sum(xs) ** 4", "return sum(v == 1 for v in xs)",
           "return sorted(xs)[len(xs)//2] if xs else 0"],
        "delayed":[f"return sum(xs) + int(len(xs) >= {n})"for n in (4,11,13,16,24,28,29,30,31,40,52,60)]
    }.items():
        for j,body in enumerate(lines):
            text="def process(xs):\n    "+body.replace("\n","\n    ")+"\n"
            seed=[[[]]]
            (entry,),_=lab.execute([text],"process",seed)
            require(entry.results and entry.results[0]["ran"],"Unknown constructed source")
            inputs.append(dict(source=label,subject=f"{label}-{j}",text=text,name="process",
                     rows=[[[[]],entry.results[0]["value"]]]))
    rows=[]
    for i,job in enumerate(inputs):
        inp=seal(LOCAL/"work"/f"{i}.json",job)
        rng=random.Random(i*17213+8705)
        words=[[rng.randint(-2,2)if n%2==0 else rng.randint(1,2)for k in range(n)] for n in range(30,62)]
        unavailable={key(args[0])for args,_ in job["rows"]}
        private=[x for x in words if key(x)not in unavailable]
        require(len(private)==32,"Duplicate witness")
        rows.append(dict(index=i,source=job["source"],input=inp,unseen=seal(LOCAL/"private"/f"{i}.json",private)))
    print(Counter(r["source"]for r in rows),seal(REPORT/"roster.json",dict(test=pinned(),rows=rows)),flush=True)


def inventory():
    r=read(REPORT/"roster.json")
    require(r["test"]==pinned(),"Changed setting")
    return r["rows"]


def source(r):
    path=LOCAL/"work"/f"{r['index']}.json"
    require(sha(path)==r["input"],"Mismatched query")
    return read(path)


def predict(worker):
    started=time.perf_counter()
    for r in inventory()[worker::PARTS]:
        i=r["index"]
        target=LOCAL/"submitted"/f"{i}.json"
        if target.exists():
            require(read(target)["input"]==r["input"],"Unbound replay")
            continue
        data=source(r)
        args=[a for a,y in data["rows"]]
        expected=[y for a,y in data["rows"]]
        (base,),cost=lab.execute([data["text"]],data["name"],args)
        supported=base.matched(expected)and all(type(o["value"])is int for o in base.results)
        proposal=sequence.experiment(data["text"],data["name"],data["rows"])if supported else None
        seal(target,dict(input=r["input"],available=supported,base=base.summary(),cost=cost,proposed=proposal,
                         study=sha(REPORT/"roster.json")))
        print(worker,i,"acquired"if proposal and proposal["learned"]else "held",
              round(time.perf_counter()-started,2),flush=True)


def commit():
    hashes=[sha(LOCAL/"submitted"/f"{r['index']}.json")for r in inventory()]
    return seal(REPORT/"predictions.json",dict(campaign=sha(REPORT/"roster.json"),offers=hashes))

def grade(worker):
    fixed=read(REPORT/"predictions.json")
    stamp=sha(REPORT/"predictions.json")
    stats=[]
    for r in inventory()[worker::PARTS]:
        i=r["index"]
        data=source(r)
        output=LOCAL/"submitted"/f"{i}.json"
        private=LOCAL/"private"/f"{i}.json"
        require(sha(output)==fixed["offers"][i]and sha(private)==r["unseen"],"Unbound proposal")
        answer=read(output)
        proposal=answer["proposed"]
        calls=[[w]for w in read(private)]
        status=dict(index=i,source=r["source"],name=data["name"],initial=answer["available"],
               sought=0,proposed=False,confirmed=False,overlap=0,available=0,correct=0,scope=None,reason=None,trace=None)
        if proposal:
            status.update(sought=sum(len(t["calls"])for t in proposal["trace"]),
                          proposed=bool(proposal.get("proposal")),confirmed=bool(proposal["learned"]),
                          reason=proposal.get("reason"),time=proposal["ms"])
            seen={key(row)for b in proposal["trace"]for row in b["calls"]}
            status["overlap"]=sum(key(row)in seen for row in calls)
            require(status["overlap"]==0,"A probe was used in fitting")
        (baseline,),cost=lab.execute([data["text"]],data["name"],calls)
        actual={j:u["value"]for j,u in enumerate(baseline.results)if u["ran"] and
                type(u["value"])is int and u["value"].bit_length()<=128}
        status["available"]=len(actual)
        status["original"]=baseline.summary()
        if status["confirmed"]:
            term=Term.read(proposal["learned"])
            selected=[calls[j]for j in actual]
            if selected:
                simulation=execute(term,selected)
                unit=Unit("evaluate",("events",),term,tuple(selected))
                require(unit.text()==proposal["recheck"]["program"],"Different code")
                (emitted,),meta=guest().evaluate([unit])
                matched=sum(type(x)is int and x==y for x,y in zip(emitted or [],actual.values()))
                status.update(correct=matched,scope=meta,trace=dict(simulation=simulation,values=emitted))
        stats.append(status)
    print(worker,seal(LOCAL/f"graded-{worker}.json",dict(stamp=stamp,script=sha(__file__),rows=stats)),flush=True)


def report():
    stamp=commit()
    rows=[]
    proofs=[]
    for j in range(PARTS):
        p=LOCAL/f"graded-{j}.json"
        r=read(p)
        require(stamp==r["stamp"]and r["script"]==sha(__file__),"Different decision set")
        proofs.append(sha(p))
        rows.extend(r["rows"])
    require(len(rows)==len(inventory())==len(set(r["index"]for r in rows)),"Cases missing")
    table=defaultdict(Counter)
    details=[]
    for r in sorted(rows,key=lambda r:r["index"]):
        s=table[r["source"]]
        n=r["available"]
        ok=r["confirmed"]and r["correct"]==n and n>=8
        s.update(n=1,supported=int(r["initial"]),eligible=int(n>=8),attempts=r["sought"],
            suggested=int(r["proposed"]),retained=int(r["confirmed"]),success=int(ok),full=int(ok and n==32),
            disagreements=int(r["confirmed"]and r["correct"]!=n),unsupported=32-n)
        details.append({k:v for k,v in r.items()if k not in ("scope","trace","original")})
    for k,v in table.items():print(k,dict(v),flush=True)
    print(seal(REPORT/"results.json",dict(source=stamp,receipts=proofs,groups=table,cases=details)),flush=True)


if __name__=="__main__":
    if sys.argv[1]=="roster":roster()
    if sys.argv[1]=="predict":predict(int(sys.argv[2]))
    if sys.argv[1]=="commit":print(commit())
    if sys.argv[1]=="grade":grade(int(sys.argv[2]))
    if sys.argv[1]=="report":report()
