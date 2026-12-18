"""Prediction worker receives demonstrations and unlabeled query grids. A separate command grades."""
from forma.paths import *
import sys
from collections import Counter
D=STATE/"possible"/"arc"
R=HOME/"results"/"possible"/"arc"
ARMS=["copy","tree","neural","symbolic","hybrid"]
def design():
    files={s:sha(HOME/"discovery"/(s+".py"))for s in ["grid_views","grid_mind","grid_trial","concept_joint","concept_policy","concept_cache"]}
    return seal(R/"trial.json",dict(files=files,model=sha(STATE/"neural_core/joint-2200.pt"),
        source=sha(R/"data.json"),answers=1,criteria="entire task including shape and all cells on all test inputs"))
def run():
    from .grid_mind import solve,load_joint,torch
    torch.set_num_threads(2)
    src=read(D/"visible.json")
    require(key(src)==read(R/"data.json")["visible"],"inputs")
    pin=design()
    model=load_joint()
    results={}
    for i,(name,task)in enumerate(src.items()):
        results[name]=solve(task,model)
        if i%50==0:print(i,flush=True)
    seal(D/"predictions.json",dict(results=results,pin=pin))
    seal(R/"lock.json",dict(predictions=sha(D/"predictions.json"),pin=pin))
def grade():
    pin=design()
    f=D/"predictions.json"
    preds=read(f)
    require(sha(f)==read(R/"lock.json")["predictions"]and pin==preds["pin"],"changed")
    ys=read(D/"labels.json")
    require(key(ys)==read(R/"data.json")["answers"]and set(ys)==set(preds["results"]),"labels")
    ledger=[]
    totals=Counter()
    for name,row in preds["results"].items():
        solved={a:int(row[a]==ys[name])for a in ARMS}
        totals.update(solved)
        totals["program"]+=int(row["program"])
        totals["fit_solved"]+=int(row["program"]and solved["hybrid"])
        totals["missing"]+=int(row["shape"]=="unavailable"and not row["program"])
        totals["won"]+=int(solved["hybrid"]>solved["symbolic"])
        totals["lost"]+=int(solved["hybrid"]<solved["symbolic"])
        totals["n"]+=1
        ledger.append(dict(name=name,solved=solved,fit=row["program"],shape=row["shape"]))
    seal(R/"scores.json",dict(totals=totals,ledger=ledger,lock=sha(R/"lock.json")))
    print(totals)
if __name__=="__main__":
    if sys.argv[1]=="run":run()
    else:grade()
