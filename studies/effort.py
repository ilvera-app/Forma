"""Compare a lighter proposal with the first eligible choice on the same board."""
from __future__ import annotations

from collections import Counter
import itertools
from pathlib import Path
import random
import sys
import time

from forma import effort,deliberate,lab,requirements,targets
from forma.engine import Engineer
from forma.experience import tasks
from forma.history import version
from forma.imagine import Situation
from forma.intent import Goal,readers
from forma.concepts import Term,execute,same
from forma.paths import read,key,digest,require,sha,seal,HOME,STATE
from forma.project import Project
from forma.transfer import phrase
from forma.world import Scene

LOCAL=STATE/"effort"
OUT=HOME/"results"/"effort"
TRIALS=4
POLICY=Path(__file__).with_name("EFFORT.md")


def cases():
    primary=[dict(item,row_type="development")for item in tasks()
                   if item["split"]=="development"and item["eligible"]]
    require(len(primary)==119,"Different earlier tasks")
    verbs=["bill","fold","assess","calculate","count","result","sample","adjust"]
    probes=[(1,0),(2,4),(3,5),(0,7),(-1,4),(7,-2),(-5,12),(21,31)]
    seq=[[],[1,2,3],[7,3],[0,9,7],[2],[-1,4,0],[5,4,7,2]]
    for family,example in enumerate([
           [([x,y],x*y)for x,y in probes],
           [([x,y],x+y)for x,y in probes],
           [([x,y],x-y)for x,y in probes],
           [([x,y],min(x,y))for x,y in probes],
           [([v],sum(v))for v in seq],
           [([v],list(reversed(v)))for v in seq],
           [([v],len(v))for v in seq],
           [([v],sorted(v))for v in seq]
        ]):
        for j,name in enumerate(verbs):
            primary.append(dict(name=name,prompt="Implement "+name+" using the local tests.",rows=example,
                         row_type="controlled",family=family,id=key([family,j])))
    return primary


def info():
    return dict(code=sha(__file__),contract=sha(POLICY),current=version()["local"],
                baseline=sha(HOME/"results/first/lock.json"))


def predict(worker):
    fixed=read(OUT/"start.json")
    require(info()==fixed,"Different policy")
    e=Engineer()
    began=time.monotonic()
    fields=readers().lang.local
    for j,item in enumerate(cases()):
        if j%TRIALS!=worker:continue
        destination=LOCAL/"predictions"/f"{j}.json"
        if destination.exists():
            require(read(destination)["pin"]==key(fixed),"Different prediction");continue
        raw=item["rows"]
        visible=raw[:2]if item["row_type"]=="development"else raw[:3]
        name=item["name"]
        brief=item["prompt"]
        project=Project.from_text("local",{"README.md":brief})
        names=tuple(f"x{i}"for i in range(len(visible[0][0])))
        goal=Goal(name,"proposed/"+name+".py",names,visible,[dict(source=key(v))for v in visible])
        limits=requirements.read_limits(brief,fields)
        ops=requirements.obligations(limits)
        controls=dict(attempts=1536,exploration=.5,verify=.5,innovation=.5)
        b=deliberate.imagine(goal,e.mind,e.library,project,brief,phrase(brief,fields),
                 controls,"same",e.panel,None,[],requirements=ops,readings=limits)
        scene=Scene("cost",project.name,project.revision,e.mind.identity)
        intent=scene.relate("request","source",dict(observations=visible))
        deliberate.register(scene,intent,b)
        checked,observed=deliberate.verify(scene,[b],controls)
        legal=[v for v in b.options if checked[v.candidate]["decision"]["satisfied"]]
        answer=effort.advice(b,legal)
        ids=[legal[0],answer[0]if answer else legal[0]]if legal else []
        emissions=[dict(term=s.term.code,program=s.program)for s in ids]
        seal(destination,dict(task=key([brief,visible]),count=len(visible),emissions=emissions,parameters=names,
            fit=answer[1]if answer else None,pin=key(fixed),eligible=len(legal),observed=observed,
            budget=b.search.evaluated,parts=len(b.search.matches)))
        if j//TRIALS%10==0:print(worker,j,round(time.monotonic()-began,1),flush=True)


def commit():
    require(info()==read(OUT/"start.json"),"Code changed")
    return seal(OUT/"predictions.json",dict(pin=sha(OUT/"start.json"),items=[sha(LOCAL/"predictions"/f"{j}.json")
                                           for j in range(len(cases()))]))

def grade():
    pin=commit()
    rows=[]
    units={}
    table={}
    for j,item in enumerate(cases()):
        t=read(LOCAL/"predictions"/f"{j}.json")
        n=t["count"]
        require(t["task"]==key([item["prompt"],item["rows"][:n]]),"Changed examples")
        expected=[]
        ids=[]
        for proposal in t["emissions"]:
            examples=item["rows"][n:]
            inputs=[x for x,y in examples]
            u=targets.Unit(item["name"],t["parameters"],Term.read(proposal["term"]),inputs)
            require(u.text()==proposal["program"],"Unexpected source")
            units[u.receipt()]=u
            ids.append(u.receipt())
            expected=[y for x,y in examples]
        rows.append(dict(group=item["row_type"],step=j,choice=ids,goal=expected,preference=t["fit"]))
    idlist=list(units)
    coverage=[]
    for j in range(0,len(units),16):
        keys=idlist[j:j+16]
        answers,receipt=targets.guest().evaluate([units[k]for k in keys])
        coverage.append(receipt)
        table.update(zip(keys,answers,strict=True))
    summary={"development":Counter(),"controlled":Counter()}
    evidence=[]
    for record in rows:
        d=summary[record["group"]]
        d["tasks"]+=1
        ids=record["choice"]
        if not ids:continue
        d["submitted"]+=1
        before,after=[key(table[i])==key(record["goal"])for i in ids]
        d.update(old=int(before),proposed=int(after),gained=int(after and not before),lost=int(before and not after))
        if record["preference"]:
            d["changed"]+=1
            added=[]
            for tag in ids:
                u=units[tag]
                # Measure the exact same calls in both alternatives, with no future labels.
                examples=cases()[record["step"]]["rows"][:2]
                args=[v[0]for v in examples]*24
                if record["group"]=="controlled"and len(args[0])==2:
                    args=[[i,399-i]for i in range(32,400,4)]
                (actual,),stats=lab.execute([u.text()],u.name,args,mode="exact")
                added.append(dict(source=actual.source,fuel=stats["fuel"],count=len(actual.results),
                        available=sum(p["ran"]for p in actual.results),observations=key(actual.results)))
            evidence.append(dict(before=before,after=after,effort=added,position=record["step"],
                                 same=added[0]["observations"]==added[1]["observations"]))
    print(summary,flush=True)
    print("fuel",[(x["effort"][0]["fuel"],x["effort"][1]["fuel"],x["same"])for x in evidence[:10]],flush=True)
    print(seal(OUT/"results.json",dict(pin=pin,summary=summary,evidence=evidence,
            records=seal(LOCAL/"graded.json",dict(outputs=table,rows=rows,usage=coverage)))),flush=True)


if __name__=="__main__":
    if sys.argv[1]=="setup":print(seal(OUT/"start.json",info()))
    if sys.argv[1]=="predict":predict(int(sys.argv[2]))
    if sys.argv[1]=="grade":grade()
