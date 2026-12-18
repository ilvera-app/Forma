"""Resume after the plateau, keeping a training-only guard and releasing no test feedback."""
from discovery.structural_growth import *
from evaluation.growth_learning import load
import sys,time
def additional():
    data=[]
    for j,h in enumerate(read(D/"curriculum-lock.json")):
        f=P/f"curriculum/{j}.json"
        require(sha(f)==h,"changed")
        data.extend(read(f))
    return data
def run():
    data=additional()
    hold=load("growth","fresh")
    novel={key(v["source"])for v in hold}
    initial=[v for v in load("practice","practice")if v["actions"]][:-48]+[v for v in load("later","later")if v["actions"]]
    seen={key(v["source"])for v in initial}
    fresh=[]
    for r in data:
        k=key(r["source"])
        if k not in seen and k not in novel:
            fresh.append(r);seen.add(k)
    seal(D/"continue.json",dict(files=[sha(__file__),sha(D/"curriculum-lock.json"),sha(D/"fit.json")],n=len(fresh),
        basis="new interventions from the original training programs only. Main measure is first choice on repeated holdout."))
    print("new practice",len(fresh),flush=True)
    net=restore()
    examples=list(map(encode,initial))
    check=[features(r["source"],r["baseline"],r["actions"])for r in hold]
    prior={j for j,(x,y)in enumerate(examples)if y[net.rank(x).argmax(),2]}
    records=[]
    start=0
    for j,k in enumerate([len(fresh)//4,len(fresh)//2,len(fresh)]):
        if j:net=Structural.restore(P/f"later-{j-1}.npz")
        chunk=list(map(encode,fresh[start:k]))
        examples+=chunk
        for x,y in chunk:net.observe(x,y)
        net.consolidate()
        wins={i for i,(x,y)in enumerate(examples)if y[net.rank(x).argmax(),2]}
        for i in sorted(wins-prior):net.protect(*examples[i])
        h=net.store(P/f"later-{j}.npz")
        records.append(dict(n=len(examples),train=len(wins),lost=len(prior-wins),sha=h,protected=net.count,
                            picks=[np.argsort(-net.rank(x),kind="stable")[:5].tolist()for x in check]))
        prior=wins
        start=k
    seal(P/"continued.json",records)
    seal(D/"continued-lock.json",dict(protocol=sha(D/"continue.json"),pred=key(records)))
def grade():
    logs=read(P/"continued.json")
    require(key(logs)==read(D/"continued-lock.json")["pred"],"changed")
    hold=load("growth","fresh")
    prev=read(P/"predictions.json")[-1]
    result=[]
    def measure(choices):
        wins=set()
        five=0
        for i,(r,ids)in enumerate(zip(hold,choices,strict=True)):
            ok=[bool(r["outcomes"][k]and all(r["outcomes"][k]))for k in ids]
            if ok and ok[0]:wins.add(i)
            five+=int(any(ok))
        return wins,five
    last,_=measure(prev)
    for row in logs:
        wins,n=measure(row["picks"])
        result.append(dict(n=row["n"],first=len(wins),five=n,lost_hold=len(last-wins),lost_training=row["lost"],protected=row["protected"]))
        last=wins
    print(result)
    seal(D/"continued-scores.json",result)
if __name__=="__main__":
    if sys.argv[1]=="run":run()
    grade()
