from __future__ import annotations
from .freeze import *
import numpy as np
from forma.intent import signed,readers
from forma.history import preserve_power


def predict():
    frozen()
    start=time.perf_counter()
    r=readers()
    print("readers",round(time.perf_counter()-start,2),flush=True)
    for task in ("acts","ask"):
        records,ms=[],[]
        src=STUDY/f"raw/public-{task}.json"
        for i,v in enumerate(read(src)):
            t=time.perf_counter()
            decision=signed(v[2],v[0],v[1])if task=="acts"else r.ask(v)
            ms.append(1000*(time.perf_counter()-t))
            preserve_power(decision)
            records.append(decision)
            if (i+1)%120==0:
                print(task,i+1,round(time.perf_counter()-start,1),flush=True)
        save(DATA/f"answers-{task}.json",dict(source=sha(src),output=records,ms=ms))
    r.close()


def score():
    frozen()
    sys.path.insert(0,str(STUDY))
    import audit_language as check
    inputs,targets=check.panels()
    report={}
    files={}
    for task in ("acts","ask"):
        p=DATA/f"answers-{task}.json"
        files[task]=p
        doc=read(p)
        src=STUDY/f"raw/public-{task}.json"
        require(doc["source"]==sha(src)and read(src)==inputs[task],"Changed wording")
        observed=doc["output"]
        require(len(observed)==len(targets[task]),"Missing records")
        perf={"milliseconds":np.percentile(doc["ms"],[50,95,99]).tolist()}
        if task=="ask":
            choices=[check.SCOPE.index(r["scope"])for r in observed]
            report[task]=dict(**perf,**check.scope(choices,targets[task],list(check.groups())))
            print(report[task]["summary"])
        else:
            errors=[]
            reports={}
            for mode in ("common","possible","combined","prior","scope"):
                def proposal(record):
                    evidence=record.get("evidence",{})
                    return evidence[mode] if mode in evidence else evidence.get("views",{}).get(mode,{}).get("edges",[])
                reports[mode]=check.signed([dict(direct=proposal(r))for r in observed],targets[task])
            unanimous=0
            unsupported=0
            for i,(r,y) in enumerate(zip(observed,targets[task])):
                if "evidence"not in r:
                    unsupported+=1
                    continue
                g=r["evidence"]
                common=not g["disagreements"]
                unanimous+=common
                if g["views"]["combined"]["edges"]!=y or (common and g["common"]!=y):
                    errors.append(dict(id=i,public_hash=key(inputs[task][i]),expected=y,
                            raw=g["views"]["combined"]["edges"],consensus=common,open=not r["resolved"]))
            report[task]=dict(**perf,scores=reports,unsupported=unsupported,unanimous=unanimous,
                                unanimous_wrong=sum(e["consensus"]for e in errors),errors=errors,
                                permissions=sum(r.get("permission")is not None for r in observed))
            print(reports)
    stamp("language",report,files)


if __name__=="__main__":
    if "judge" not in sys.argv:
        predict()
    if "predict"not in sys.argv:
        score()
