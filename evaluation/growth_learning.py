"""Independent learning curves. Never fit a weight, feature or threshold to the holdout."""
from discovery.growth_rank import Relative,Protected,np
from discovery.consequence_fit import episodes,assess,Space,P,D,describe,targets
from forma.paths import *
import sys,time
R=D/"curve"
F=P/"curve"

def load(name,folder):
    rows=[]
    for i,expected in enumerate(read(D/f"{name}-lock.json")["files"]):
        f=P/f"{folder}/changes-{i}.json"
        require(sha(f)==expected,"evidence")
        rows.extend(read(f))
    return rows
def data(row):
    x=describe(row["source"],row["baseline"],row["actions"])
    y=np.array([targets(row["baseline"][0],(v or [],bool(v)))for v in row["outcomes"]])
    return x,y
def fit():
    train,_=episodes()
    extra=load("later","later")
    fresh=load("growth","fresh")
    novel=[k for k in extra if k["actions"]]
    inputs=[describe(r["source"],r["baseline"],r["actions"])for r in fresh]
    sources={key(r["source"])for r in fresh}
    require(not sources.intersection(key(r["source"])for r in extra+load("practice","practice")),"duplicate")
    checkpoints=[0,8,32,96,len(train),len(train)+len(novel)//2,len(train)+len(novel)]
    train.extend(map(data,novel))
    seal(R/"protocol.json",dict(files=[sha(f)for f in [__file__,HOME/"discovery/growth_rank.py",HOME/"discovery/delta_memory.py",D/"growth-lock.json",D/"later-lock.json"]],
         checkpoints=checkpoints,primary="top one passing on fresh generated faults. No forced answer. Score all episodes with an observed failure."))
    outs={}
    for tag,cls in [("plain",Space),("protected",Protected),("relative",Relative)]:
        m=cls()
        old=set()
        records=[]
        begin=0
        for j,k in enumerate(checkpoints):
            if j:
                m=cls.restore(F/f"{tag}-{j-1}.npz")
                for x,y in train[begin:k]:m.observe(x,y)
                m.consolidate(tag!="plain")
            wins=set(np.flatnonzero(assess(m,train[:k])))
            if tag!="plain":
                for i in sorted(wins-old):m.protect(*train[i])
            h=m.store(F/f"{tag}-{j}.npz")
            picks=[np.argsort(-m.rank(x),kind="stable").tolist()[:5]for x in inputs]
            records.append(dict(n=k,prior_lost=len(old-wins),train=len(wins),hash=h,protected=m.count,picks=picks))
            old=wins
            begin=k
        outs[tag]=records
    seal(F/"out.json",outs)
    seal(R/"lock.json",dict(pred=key(outs),protocol=sha(R/"protocol.json")))
def grade():
    outs=read(F/"out.json")
    require(key(outs)==read(R/"lock.json")["pred"],"predictions")
    fresh=load("growth","fresh")
    correct=[[bool(v and all(v))for v in r["outcomes"]]for r in fresh]
    results={}
    for tag,records in outs.items():
        stats=[]
        prior=set()
        for r in records:
            wins=set(i for i,ids in enumerate(r["picks"])if ids and correct[i][ids[0]])
            top5=sum(any(correct[i][a]for a in ids)for i,ids in enumerate(r["picks"]))
            stats.append(dict(n=r["n"],first=len(wins),five=top5,lost=len(prior-wins),lost_train=r["prior_lost"],protected=r["protected"]))
            prior=wins
        results[tag]=stats
        print(tag,[(s["n"],s["first"],s["five"],s["lost_train"])for s in stats])
    print("available",len(fresh),sum(map(any,correct)))
    seal(R/"scores.json",dict(n=len(fresh),possible=sum(map(any,correct)),metrics=results))
if __name__=="__main__":
    if sys.argv[1]=="run":fit()
    grade()
