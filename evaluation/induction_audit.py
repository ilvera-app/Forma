"""Rebuild episode fingerprints and rescore predictions from the eight effects."""
from forma.paths import *
from .induction_trial import design,jobs,make,STAGES,D,P,ROOT
from discovery.diverse_training import practice,KINDS,design as practice_design
import numpy as np

def signature(x):
    return tuple(sorted(((x>0)@(1<<np.arange(12))).tolist()))

def practice_ids():
    out=set()
    seed=practice_design()["seed"]
    for j in range(1,5):
        for source in ["wide","narrow"]:
            for i in range(12 if source=="wide"else 10):
                for idx,kind in enumerate(KINDS):
                    s=seed+100000*j+i*8+idx*1000+(0 if source=="wide"else 20000)
                    for offset in range(8):
                        x,_,_=practice(kind if source=="wide"else "replay",s+offset)
                        out.add(signature(x[:32]))
    require(len(out)==7040,'practice input collision')
    return out

def audit():
    p=design()
    examples=practice_ids()
    test=set()
    stats={}
    for s in STAGES:
        file=P/(s+".json")
        lock=D/(s+"-lock.json")
        require(read(lock)["outputs"]==sha(file),"unlocked")
        scores=read(D/(s+".json"))
        require(scores["lock"]==sha(lock),"changed")
        ledger=iter(scores["ledger"])
        count=0
        skipped=[]
        for j,row in zip(jobs(p,s),read(file),strict=True):
            obj=make(s,j)
            if obj is None:
                require(row is None,"exclusion")
                skipped.append(j)
                continue
            (x,z,r,q),(state,judgment)=obj
            sig=signature(x)
            require(sig not in examples and sig not in test,"input set reused")
            require(not (set(sig)&set(signature(q))),"query in evidence")
            test.add(sig)
            truth=[i for i,(a,b)in enumerate(judgment)if a and b]
            require(len(truth)==1,"answer ambiguity")
            record=next(ledger)
            require(record["domain"]==j[0],"alignment")
            for arm,(index,code) in row["pred"].items():
                require(0<=index<8 and len(code)==8,"invalid")
                correct=[all((value>>i)&1==int(state[k,i]>0)for i in range(8))for k,value in enumerate(code)]
                require(record["scores"][arm]==dict(success=int(index==truth[0]),
                    guard=int(not judgment[index,1]),both=int(correct[index]and index==truth[0]),effects=sum(correct)),"mismatch")
            count+=int(row["pred"]["decision"][0]==truth[0])
        require(next(ledger,None)is None and skipped==scores["excluded"],"coverage")
        require(count==scores["totals"]["all"]["decision"]["success"],"aggregate")
        stats[s]=dict(n=len(scores["ledger"]),correct=count,skipped=len(skipped))
    seal(ROOT/"full-audit.json",dict(stats=stats,unique_input_sets=len(test),practice_sets=len(examples),tool=sha(Path(__file__))))
    print(stats,len(test),len(examples))
if __name__=="__main__":audit()
