"""Audit final outputs after all predictions have been sealed. No refit or reselection."""
from .trial import *
from .agent import select
from .readout import clean
from .algebra import decode,semantic,encoded
from .guest import validate

def audit():
    tag="holdout"
    data,p=corpus(tag)
    dest=STORE/tag
    folder=OUT/tag
    frozen=read(OUT/"protocol.json")
    seal0=read(folder/"answers.json")
    scores=read(folder/"scores.json")
    require(pins()==frozen["pins"]and sha(folder/"answers.json")==scores["answers"]and key(p)==frozen["dataset"],"Changed plan")
    require(len(scores["ledger"])==len(data)==frozen["n"],"Lost cases")
    details=[]
    scores_by_kind=defaultdict(Counter)
    pairs=Counter()
    by_arm=defaultdict(Counter)
    canon=Counter()
    for i,(r,item) in enumerate(zip(data,scores["ledger"],strict=True)):
        source=dest/"pred"/f"{i:04}.json"
        grade=dest/"replay"/f"{i:04}.json"
        resp=read(source)
        scored=read(grade)
        require(key(r)==resp["request"]and r["uid"]==item["uid"]==scored["uid"]==resp["uid"],"Mismatched ID")
        require(sha(source)==scored["proposal"]==seal0["signatures"][str(i)]and sha(grade)==item["sha"],"Changed record")
        v=resp["result"]
        selected=v.get("selected",{})
        if "graph"in v:
            blob=base64.b64decode(v["graph"])
            plans=decode(blob)
            require(len(plans)==v["n"]and encoded(plans)==blob and key(plans)==v["semantic"],"Changed intent")
            if plans:canon[blob[:1].decode()]+=1
            require(v["observed"]==key(clean(r["brief"])),"Wrong report")
        for arm,state in item["arms"].items():
            by_arm[arm][state]+=1
            if selected.get(arm)is None:continue
            t=scored["tests"][str(selected[arm])]
            require(state==t["state"]and plans[selected[arm]]==t["plan"],"Wrong plan")
            if state=="reproduced":
                for side,expected in zip(t["runs"],("fail","pass"),strict=True):
                    require(len(side)==2 and all(judge(t["plan"],o["outcome"])==expected for o in side),"Invalid replay")
                    require(deterministic(side[0]["outcome"])==deterministic(side[1]["outcome"]),"Unstable")
                require(all(t["changed"]),"Unrelated outcome")
        a=item["arms"][PRIMARY]=="reproduced"
        b=item["arms"]["structural"]=="reproduced"
        pairs["win"if a and not b else "loss"if b and not a else "tie"]+=1
        pairs["changed_choice"]+=int(selected.get(PRIMARY)!=selected.get("structural"))
        if "kind"in item:scores_by_kind[item["kind"]][item["arms"][PRIMARY]]+=1
        if not a:continue
        record=scored["tests"][str(item["chosen"])]
        url="https://github.com/"+r["repo"]
        details.append(dict(id=r["uid"],issue=url+"/issues/"+str(r["issue"]),revision=url+"/commit/"+scored["reference"],
               plan=record["plan"],index=i,kind=record["kind"],strategy=item["strategy"],
               before=record["runs"][0][0]["outcome"],after=record["runs"][1][0]["outcome"],changed=record["changed"]))
    require(by_arm==scores["counts"],"Mismatched totals")
    seal(folder/"audit.json",dict(source=sha(__file__),n=len(data),protocol=sha(OUT/"protocol.json"),
         scores=sha(folder/"scores.json"),transport=canon,prior_effect=pairs,kinds=scores_by_kind,successes=details))
    print("verified",len(data),canon,pairs,len(details))


if __name__=="__main__":audit()
