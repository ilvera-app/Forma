"""Independent use of discovered program parts as anonymous input-output predictors."""
from __future__ import annotations

import itertools
from collections import Counter
import random,time,sys
from .retest import PUBLIC,RESERVED,BASE
from forma import families
from forma.families import Families
from forma.joint import Joint
from forma.concepts import Term,execute,same
from forma.transfer import Library
from forma.imagine import Situation
from forma.targets import guest,Unit
from forma.paths import STATE,HOME,MODELS,read,sha,key,require,seal,atomic,canonical,save

FILE=STATE/"reuse.json"
REPORT=HOME/"results/composition"
FINITE=STATE/"finite-interface"
METHODS=("discovered","recalled","mixture","frequency","smallest","random")


def circumstances():
    require(sha(FINITE/"visible.json")==read(FINITE/"dataset.json")["pins"]["visible"],"Changed exposures")
    for x in read(PUBLIC):yield "routine",str(x["id"]),x["rows"]
    for x in read(FINITE/"visible.json"):yield "simple",x["identity"],x["inputs"]


def identities():
    return dict(submission=sha(__file__),new=sha(families.__file__),family=sha(MODELS/"families.json"),
        prior=sha(MODELS/"whole-concepts.npz"),brain=sha(MODELS/"whole.npz"),unit=sha(HOME/"forma/concepts.py"),
        contract=sha(HOME/"studies/REUSE.md"),calls=sha(PUBLIC),public=sha(FINITE/"visible.json"),
        budget=64,inputs="first two usable calls per subject, no name or text")


def predict():
    learner=Joint()
    memory=Library(name="whole-concepts")
    additions=Families()
    paper=identities()
    seal(REPORT/"protocol.json",paper)
    docs=[]
    for group,i,examples in circumstances():
        s=Situation(examples)
        prior,_=memory.suggest(learner,s,limit=64)
        old=[Term.read(t)for t in prior]
        learned=list(additions.suggest(s.columns,s.input_n,limit=2048))
        bank=[Term.read(t["plan"])for t in learned]
        occur={x.identity:y["occurrences"]for x,y in zip(bank,learned)}
        comparisons={"discovered":bank,"recalled":old,"mixture":
          [v for pair in itertools.zip_longest(bank,old)for v in pair if v is not None],
          "frequency":sorted(bank,key=lambda t:-occur[t.identity]),
          "smallest":sorted(bank,key=lambda t:t.size),
          "random":random.Random(int(key(examples)[:8],16)).sample(bank,len(bank))}
        record={"cohort":group,"id":i,"support":key(examples),"versions":{}}
        for name,catalog in comparisons.items():
            items=list({t.identity:t for t in catalog}.values())[:64]
            answer=None
            tested=0
            for t in items:
                tested+=1
                reply=execute(t,s.rows)
                if reply is not None and all(same(v,y)for v,y in zip(reply,s.target,strict=True)):
                    names=tuple(f"x{j}"for j in range(s.input_n))
                    unit=Unit("behavior",names,t,s.rows)
                    answer=dict(plan=t.code,emitted=unit.text())
                    break
            record["versions"][name]=dict(tested=tested,guess=answer)
        docs.append(record)
    atomic(FILE,canonical(docs))
    seal(REPORT/"inference.json",dict(pin=sha(FILE),policy=paper))
    print("sealed",len(docs),flush=True)


def grade():
    pin=read(REPORT/"inference.json")
    require(pin["policy"]==identities()and sha(FILE)==pin["pin"],"Different answer")
    require(read(BASE/"assignment.json")["reserved"]==sha(RESERVED)and
            read(FINITE/"dataset.json")["pins"]["reserved"]==sha(FINITE/"reserved.json"),"Changed grade inputs")
    gold={str(i["id"]):i["later"]for i in read(RESERVED)if not i["unsupported"]}
    gold.update(read(FINITE/"reserved.json"))
    checks={}
    outputs={}
    records=read(FILE)
    for (group,i,examples),row in zip(circumstances(),records,strict=True):
        require(row["cohort"]==group and row["id"]==i and row["support"]==key(examples),"Wrong program")
        calls=[x for x,y in [*examples,*gold[i]]]
        args=tuple(f"x{j}"for j in range(len(calls[0])))
        for v in row["versions"].values():
            if v["guess"]:
                u=Unit("behavior",args,Term.read(v["guess"]["plan"]),calls)
                require(u.text()==v["guess"]["emitted"],"Expression changed")
                v["unit"]=u.receipt()
                checks[u.receipt()]=u
    def run(batch):
        values,status=guest().evaluate([checks[i]for i in batch])
        if status["state"]!="ran"and len(batch)>1:
            h=len(batch)//2
            run(batch[:h]);run(batch[h:])
        else:
            outputs.update(zip(batch,values))
    ids=list(checks)
    for i in range(0,len(ids),20):run(ids[i:i+20])
    summary={}
    for (group,i,examples),row in zip(circumstances(),records,strict=True):
        for method,r in row["versions"].items():
            stats=summary.setdefault(group,{}).setdefault(method,Counter())
            stats["tasks"]+=1
            stats["steps"]+=r["tested"]
            if not r["guess"]:continue
            stats["offered"]+=1
            result=outputs[r["unit"]]
            match=result is not None and all(same(y,t)for y,(x,t)in zip(result,[*examples,*gold[i]],strict=True))
            stats["worked"]+=int(match)
            r["passed"]=match
    for label,results in summary.items():
        print(label,{k:[v["worked"],v["offered"]]for k,v in results.items()})
    save(REPORT/"reuse.json",dict(summary=summary,records=records,claimed="retest under 64 ordinal alternatives",
             signed=sha(REPORT/"inference.json")))


if __name__=="__main__":
    if "judge"in sys.argv:grade()
    else:predict()
