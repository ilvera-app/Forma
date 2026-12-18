"""Historical replay using the unchanged parent observations and WASI validator."""
from discovery.field_trial import *
from discovery.joint_core import Core,features,P,D,np
import sys
ROOT=D/"field"
LEDGER=P/"field"
ARMS=["scratch","transfer","online"]
def predict():
    logs=read(D/"bugs/joint-lock.json")
    file=P/"bugs/joint/30.json"
    require(sha(file)==logs["outputs"][-1],"training checkpoint")
    transfer=read(file)["after"]
    seal(ROOT/"protocol.json",dict(files=fingerprint(),adapter=sha(__file__),judge=sha(HOME/"evaluation/joint_field_grade.py"),
        core=sha(HOME/"discovery/joint_core.py"),transfer=key(transfer),original=sha(OUT/"protocol.json"),
        criterion="all 181 archived reports, one proposal, original strict grader, 48 edits per arm"))
    original=read(OUT/"protocol.json")
    index=[]
    parent=sha(ROOT/"protocol.json")
    warnings.simplefilter("ignore")
    for i,row in enumerate(tasks()):
        packet=base(i)
        require(sha(BASE/"episodes"/f"{i:04}.json")==original["inputs"][f"episodes/{i:04}.json"],"changed observations")
        f=LEDGER/f"{i:04}.json"
        if not f.exists():
            online=Core(read(LEDGER/f"{i-1:04}.json")["after"]if i else transfer)
            answers={}
            files=project(row)if packet["sample"]else {}
            ranked=rank_edits(i,files,packet,empty())[:192]
            cache={}
            for arm,c in zip(ARMS,[Core(),Core(transfer),online]):
                order=[]
                if ranked:
                    v=[]
                    for j,e in enumerate(ranked):
                        prior=1/(1+j/24)
                        hit,n=c.prior(e["op"],prior)
                        v.append((prior,hit,n,1.,1/(1+len(packet["sample"]["controls"])),min(1,len(e["edit"][3])/48)))
                    x=features(*zip(*v))
                    ids=c.order(x)[:LIMIT]
                    order=[ranked[j]for j in ids]
                ans=choose(files,packet,order,cache)
                answers[arm]=ans
                if arm=="online":
                    for j,item in enumerate(ans["trace"]):
                        reward=float(item["useful"])
                        c.observe(x[ids[j]],reward)
                        c.remember(item["op"],reward)
            seal(f,dict(parent=parent,answers=answers,after=online.export(),uid=row["uid"]))
        v=read(f)
        require(v["parent"]==parent,"restart")
        parent=sha(f)
        index.append(dict(prediction=parent,uid=row["uid"]))
        if packet["sample"]:print(i,flush=True)
    seal(ROOT/"lock.json",index)
if __name__=="__main__":predict()
