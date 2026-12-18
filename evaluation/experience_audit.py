"""Audit artifact sealing, case separation, prediction scoring and feedback retention."""
from .experience_trial import design,jobs,make,STAGES,D,P,ROOT,STATE0
from forma.paths import *
import numpy as np

def verify():
    protocol=design()
    report={}
    for folder in ["benchmark","confirm","final"]:
        seen=set()
        d=ROOT/folder
        result={}
        for stage in STAGES:
            st=read(d/(stage+".json"))
            path=STATE0/folder/(stage+".json")
            lock=d/(stage+"-lock.json")
            require(st["lock"]==sha(lock)and read(lock)["outputs"]==sha(path),"broken lock")
            if folder=="benchmark":
                from .recurrent_trial import protocol as pin,jobs as recorded
                rows=recorded(pin(),stage)
            elif folder=="confirm":
                from .recurrent_confirm import design as pin,jobs as recorded
                rows=recorded(pin(),stage)
            else:rows=jobs(protocol,stage)
            ledger=iter(st["ledger"])
            excluded=[]
            for j,record in zip(rows,read(path),strict=True):
                value=make(stage,j)
                if value is None:
                    require(record is None,"missing row")
                    excluded.append(j)
                    continue
                (x,z,r,q),(target,w)=value
                require(len(set(map(tuple,np.r_[x,q])))==40,"overlap")
                fingerprint=key([v.tolist()for v in [x,z,r,q]])
                require(fingerprint not in seen,"repeated episode")
                seen.add(fingerprint)
                success=np.where(w.sum(1)==2)[0]
                require(len(success)==1,"action count")
                row=next(ledger)
                require(row["domain"]==j[0],"alignment")
                for name,(i,codes)in record["pred"].items():
                    same=[all(int(target[l,k]>0)==(codes[l]>>k)&1 for k in range(8))for l in range(8)]
                    stats=dict(success=int(i==success[0]),effects=sum(same),guard=int(w[i,1]==0),both=int(i==success[0]and same[i]))
                    require(stats==row["scores"][name],"scoring")
            require(next(ledger,None)is None and excluded==st["excluded"],"coverage")
            result[stage]=len(rows)-len(excluded)
        report[folder]=result
    for j in range(1,5):
        d=read(ROOT/f"round-{j}.json")
        for arm in ["active","random","reset"]:
            record=d[arm]
            require(record["sha"]==sha(STATE0/f"{arm}-{j}.pt"),"weights")
            if arm!="reset" and not record["accepted"]:
                require(record["sha"]==read(ROOT/f"round-{j-1}.json")[arm]["sha"],"failed rollback")
        v=read(ROOT/f"experience/round-{j}.json")
        require(v["sha"]==sha(STATE0/f"experience/round-{j}.pt"),"trust model")
        if not v["accepted"]:require(v["sha"]==read(ROOT/f"experience/round-{j-1}.json")["sha"],"failed rollback")
    seal(ROOT/"audit.json",dict(cases=report,rollbacks="checked",tool=sha(Path(__file__))))
    print(report)
if __name__=="__main__":verify()
