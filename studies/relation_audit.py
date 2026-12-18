"""Verify every frozen archive, reproduce scores, and independently check the confirmation set."""
import json,zlib
from collections import Counter
import numpy as np
from forma.paths import *
from forma import predictive_session as ps,workload
from . import relations,influence_owner,deliberation_owner,navigation_owner,relation_replay

ROOT=HOME/"results/relations"


def edges(table):
    # Vectorized, independent endpoint comparison rather than the grader's sparse rule scan.
    a=np.asarray(table,dtype=int)
    bits=1<<np.arange(8)
    return {(action,int(bit),int(output)) for bit in range(8)
          for action,output in np.argwhere(np.any(
          ((a^a[np.arange(256)^(1<<bit)])[:,:,None]&bits)!=0,axis=0))}


def check_adaptive(i,data,row):
    truth=deliberation_owner.device(i)
    reference=edges(truth.transitions)
    seen=set()
    for arm,k in data.items():
        events=k["observations"]
        seen.update((a,x) for a,x,y in events)
        require(len(events)==len({(a,x)for a,x,y in events})<=336,"Duplicate or overrun")
        require(all(y==truth.transitions[x][a] for a,x,y in events),"Incorrect transition")
    require(data["active"]["observations"][:96]==data["early"]["observations"] and
            len(data["active"]["observations"])==len(data["passive"]["observations"]),"Invalid comparison")
    held={(a,x) for a in range(3) for x in range(256)}-seen
    for arm,k in data.items():
        t=row["rows"][arm]
        obs={(a,x):y for a,x,y in k["observations"]}
        model=list(zip(*(field["predictions"] for field in k["fields"])))
        require(all(model[x][a]==y for (a,x),y in obs.items()),"Ignored observed fact")
        calculated=edges(model)
        require((len(reference&calculated),len(reference-calculated),len(calculated-reference))==
                (t["tp"],t["fn"],t["fp"]),"Edge discrepancy")
        require(int(model==list(truth.transitions))==t["exact"] and
                sum(model[x][a]==truth.transitions[x][a] for a,x in held)==t["hits"],"Forecast discrepancy")
        # Forward breadth-first search, independent of the learner's reverse layers.
        passed=offered=matched=unseen=transferred=0
        for start,mask,value in row["goals"]:
            queue=[(start,())]
            reached={start}
            for q,path in queue:
                if q&mask==value:
                    offered+=1
                    state=start
                    agree=True
                    novel=False
                    for a,pred in path:
                        novel|=(a,state) not in obs
                        state=truth.transitions[state][a]
                        agree&=pred==state
                    good=(state&mask)==value
                    passed+=int(good)
                    matched+=int(agree and good)
                    unseen+=int(novel)
                    transferred+=int(novel and good)
                    break
                if len(path)==5:continue
                for a,pred in enumerate(model[q]):
                    if pred not in reached:
                        reached.add(pred)
                        queue.append((pred,path+((a,pred),)))
        require((passed,offered-passed,8-offered,matched,unseen,transferred)==tuple(t[n]for n in
                ("correct","wrong","held","faithful","novel","transfer")),"Independent replay mismatch")


def main():
    report={}
    for mod,n in ((relations,80),(influence_owner,80),(deliberation_owner,48),(navigation_owner,36)):
        folder=mod.OUT
        lock=read(folder/"lock.json")
        require(mod.sources()==lock["sources"] and len(lock["archives"])==n,"Source or coverage mismatch")
        scores=read(folder/"scores.json")
        for i in range(n):
            path=folder/f"{i:02}.z"
            h=lock["archives"][str(i)]
            require(sha(path)==h,"Corrupt archive")
            data=json.loads(zlib.decompress(path.read_bytes()))
            if mod==deliberation_owner:check_adaptive(i,data,scores[i])
            if mod==navigation_owner:
                m=mod.device(i)
                for k in data.values():
                    x=0
                    require(len(k["events"])==240,"Wrong navigation allowance")
                    for state,a,y in k["events"]:
                        require(state==x and y==(0 if a==3 else m.transitions[x][a]),"Invalid movement")
                        x=y
            if mod==relations:
                for r in data.values():
                    k=r["packet"]
                    require(len(k["records"])==k["added"]<=384 and
                            sum(len(x)for x,y in k["records"])==k["steps"]<=2000,"Incorrect hidden cost")
            require(key(mod.grade(i,h))==key(scores[i]),"Score changed")
        sums=read(folder/"summary.json")["all"]
        for arm,values in sums.items():
            total=Counter()
            for item in scores:
                total.update({k:v for k,v in item["rows"][arm].items() if type(v)==int})
            require(dict(total)==values,"Totals changed")
        report[folder.name]=dict(archives=n,scores=sha(folder/"scores.json"),summary=sha(folder/"summary.json"),
                                manifest=sha(folder/"lock.json"))
        print(folder.name,"verified",n,flush=True)
    replay=read(ROOT/"replay.json")
    require(replay["script"]==sha(relation_replay.__file__) and replay["bridge"]==sha(ps.__file__)
            and replay["adapter"]==sha(workload.__file__),"Replay sources changed")
    seal(ROOT/"audit.json",dict(script=sha(__file__),studies=report,replay=sha(ROOT/"replay.json"),
        confirmation="Independent forward search and exhaustive dependency comparison on 48 devices."))

if __name__=="__main__":main()
