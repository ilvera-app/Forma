"""Indistinguishable initial projects. Learn after evidence separates their owners' requirements."""
from __future__ import annotations

import itertools,json,random,time,sys
from collections import Counter
import numpy as np

from forma import inversion,lab
from forma.partner import reconstruct,offer
from forma.concepts import Term,execute,same
from forma.engine import Engineer,Settings
from forma.history import History,version
from forma.project import Project
from forma.paths import HOME,STATE,seal,sha,key,require,component_name,read,canonical,digest
from forma.linked import link

PROTOCOL=HOME/"studies/COMPACT.md"
N=16
MEASURE=STATE/"twins"
OUT=HOME/"results/inverse/twins"
RATES=(min,max,lambda x,y:x+y,lambda x,y:x*y)
POSITIVES=((0,7),(3,3),(4,9),(1,5),(11,6),(2,0),(2,4),(12,7),(9,1))
NEGATIVES=((-1,-2),(-2,3),(3,-1),(-7,0),(0,-5),(-1,4),(-4,-2),(5,-1))
METHODS=("plain","short","symbolic","compact")
FOLLOW=("net","unsigned")
NAMES=("beech","sable","topaz","almond","olive","clay","onyx","opal","ochre","silver","copper","pearl")


def world(j,variant):
    rng=random.Random(1376+j)
    names=rng.sample(NAMES,2)
    a,b=names
    operations=[j//4,j%4]
    rows=list(POSITIVES)
    rng.shuffle(rows)
    if variant in FOLLOW:rows.extend(NEGATIVES)
    files={"pkg/__init__.py":""}
    for x in names:
        files["pkg/"+x+".py"]=f"def {x}(first: int, second: int) -> int:\n    return 0\n"
    source=f"from pkg.{a} import {a}\nfrom pkg.{b} import {b}\n"
    check="from pkg.partner import estimate, invoice\n"
    for label,sign in zip(["estimate","invoice"],[1,-1]):
        t=rng.randint(1,7)
        u=sign*rng.randint(1,7)
        bias=rng.randint(-6,6)
        source+=f"\n\ndef {label}(x, y):\n    return {t} * {a}(x, y) + {u} * {b}(x, y) + {bias}\n"
        check+=f"\n\ndef test_{label}():\n"
        for x,y in rows:
            left,right=[RATES[k](x,y)for k in operations]
            if variant=="unsigned":left,right=abs(left),abs(right)
            result=t*left+u*right+bias
            check+=f"    assert {label}({x}, {y}) == {result}\n"
    files["pkg/partner.py"]=source
    files["tests/test_partner.py"]=check
    p=Project.from_text("Store"+str(j),files)
    return p,f"Fix {a} and {b}.",dict(zip(names,operations))


def spec():
    return dict(model=version()["local"],script=sha(__file__),contract=sha(PROTOCOL),
                cases=N,inputs=key([world(j,"early")[0].revision for j in range(N)]),budget=420)


def begin(label):
    print(seal(OUT/component_name(label)/"policy.json",spec()),flush=True)


def stamp(label):
    path=OUT/component_name(label)/"policy.json"
    require(spec()==read(path),"Changed model")
    return sha(path)


def submit(agent,h,j,variant):
    p,brief,slots=world(j,variant)
    protect=("pkg/partner.py","tests/test_partner.py")
    direction={k:"shortest"for k in slots}if variant=="short"else {}
    settings=Settings(method="literal"if variant=="symbolic"else"shared",prefer_component=variant in ("compact",*FOLLOW))
    proposed=agent.pursue(h,p,brief,settings,protected=protect,direction=direction)
    c=offer(proposed)
    output=proposed.brief["decision"]
    unit=dict(status=output["status"],answers={},verified=h.confirm(proposed),
             derivation=proposed.brief.get("derived"),seconds=proposed.times["total"]/1000,
             reasons=output["reasons"][:3],counterexamples=proposed.brief.get("alternatives",[]))
    require(output["authorization"]is None and output["external_changes"]==0,"Invalid decision")
    if c:
        branch=reconstruct(p,proposed,protect)
        for t in c["targets"]:
            addr,name=t["path"],t["name"]
            fn=link(branch,addr,name)
            unit["answers"][name]=dict(id=t["id"],program=fn.source,term=t["relation"])
        require(set(unit["answers"])==set(slots),"Dropped function")
    return unit


def predict(label,worker):
    pin=stamp(label)
    agent=Engineer()
    for j in range(worker,N,4):
        folder=MEASURE/label/str(j)
        result=folder/"predictions.json"
        if result.exists():
            require(read(result)["pin"]==pin,"Resume mismatch")
            continue
        decisions={}
        sequence=["short","symbolic","plain","compact"]
        random.Random(j+77).shuffle(sequence)
        for mode in sequence:
            with History.workspace(folder/(mode+".sqlite"),separate=True)as diary:
                answer=submit(agent,diary,j,mode)
                decisions[mode]=answer
                diary.audit()
                if mode=="compact":
                    # The exact same earlier evidence and active memory precede each successor.
                    origin=diary.tip
                    earlier=key(diary.recall("Store"+str(j),"procedure",[]))
                    for next_ in FOLLOW:
                        decisions[next_]=submit(agent,diary,j,next_)
                        diary.rollback(origin)
                        require(key(diary.recall("Store"+str(j),"procedure",[]))==earlier,"Crossed evidence")
                    diary.audit()
        print(j,seal(result,dict(pin=pin,items=decisions)),flush=True)
    require(pin==stamp(label),"Source changed")


def commit(label):
    pin=stamp(label)
    files={}
    for j in range(N):
        f=MEASURE/label/str(j)/"predictions.json"
        require(read(f)["pin"]==pin,"Unsealed")
        files[str(j)]=sha(f)
    print(seal(OUT/label/"predictions.json",dict(pin=pin,files=files)),flush=True)


def grade(label):
    output=OUT/label
    frozen=read(output/"predictions.json")
    require(frozen["pin"]==stamp(label),"Uncommitted answers")
    rows=[[x,y]for x,y in itertools.product(range(-6,7),repeat=2)]
    results=[]
    stats=Counter()
    for j in range(N):
        f=MEASURE/label/str(j)/"predictions.json"
        require(sha(f)==frozen["files"][str(j)],"Altered answer")
        data=read(f)["items"]
        slots=world(j,"early")[2]
        table={}
        for name,method in slots.items():
            texts=sorted({d["answers"][name]["program"]for d in data.values()if d["answers"]})
            if not texts:continue
            outputs,charge=lab.execute(texts,name,rows,mode="exact")
            for code,out in zip(texts,outputs,strict=True):
                key_=name,code
                table[key_]=out
        for mode,d in data.items():
            proposed=bool(d["answers"])
            fields=FOLLOW if mode not in FOLLOW else (mode,)
            for scenario in fields:
                judgments=[]
                for name,record in d["answers"].items():
                    t=Term.read(record["term"])
                    require(t.identity==record["id"],"Incorrect expression")
                    y=execute(t,rows)
                    out=table[name,record["program"]]
                    agrees=bool(y)and len(y)==len(out.results)and all(v["ran"]and same(v["value"],known)
                           for v,known in zip(out.results,y,strict=True))
                    expected=[RATES[slots[name]](x,z)for x,z in rows]
                    if scenario=="unsigned":expected=list(map(abs,expected))
                    correct=agrees and all(same(v,y0)for v,y0 in zip(y,expected,strict=True))
                    judgments.append(dict(name=name,correct=correct,agrees=agrees,code=key(record["program"])))
                done=proposed and all(r["correct"]for r in judgments)
                results.append(dict(project=j,policy=mode,answers=judgments,success=done,valid=proposed,
                          scenario=scenario,disputes=len(d["counterexamples"]),status=d["status"]))
                stats[mode,scenario]+=int(done)
    summary={}
    for mode in [*METHODS,*FOLLOW]:
        items=[q for q in results if q["policy"]==mode]
        summary[mode]=dict(solved=sum(q["success"]for q in items),total=len(items),net=stats[mode,"net"],
                absolute=stats[mode,"unsigned"],answered=sum(q["valid"]for q in items),
                actions=sum(len(q["answers"])for q in items),helpers=sum(t["correct"]for q in items for t in q["answers"]))
        print(mode,summary[mode])
    print(seal(output/"results.json",dict(pin=sha(output/"predictions.json"),summary=summary,ledger=results,n=len(rows))))


if __name__=="__main__":
    act,label=sys.argv[1:3]
    if act=="predict":predict(label,int(sys.argv[3]))
    else:{"setup":begin,"commit":commit,"grade":grade}[act](label)
