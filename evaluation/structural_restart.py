"""Restart from the last moving checkpoint. Preserve every measured victory."""
from discovery.structural_growth import *
from discovery.constrained_fit import Constrained
from .structural_continue import load,additional
import time,sys
R=D/"restart"
F=P/"restart"

def train():
    rows=[r for r in load("practice","practice")if r["actions"]][:-48]
    rows.extend(r for r in load("later","later")if r["actions"])
    hold=load("growth","fresh")
    seen={key(v["source"])for v in rows+hold}
    for r in additional():
        k=key(r["source"])
        if k not in seen:
            rows.append(r);seen.add(k)
    require(len(rows)==2126,"same episodes")
    sizes=[282,414,547,941,1336,2126]
    seal(R/"protocol.json",dict(files=[sha(__file__),sha(HOME/"discovery/constrained_fit.py"),sha(D/"continued-lock.json")],
        sizes=sizes,criterion="same training sequence. Zero prior training losses and compare final first-choice accuracy against 55/180."))
    data=list(map(encode,rows))
    queries=[features(v["source"],v["baseline"],v["actions"])for v in hold]
    output={}
    for mode in ["free","constrained"]:
        m=Constrained.restore(P/"model-4.npz")
        start=282
        wins=set()
        records=[]
        for j,k in enumerate(sizes):
            begin=time.perf_counter()
            prior=m.w@UTILITY
            if j:
                for x,y in data[start:k]:m.observe(x,y)
                m.consolidate(mode=="constrained")
            now={i for i,(x,y)in enumerate(data[:k])if y[m.rank(x).argmax(),2]}
            if j and mode=="constrained":
                require(not wins-now,"loss of a former verified train winner")
                for i in sorted(now-wins):m.protect(*data[i])
            seconds=time.perf_counter()-begin
            rec=dict(n=k,trained=len(now),lost=len(wins-now),moved=float(np.linalg.norm(prior-m.w@UTILITY)),
                     protected=m.count,seconds=seconds,choices=[np.argsort(-m.rank(x),kind="stable")[:5].tolist()for x in queries])
            if j:
                path=F/f"{mode}-{j}.npz"
                rec["sha"]=m.store(path)
                m=Constrained.restore(path)
            print(mode,k,len(now),rec["lost"],rec["moved"],round(seconds,2),flush=True)
            wins=now
            records.append(rec)
            start=k
        output[mode]=records
    for series in output.values():
        for r in series:r.pop("seconds")
    seal(F/"pred.json",output)
    seal(R/"lock.json",dict(output=key(output),protocol=sha(R/"protocol.json")))
def grade():
    out=read(F/"pred.json")
    require(key(out)==read(R/"lock.json")["output"],"prediction")
    hold=load("growth","fresh")
    results={}
    for name,log in out.items():
        last=set()
        stats=[]
        for r in log:
            now=set()
            five=0
            for i,(v,ids)in enumerate(zip(hold,r["choices"],strict=True)):
                ok=[bool(v["outcomes"][k] and all(v["outcomes"][k]))for k in ids]
                if ok and ok[0]:now.add(i)
                five+=int(any(ok))
            stats.append(dict(n=r["n"],first=len(now),five=five,lost=len(last-now),train=r["trained"],train_lost=r["lost"],moved=r["moved"]))
            last=now
        print(name,[(t["n"],t["first"],t["five"])for t in stats])
        results[name]=stats
    seal(R/"scores.json",results)
if __name__=="__main__":
    if sys.argv[1]=="run":train()
    grade()
