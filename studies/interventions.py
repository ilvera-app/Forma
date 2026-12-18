"""Commit anonymous source edits without opening a correction or a location hint."""
from __future__ import annotations

from collections import Counter
import sys
import time
import numpy as np

from . import transactions
from .induction import FOLDS,SEEDS,learned,inputs,fold,scratch
from .public_data import SOURCE,REPORT,POLICY
from forma import amend,change,natural,repair
from forma.mind import Mind
from forma.paths import read,key,digest,require,sha,seal,save,canonical,HOME,MODELS

PARTS=6
CAP=64
NAMES=("previous","old_cost","old_random","old_extended","shortest","random","counts","natural",
       "joint","affinity","second","third","mean")


def pins():
    return dict(predictor=sha(__file__),practice=transactions.pins(),data=sha(SOURCE/"sets.json"),
            plan=sha(POLICY),world=sha(change.__file__),reports=[
              sha(REPORT/f"revision-{s}.json")for s in SEEDS],grammar=sha(scratch(-1)),
              fixed=sha(MODELS/"natural.json"),features=sha(natural.__file__))


def directory(part,study):
    require(part in ("development","transfer")and study in ("crossfit",),"Unscheduled split")
    return REPORT/study/part


def readers():
    experience,baseline=change.experience()
    records=[]
    for seed in SEEDS[1:]:
        data=read(REPORT/f"revision-{seed}.json")
        learner=Mind(SOURCE/"natural"/f"revision-{seed}.npz")
        require(data["weights"]==learner.identity and data["grammar"]==sha(scratch(-1)),"Unexpected challenger")
        records.append(learner)
    return experience,repair.teacher(),records


def select(source,engine,study):
    before=time.perf_counter()
    experience,previous,controls=engine
    program,k,marks=transactions.build(source,experience)
    built=time.perf_counter()
    actions=program.actions
    require(len(actions)>0 and k>0,"No changes available")
    cost=np.asarray([a.cost for a in actions],dtype="f")
    old_prior=previous.read("repair",program.matrix(actions[:k]))
    old=change.earlier(cost[:k],old_prior.logits)
    basis=time.perf_counter()
    guess=change.estimate(program,actions,marks,previous)
    score=guess.scores()
    estimated=time.perf_counter()
    # Restrict controls to the same observation. No problem identity or order.
    left,right=[m.read("repair",guess.raw).logits for m in controls]
    score.update(previous=old,old_cost=-cost[:k],second=left,third=right,mean=(guess.first.logits+left+right)/3)
    rng=np.random.default_rng(int(key(["program",source])[:16],16))
    score.update(random=rng.random(len(actions)),old_random=rng.random(k))
    require(set(score)==set(NAMES),"Missing comparison")
    order={}
    # A slot is one raw reversible edit. Malformed results count. Duplicate syntax cannot increase recall.
    ties=np.asarray(sorted(range(len(actions)),key=lambda i:(actions[i].start,actions[i].end,actions[i].identity)))
    for name in NAMES:
        values=score[name]
        population=ties[ties<len(values)]
        indices=population[np.argsort(-values[population],kind="stable")[:CAP]]
        order[name]=indices.tolist()
    elapsed=time.perf_counter()
    return dict(base=k,interventions=[[a.start,a.end,a.new] for a in actions],
                order=order,source=digest(source.encode()),
                ms=[round(1000*(b-a),3)for a,b in [(before,built),(built,basis),(basis,estimated),(estimated,elapsed)]])


def predict(part,study,index):
    require(0<=index<PARTS,"Invalid shard")
    root=directory(part,study)
    if part=="transfer":
        require((root.parent/"choice.json").is_file(),"Specify a policy using development only")
    tag=pins()
    materials=inputs(part)[index::PARTS]
    engine=readers()
    outputs={}
    start=time.monotonic()
    for i,row in enumerate(materials):
        require("after" not in row,"Target leaked")
        try:
            proposal=select(row["source"],engine,study)
        except (ValueError,TypeError,SyntaxError,RecursionError,OverflowError,UnicodeError,IndexError)as e:
            proposal=dict(unsupported=type(e).__name__+" "+str(e)[:100])
        outputs[row["id"]]=proposal
    require(tag==pins(),"World changed during decision")
    seal(root/f"offers-{index}.json",dict(pins=tag,output=outputs))
    print(part,index,len(outputs),Counter(p.get("unsupported","ready")for p in outputs.values()),
          round(time.monotonic()-start,1),flush=True)


def commit(part,study):
    root=directory(part,study)
    manifest=read(REPORT/"inventory.json")
    tables=[root/f"offers-{i}.json" for i in range(PARTS)]
    fixed=pins()
    expected={v["id"]:v for v in inputs(part)}
    supplied=set()
    for table in tables:
        record=read(table)
        require(record["pins"]==fixed,"Changed models")
        for code,offer in record["output"].items():
            require(code in expected and code not in supplied,"Invalid decision")
            supplied.add(code)
            if "unsupported"in offer:continue
            require(offer["source"]==digest(expected[code]["source"].encode()),"Wrong source")
            require(set(offer["order"])==set(NAMES) and
                    all(len(x)<=CAP and len(x)==len(set(x)) and min(x)>=0 and max(x)<len(offer["interventions"])
                        for x in offer["order"].values()),"Decision boundary")
    require(supplied==set(expected),"Missing decisions")
    tag=sha(root.parent/"choice.json")if part=="transfer"else None
    print("sealed",part,seal(root/"commit.json",dict(files={t.name:sha(t) for t in tables},names=NAMES,
            part=part,study=study,pins=fixed,chosen=tag,scheduled=manifest["partitions"][part],
            observations=sha(SOURCE/(part+".json")),inventory=sha(REPORT/"inventory.json"))))


if __name__=="__main__":
    if sys.argv[1]=="predict":predict(sys.argv[2],sys.argv[3],int(sys.argv[4]))
    if sys.argv[1]=="commit":commit(sys.argv[2],sys.argv[3])
