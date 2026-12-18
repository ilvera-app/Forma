"""Independent reconstruction of action scoring, exclusion and candidate separation."""
from forma.paths import *
from .consequence_trial import jobs,sample,STAGES,D,P
from .luna_score import jobs as luna_jobs,P as GPT
import numpy as np
from collections import Counter

def audit():
    raw=read(STATE/"shared-v1/2200.json")["2200"]
    result={}
    for stage in STAGES:
        stored=read(P/(stage+".json"))
        scores=read(D/(stage+".json"))
        ledger=iter(scores["ledger"])
        labels=set()
        records=[]
        for i,(job,row)in enumerate(zip(jobs(stage),stored,strict=True)):
            e=sample(stage,job)
            if e is None:
                require(row is None and list(job)in scores["excluded"],"unsupported case")
                continue
            (x,z,r,q),(target,w)=e
            require(len(set(map(tuple,np.r_[x,q])))==40,"duplicate observations")
            signature=key([v.tolist()for v in [x,z,r,q]])
            require(signature not in labels,"duplicate task")
            labels.add(signature)
            if stage=="v1":require(row["original"]==raw[i],"changed original")
            rec=next(ledger)
            best=[j for j,(purpose,guard)in enumerate(w)if purpose and guard]
            require(len(best)==1,"invalid candidates")
            for arm,(choice,codes)in row.items():
                require(0<=choice<8 and len(codes)==8,"response")
                eq=[all((codes[j]>>k)&1==int(target[j,k]>0)for k in range(8))for j in range(8)]
                verify=dict(success=int(choice==best[0]),effects=sum(eq),
                      guard_failure=int(not w[choice,1]),both=int(choice==best[0]and eq[choice]))
                require(rec["scores"][arm]==verify,"score mismatch")
            records.append((best[0],job[0]))
        require(next(ledger,None)is None,"unexpected cases")
        result[stage]=dict(cases=len(records),excluded=len(scores["excluded"]),
                           positions=[sum(i==j for i,_ in records)for j in range(8)])
        if stage=="v1":v1=records
    rows=luna_jobs()
    scores=read(HOME/"results/luna-v1/scores.json")
    require(len(set(i for i,_,_ in rows))==len(v1),"GPT coverage")
    digits=[]
    first=[]
    for j in range(2):
        obj=read(GPT/f"{j}.json")
        require(not obj["other"] and len(obj["usage"])==1,"unexpected event")
        lines=obj["output"].splitlines()
        require(len(lines)==64,"blocks")
        first.append(lines[0])
        for i,line in enumerate(lines):
            label,choices=line.split()
            require(int(label)==i and len(choices)==10 and choices.isdecimal(),"block")
            digits.extend(map(int,choices))
    strict=valid=alt=0
    for (i,k,_),a,original in zip(rows,digits,scores["ledger"],strict=True):
        truth,domain=v1[i]
        require(k==domain and original["index"]==i,"GPT alignment")
        strict+=int(original["choice"]==truth+1)
        valid+=int(1<=a<=8)
        alt+=int(a==truth+1)
    require(strict==scores["stats"]["correct"],"GPT totals")
    result["luna"]=dict(strict=strict,valid_digits=valid,digit_only=alt,first_line=first)
    seal(D/"audit.json",result)
    print(result)
if __name__=="__main__":audit()
