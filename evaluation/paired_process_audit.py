"""Resample complete contexts within worlds. Repeated queries never count as independent draws."""
from forma.paths import *
import numpy as np
from evaluation import coupled_trial as roll,preference_twins as twin
def pair_stats(groups):
    rng=np.random.default_rng(864)
    a=np.stack(list(groups.values()))
    w,n=a.shape
    samples=rng.integers(n,size=(6000,w,n))
    means=a[np.arange(w)[None,:,None],samples].mean((1,2))
    return dict(delta=float(a.mean()),ci=np.quantile(means,[.025,.975]).tolist(),positive=int((a.mean(1)>0).sum()),
                decline=int((a.mean(1)<0).sum()),worlds=dict(zip(groups,a.mean(1).tolist())))
def run():
    report={}
    for task in [roll,twin]:
        panel=task.R.name
        info=read(task.R/"design.json")
        require(sha(task.F/"pred.json")==read(task.R/"lock.json")["answers"],"lock")
        answers=read(task.F/"pred.json")
        diff={}
        extra={}
        for name,jobs in info["seeds"].items():
            rows=answers[name]
            if task==roll:
                true=roll.pack(roll.batch(name,jobs,1)[0])
                wins=lambda k:(np.asarray(rows[k][0])[:,:,-1]==true[:,:,-1]).mean(1)
                a,e,_,_,_,q,actions=roll.batch(name,jobs,0)
                data=np.concatenate([a,e],2)
                query=np.concatenate([q,actions[:,:,0]],2)
                unseen=~(data[:,None]==query[:,:,None]).all(3).any(2)
                extra[name]={k:float((np.asarray(rows[k][0])[:,:,0]==true[:,:,0])[unseen].mean())for k in ["adaptive","prior"]}
            else:
                true=np.stack(list(map(twin.pack,twin.group(name,jobs,1))))
                wins=lambda k:(np.asarray(rows[k])[:,:,:,-1]==true[:,:,:,-1]).all(0).mean(1)
                flags=true[0,:,:,-1]!=true[1,:,:,-1]
                extra[name]={k:int(((np.asarray(rows[k])[:,:,:,-1]==true[:,:,:,-1]).all(0)&flags).sum())for k in rows}
                extra[name]["different"]=int(flags.sum())
            diff[name]=wins("adaptive")-wins("prior")
        report[panel]=dict(paired=pair_stats(diff),additional=extra)
        if task==roll:
            report[panel]["new"]=pair_stats({k:diff[k]for k in ["storage","dispatch","rotation"]})
        else:report[panel]["conflict_counts"]={k:sum(r[k]for r in extra.values())for k in extra[name]}
        print(panel,report[panel]["paired"],report[panel].get("new",report[panel].get("conflict_counts")))
    seal(HOME/"results/intent-field/audit.json",report)
if __name__=="__main__":run()
