"""Compare active reconsideration on declared development episodes. No grade chooses an answer."""
from __future__ import annotations

from collections import Counter
import sys,time

from forma.concepts import Term
from forma.history import version
from forma.imagine import Situation
from forma.joint import Joint
from forma.paths import require,sha,seal,key,STATE,HOME,read
from forma.quality import default_models,plan
from forma.targets import guest,Unit
from forma.transfer import Library
from .reopen import LOCAL,OUT,WORKERS,BUDGET,unit

DATA=LOCAL/"second"
EVAL=OUT/"second"
METHODS=("first","wide","separate","previous","updated")


def pin():
    return dict(model=version()["local"],script=sha(__file__),source=sha(OUT/"submission.json"),
                contract=sha(OUT.parent.parent/"studies/SECOND.md"),budget=BUDGET,controls=list(METHODS))


def setup():
    require(sha(LOCAL/"observed.json")==read(OUT/"start.json")["observed"],"Changed evidence")
    print(seal(EVAL/"setup.json",pin()))


def predict(worker):
    fixed=read(EVAL/"setup.json")
    require(pin()==fixed,"Study changed")
    m=Joint()
    models=default_models()[0],m.branch("survive")
    library=Library(name="whole-concepts")
    subjects=read(LOCAL/"observed.json")
    earlier=read(OUT/"submission.json")
    for idx in range(worker,len(subjects),WORKERS):
        path=LOCAL/("predictions/"+str(idx)+".json")
        target=DATA/f"{idx}.json"
        if target.exists():
            require(read(target)["pin"]==key(fixed),"Different prediction");continue
        require(sha(path)==earlier["items"][str(idx)],"Different source")
        row=read(path)
        case=subjects[idx]
        require(row["subject"]==case["id"],"Mixed projects")
        prior=Term.read(row["prior"]) if row["prior"] else None
        others=[Term.read(v)for v in row["others"]]
        def perform(cap,compete=False,split=False):
            sit=Situation(case["first"]+case["more"])
            recalled,_=library.suggest(m,sit)
            if prior:recalled=[prior.code]+[c for c in recalled if key(c)!=prior.identity]
            creation,_=plan(m,sit,"",None,recalled=recalled,budget=cap,prior=prior,models=models,
                           others=others if compete else (),decompose="ordered"if split else "off",
                           patterns="effects"if split else "off")
            require(creation.evaluated<=cap,"Search exceeded budget")
            return dict(options=[v.t.code for v in creation.matches[:6]],used=creation.evaluated)
        initial=perform(BUDGET)
        require(key(initial["options"])==key(row["predictions"]["favorite"]["options"]),"Different favorite")
        selected={"first":initial,"wide":perform(2*BUDGET)}
        for mode in METHODS[2:]:
            outcome=initial
            if not initial["options"]:
                outcome=perform(BUDGET,mode!="previous",mode!="separate")
                outcome["used"]+=initial["used"]
            selected[mode]=outcome
        seal(target,dict(pin=key(fixed),id=case["id"],selection=selected))
        if idx//WORKERS%12==0:print(worker,idx,flush=True)
    require(fixed==pin(),"Run changed")


def commit():
    fixed=read(EVAL/"setup.json")
    require(fixed==pin(),"Run changed")
    files=[]
    for idx,case in enumerate(read(LOCAL/"observed.json")):
        path=DATA/f"{idx}.json"
        q=read(path)
        require(q["id"]==case["id"]and q["pin"]==key(fixed),"Order")
        files.append(sha(path))
    print(seal(EVAL/"sealed.json",dict(files=files,pin=key(fixed))))


def grade():
    locked=read(EVAL/"sealed.json")
    require(locked["pin"]==key(pin()),"Changed release")
    require(sha(LOCAL/"later.json")==read(OUT/"start.json")["challenge"],"Changed later answers")
    challenges=read(LOCAL/"later.json")
    subjects=read(LOCAL/"observed.json")
    totals={m:Counter()for m in METHODS}
    ledger=[]
    unique={}
    for idx,case in enumerate(subjects):
        path=DATA/f"{idx}.json"
        require(sha(path)==locked["files"][idx],"Edited answer")
        selected=read(path)["selection"]
        details=dict(id=case["id"],tests={})
        for m,v in selected.items():
            outcome=None
            chosen=v["options"]
            totals[m]["uses"]+=v["used"]
            if chosen:
                rows=case["first"]+case["more"]+challenges[case["id"]]["tests"]
                u=unit(Term.read(chosen[0]),rows)
                unique[u.receipt()]=u
                outcome=u.receipt()
                totals[m]["proposed"]+=1
            details["tests"][m]=dict(unit=outcome,ok=False)
        ledger.append(details)
    results={}
    proof=[]
    keys=list(unique)
    for k in range(0,len(keys),8):
        batch=keys[k:k+8]
        y,receipt=guest().evaluate([unique[q]for q in batch])
        require(receipt["state"]=="ran","Missing execution")
        proof.append(receipt);results.update(zip(batch,y,strict=True))
    for q,r in zip(subjects,ledger,strict=True):
        expected=[w[1]for w in q["first"]+q["more"]+challenges[q["id"]]["tests"]]
        for tag,test in r["tests"].items():
            test["ok"]=key(results.get(test["unit"]))==key(expected)
            totals[tag]["correct"]+=test["ok"]
        for tag,x in r["tests"].items():
            y=r["tests"]["previous"]
            totals[tag]["wins_against_previous"]+=x["ok"] and not y["ok"]
            totals[tag]["losses_against_previous"]+=y["ok"] and not x["ok"]
    print(totals)
    print(seal(EVAL/"results.json",dict(pin=sha(EVAL/"sealed.json"),methods=totals,ledger=ledger,proof=proof)))


if __name__=="__main__":
    if sys.argv[1]=="predict":predict(int(sys.argv[2]))
    else:{"setup":setup,"commit":commit,"grade":grade}[sys.argv[1]]()
