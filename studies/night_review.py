"""Freeze the three artifacts first. External labels have no route back to practice."""
from __future__ import annotations

from collections import defaultdict,Counter
from functools import partial
from pathlib import Path
import sys
import numpy as np
from forma import coach
from forma.education import ruling
from forma.engine import Engineer
from forma.joint import Joint
from forma.paths import require,seal,sha,key,STATE,MODELS,HOME,read,component_name
from . import night,retest,additional

TAGS=("old","student","random")


def material(name):
    folder=night.OUT/component_name(name)
    status=read(folder/"finished.json")
    header=read(folder/"frozen.json")
    require(status["pin"]==sha(folder/"frozen.json")and (status["elapsed"]>=header["seconds"] if "seconds"in header else status["block"]==header["blocks"])and
            status["stage"]=="finished"and status["versions"]["old"]==sha(night.PARENT),"Incomplete run")
    archived=HOME/"results/versions/tested/snapshot/studies"
    source,protocol=(archived/"night.py",archived/"OVERNIGHT.md") if "seconds"in header else (night.__file__,night.CONTRACT)
    require(header["code"]==sha(source)and header["contract"]==sha(protocol),"Changed trainer")
    require(all(sha(HOME/"forma"/p)==v for p,v in header["modules"].items()),"Changed runtime")
    models={k:Joint(folder/(k+".npz"))for k in TAGS}
    require({k:v.identity for k,v in models.items()}==status["versions"],"Export changed")
    return folder,status,models


def audit(name):
    folder,state,models=material(name)
    ledger=None
    totals=Counter()
    for i in range(1,state["block"]+1):
        block=read(folder/"blocks"/f"{i:05d}.json")
        require(block["block"]==i,"Missing block")
        if "after" in block:
            require(block["global_steps"]==totals["updates"]+block["updates_per_track"],"Step reset")
            if i>1:
                require(previous["after"]==block["before"]and previous["next_teacher"]==block["teacher"],"Reset")
            require(all(block["parent"][t]==(state["versions"]["old"]if i==1 else previous["outputs"][t]["hash"])
                    for t in night.TRACKS),"Weight reset")
            require(sha(night.ROOT/name/block["file"])==block["checkpoint"],"Changed optimizer snapshot")
            previous=block
        else:require(block["seed"]==night.SEED+i,"Wrong legacy seed")
        ledger=key([ledger,block])
        for k,r in block["outputs"].items():
            f=night.ROOT/name/r["name"]
            require(sha(f)==r["hash"]and r["parity"]<.00025,"Changed weights")
        totals["generated"]+=block["generated"]["count"]
        totals["rejected_situations"]+=sum(block["generated"]["errors"].values())
        totals["updates"]+=block["updates_per_track"]
        totals["comparisons"]+=block["comparisons_per_track"]
        totals["milliseconds"]+=round(block["wall"]*1000)
    require(ledger==state["ledger"] and all(totals[k]==state[k]for k in ("generated","updates","comparisons")),
            "Changed training ledger")
    print(seal(folder/"audit.json",dict(pin=sha(folder/"finished.json"),blocks=state["block"],ledger=ledger,
               totals=totals,models=state["versions"],code=sha(__file__))),totals)


def evaluate(name):
    folder,state,models=material(name)
    require(not read(folder/"frozen.json")["pilot"],"No judge for pilot")
    original,inputs=coach.inventory()
    require(inputs==read(folder/"frozen.json")["train_inputs"],"Changed fit set")
    held,judge=coach.validation()
    fit={s.group for rows in original.values()for s in rows}
    review={s.group for rows in held.values()for s in rows}
    require(not fit&review,"Practice overlapped validation")
    tables={}
    for tag,m in models.items():
        by=defaultdict(lambda:defaultdict(list))
        for q,examples in held.items():
            for r in examples:
                pred=m.read(q,r.x)
                by[coach.question(q,r)][r.group].append(float(np.mean((pred.p-r.y)**2)))
        require(len(by)==14,"Incomplete judge")
        tables[tag]={q:{g:float(np.mean(z))for g,z in groups.items()}for q,groups in by.items()}
    keys=sorted(tables["old"])
    summary={tag:{q:float(np.mean(list(tab[q].values())))for q in keys} for tag,tab in tables.items()}
    rng=np.random.default_rng(86432)
    differences={}
    for tag in ("old","random"):
        matrix=[];gains={}
        for q in keys:
            delta=np.array([v-tables["student"][q][g]for g,v in tables[tag][q].items()])
            means=delta[rng.integers(len(delta),size=(1200,len(delta)))].mean(1)
            matrix.append(means)
            gains[q]=float(delta.mean())
        sample=np.array(matrix).mean(0)
        differences[tag]=dict(by_question=gains,average=float(np.mean(list(gains.values()))),
                  interval=np.quantile(sample,[.025,.975]).tolist())
    scores=dict(error=summary,improvement=differences,groups={q:len(tables["old"][q])for q in keys},
           average={tag:float(np.mean(list(values.values())))for tag,values in summary.items()})
    result=ruling(scores)
    print(seal(folder/"validation.json",dict(source=sha(folder/"finished.json"),overlap=0,held=judge,
           group_counts=[len(fit),len(review)],score=scores,verdict=result,code=sha(__file__))))
    print(scores["average"],result,flush=True)


def study(name,tag,stage):
    folder,state,models=material(name)
    require(tag in TAGS and not read(folder/"frozen.json")["pilot"],"Wrong contest")
    label=component_name(name+"-"+tag)
    if stage=="predict":
        src=retest.sources()
        original=read(HOME/"results/delivery/revision.json")["files"]
        require(all(src.get(k)==v for k,v in original.items()),"Original implementation differs from delivery")
        additions=set(src)-set(original)
        require(additions<={"forma/apprentice.py","forma/identify.py","forma/tryout.py"} and
                not any(k in sys.modules for k in ("forma.apprentice","forma.identify","forma.tryout")),
                "Different implementation in the standard comparison")
        def freeze(n):
            return seal(HOME/"results"/component_name(n)/"revision.json",
                   dict(learner=state["versions"][tag],arm=tag,parent=sha(HOME/"results/delivery/revision.json"),
                       predictor=sha(retest.__file__),runner=sha(__file__),public=sha(retest.PUBLIC),
                       runtime=key(src),
                       budget=320,experiment=sha(folder/"finished.json")))
        retest.freeze=freeze
        retest.Engineer=partial(Engineer,mind=models[tag])
        retest.run(label)
        records=read(STATE/"evaluation"/label/"forecasts.json")
        require(len(records)==161 and not any("error"in t for t in records),"Incomplete run")
        print(seal(folder/(tag+"-answers.json"),dict(model=models[tag].identity,release=label,
              sealed=sha(STATE/"evaluation"/label/"forecasts.json"),implementation=freeze(label))))
    elif stage=="score":
        for variant in TAGS:
            record=read(folder/(variant+"-answers.json"))
            require(sha(STATE/"evaluation"/record["release"]/"forecasts.json")==record["sealed"],"Edited answers")
        retest.grade(label)
        additional.grade(label)
    else:raise ValueError("Unknown phase")


def report(name):
    folder,state,models=material(name)
    outcomes={}
    programs={}
    basic={}
    extra={}
    for t in TAGS:
        path=HOME/"results"/(name+"-"+t)
        response=read(path/"whole.json")
        basic[t]=response["summary"]
        extra[t]=read(path/"additional.json")["summary"]
        outcomes[t]={v["id"]:bool(v.get("solved"))for v in response["records"]}
        programs[t]={v["id"]:v["program"]for v in read(STATE/"evaluation"/(name+"-"+t)/"forecasts.json")}
    same={v["id"]:v["program"]for v in read(STATE/"evaluation/delivery/forecasts.json")}
    comparisons={}
    for t in ("random","old"):
        common=outcomes[t]
        s=outcomes["student"]
        require(set(common)==set(s),"Different tasks")
        comparisons[t]=dict(gained=[k for k in s if s[k]and not common[k]],lost=[k for k in s if not s[k]and common[k]],
            changed=sum(v!=programs[t][k]for k,v in programs["student"].items()))
    judge=read(folder/"validation.json")
    from math import comb
    reasons=list(judge["verdict"]["reasons"])
    later={}
    for tag in TAGS:
        path=HOME/"results"/(name+"-"+tag)
        later[tag]={v["id"]:v["passed"]for v in read(path/"additional.json")["results"] if "passed" in v}
    shared=sorted(set.intersection(*(set(xs) for xs in later.values())))
    harder={tag:sum(v[i]for i in shared)for tag,v in later.items()}
    for tag,c in comparisons.items():
        w,l=len(c["gained"]),len(c["lost"])
        n=w+l
        c["paired_p"]=min(1.,2*sum(comb(n,k)for k in range(min(w,l)+1))/2**n)
        if w<=l or c["paired_p"]>=.05:reasons.append("No clear paired coding gain over "+tag)
        if basic["student"]["false"]>basic[tag]["false"]:reasons.append("More wrong previews than "+tag)
        if not shared or harder["student"]<harder[tag]:reasons.append("No common evidence or stricter regression against "+tag)
    if same!=programs["old"]:reasons.append("Parent replay changed")
    decision=dict(decision="keep incumbent"if reasons else "research candidate",
                  reasons=reasons,automatic_release=False,permission=None)
    print(seal(folder/"comparison.json",dict(code=sha(__file__),source=sha(folder/"finished.json"),
            validation=sha(folder/"validation.json"),audit=sha(folder/"audit.json"),scores=basic,extended=extra,
            differences=comparisons,exact_replay=same==programs["old"],unchanged=sha(night.PARENT)==models["old"].identity,
            decision=decision,harder=dict(ids=shared,passed=harder),release=False)),comparisons,same==programs["old"])


if __name__=="__main__":
    action,name=sys.argv[1:3]
    if action in ("predict","score"):study(name,sys.argv[3],action)
    else:{"audit":audit,"evaluate":evaluate,"report":report}[action](name)
