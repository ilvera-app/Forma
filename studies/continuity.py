"""Two-time prediction with fixed additional evidence, then a different readout process."""
from __future__ import annotations

from collections import Counter
import itertools
from pathlib import Path
import random
import sys
import time
import numpy as np

from forma.concepts import Term, arg, literal, execute, same
from forma.continuity import preference
from forma.paths import STATE,HOME,MODELS,read,sha,key,require,seal,save
from forma.imagine import Situation
from forma.transfer import Library
from forma.joint import Joint
from forma.quality import default_models,plan
from forma.python_edge import definition
from forma.targets import Unit,guest

ROOT=STATE/"continuity"
REPORT=HOME/"results/continuity"
PLAN=Path(__file__).with_name("CONTINUITY.md")
METHODS=["soft","related","continuity"]
WIDTH=320
NUM_SHARDS=4
OLD=STATE/"inquiry"
SMALL=STATE/"finite-interface"
PUBLIC=("forma/imagine.py","forma/quality.py","forma/construct.py","forma/concepts.py",
        "forma/continuity.py","forma/transfer.py","forma/joint.py","forma/python_edge.py",
        "models/whole.npz","models/whole-concepts.npz","models/whole-concepts.json")


def pairs(t,rows):
    values=execute(t,rows)
    require(values is not None,"Invalid task")
    return [[list(r),y]for r,y in zip(rows,values,strict=True)]


def generate():
    rng=random.Random(51829)
    domain=list(itertools.product(range(-6,7),repeat=2))
    names=("combine","difference","product","larger","smaller")
    def leaf():
        return rng.choice([arg(0),arg(1),arg(1),arg(0),literal(0),literal(1),literal(-1),literal(2)])
    def expr(depth):
        if not depth:return leaf()
        if rng.randrange(5)==0:
            return Term(rng.choice(["negate","magnitude"]),(expr(depth-1),))
        return Term(rng.choice(names),(expr(depth-1),leaf()))
    used=set()
    public=[]
    later={}
    attempts=0
    while len(public)<480:
        attempts+=1
        require(attempts<50000,"Insufficient variation")
        t=expr(rng.randint(1,3))
        if not t.uses:continue
        if len(public)<240:
            group="extend"
            fresh=Term(rng.choice(names),(t,leaf()))
        else:
            group="replace"
            if len(t.args)==2 and rng.randrange(2):
                fresh=Term(rng.choice(names),t.args)
            else:
                test=Term(rng.choice(["equal","above","at_most"]),(leaf(),leaf()))
                fresh=Term("choose",(test,expr(rng.randint(0,2)),t))
        if not fresh.uses:continue
        x=execute(t,domain)
        y=execute(fresh,domain)
        if len(set(y))<2 or key(y) in used:continue
        yes=[i for i in range(len(x))if x[i]==y[i]]
        no=[i for i in range(len(x))if x[i]!=y[i]]
        if len(yes)<3 or len(no)<3:continue
        used.add(key(y))
        given=rng.sample(yes,3)+rng.sample(no,2)
        shown=[domain[i]for i in given]
        rest=[row for i,row in enumerate(domain)if i not in given]
        for tag,want in [(group,fresh),("unchanged",t)]:
            k=tag+"/"+str(len(public))
            public.append(dict(id=k,cohort=tag,previous=t.code,rows=pairs(want,shown)))
            later[k]=pairs(want,rest)
    seal(ROOT/"synthetic.json",public)
    seal(ROOT/"future/test.json",later)
    tasks=list(public)
    for folder,item,tag in [(OLD,"public","earlier"),(SMALL,"visible","library")]:
        values=read(folder/"observed.json")
        for t in read(folder/(item+".json")):
            ident=t["identity"]
            rows=t["inputs"][:2]+[[a,b] for a,b in zip(t["available"][:4],values[ident]["values"][:4],strict=True)]
            tasks.append(dict(id=ident,cohort=tag,previous=None,rows=rows))
    require(len(set(t["id"]for t in tasks))==len(tasks)==640,"Duplicate identifier")
    seal(ROOT/"public.json",tasks)
    print(Counter(t["cohort"]for t in tasks))
    print(seal(REPORT/"protocol.json",fingerprint()))


def fingerprint():
    return dict(precommit=sha(PLAN),script=sha(__file__),cases=sha(ROOT/"public.json"),
                engine={f:sha(HOME/f)for f in PUBLIC},budget=WIDTH,
                controls=METHODS,ranking="quality.plan, one anonymous relation, no taste or natural language")


def run(t,mind,memory):
    models=default_models()[0],mind.branch("survive")
    def predict(rows,previous,option):
        start=time.perf_counter()
        sit=Situation(rows)
        recalled,_=memory.suggest(mind,sit)
        if previous:recalled=[previous.code]+[c for c in recalled if key(c)!=previous.identity]
        result,details=plan(mind,sit,"",None,recalled=recalled,budget=WIDTH,models=models,
                           prior=previous if option!="soft"else None,retain=option=="continuity")
        require(result.evaluated<=WIDTH,"Exceeded budget")
        best=result.matches[0].t if result.matches else None
        return dict(answer=best.code if best else None,used=result.evaluated,offered=result.offered,
                    choices=len(result.matches),ms=round(1000*(time.perf_counter()-start),5))

    proposal=t["previous"]or predict(t["rows"][:2],None,"soft")["answer"]
    last=Term.read(proposal) if proposal else None
    outcome={}
    for mode in METHODS:
        if not last and mode!="soft":
            outcome[mode]=outcome["soft"]
        else:
            outcome[mode]=predict(t["rows"],last,mode)
    return dict(id=t["id"],cohort=t["cohort"],proposal=proposal,
                count=len(t["rows"]),results=outcome)


def decisions(part):
    require(fingerprint()==read(REPORT/"protocol.json"),"Changed program")
    tasks=read(ROOT/"public.json")
    mind=Joint()
    memory=Library(name="whole-concepts")
    records=[]
    for i,t in enumerate(tasks[part::NUM_SHARDS]):
        if i%20==0:print(part,i,flush=True)
        try:
            item=run(t,mind,memory)
        except (ValueError,TypeError,ArithmeticError,IndexError) as err:
            item=dict(id=t["id"],cohort=t["cohort"],error=str(err),results={})
        records.append(item)
    print(seal(ROOT/("decisions-"+str(part)+".json"),records))


def commit():
    require(fingerprint()==read(REPORT/"protocol.json"),"Different decision boundary")
    rows=[r for i in range(NUM_SHARDS) for r in read(ROOT/("decisions-"+str(i)+".json"))]
    require(sorted(r["id"]for r in rows)==sorted(t["id"]for t in read(ROOT/"public.json")),"Incomplete")
    print(Counter(r.get("error","ok")for r in rows))
    print(seal(REPORT/"submission.json",dict(bundle=sha(REPORT/"protocol.json"),rows=rows)))


def grade():
    frozen=read(REPORT/"submission.json")
    require(frozen["bundle"]==sha(REPORT/"protocol.json"),"Decision boundary")
    held={**read(ROOT/"future/test.json"),**read(OLD/"reserved/later.json"),**read(SMALL/"reserved.json")}
    public={q["id"]:q["rows"]for q in read(ROOT/"public.json")}
    scored=[]
    for record in frozen["rows"]:
        answers={}
        ident=record["id"]
        tests=held[ident]
        for mode,decision in record["results"].items():
            if not decision["answer"]:continue
            idea=Term.read(decision["answer"])
            samples=public[ident]
            observed=execute(idea,[r for r,y in samples])
            require(observed is not None and all(same(v,y)for v,(r,y)in zip(observed,samples,strict=True)),
                    "Earlier tests failed")
            subsequent=execute(idea,[r for r,y in tests])
            good=(subsequent is not None and all(same(v,y)for v,(r,y)in zip(subsequent,tests,strict=True)))
            answers[mode]=good
        scored.append(dict(id=ident,cohort=record["cohort"],prior=bool(record.get("proposal")),
                    witnesses=len(tests),scores=answers))
    summary={}
    for g in sorted(set(r["cohort"]for r in scored)):
        group=[r for r in scored if r["cohort"]==g]
        report=dict(n=len(group),prior=sum(s["prior"]for s in group),tests=sum(s["witnesses"]for s in group))
        for mode in METHODS:
            runs=[r["results"][mode] for r in frozen["rows"]if r["cohort"]==g and mode in r["results"]]
            report[mode]=dict(solved=sum(bool(r["scores"].get(mode))for r in group),
                  offered=sum(mode in r["scores"]for r in group),
                  wins=sum(bool(r["scores"].get(mode)) and not r["scores"].get("soft")for r in group),
                  losses=sum(bool(r["scores"].get("soft")) and not r["scores"].get(mode)for r in group),
                  mean=float(np.mean([d["used"]for d in runs])),millis=float(np.mean([d["ms"]for d in runs])))
        summary[g]=report
        print(g,report)
    save(REPORT/"results.json",dict(submission=sha(REPORT/"submission.json"),summary=summary,cases=scored,
                                   scope="shared proposer's behavioral forecast, not executed changes"))


if __name__=="__main__":
    cmd=sys.argv[1]
    if cmd.isdigit():decisions(int(cmd))
    else:{"generate":generate,"commit":commit,"grade":grade}[cmd]()
