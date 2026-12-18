"""Independent practice episodes and a permanently untrained retention panel."""
from discovery.consequence_space import *
import sys,time

def episodes():
    info=read(D/"practice-lock.json")
    pool=[]
    for i,h in enumerate(info["files"]):
        f=P/f"practice/changes-{i}.json"
        require(sha(f)==h,"modified")
        for r in read(f):
            if not r["actions"]:continue
            x=describe(r["source"],r["baseline"],r["actions"])
            y=np.array([targets(r["baseline"][0],(a or [],bool(a)))for a in r["outcomes"]])
            pool.append((x,y))
    return pool[:-48],pool[-48:]
def assess(m,examples):
    out=[]
    for x,y in examples:
        z=m.rank(x)
        out.append(int(y[int(z.argmax()),2]))
    return out
def train():
    data,held=episodes()
    seal(D/"fit.json",dict(files=[sha(__file__),sha(HOME/"discovery/consequence_space.py"),sha(D/"practice-lock.json")],
                      episodes=len(data),held=len(held),criterion="zero previously protected winner losses at later checkpoints, separately track unprotected examples"))
    for tag in ["plain","stable"]:
        m=Space()
        result=[]
        prior=set()
        held_prior=set()
        for j,k in enumerate([0,8,32,96,len(data)]):
            if j:
                m=Space.restore(P/f"{tag}-{j-1}.npz")
                for x,y in data[start:k]:m.observe(x,y)
                m.consolidate(tag=="stable")
            trainwins=set(np.flatnonzero(assess(m,data[:k])))
            successes=set(np.flatnonzero(assess(m,held)))
            if tag=="stable":
                for i in sorted(trainwins-prior):m.protect(*data[i])
            h=m.store(P/f"{tag}-{j}.npz")
            rec=dict(episodes=k,n=m.n,held=len(successes),held_lost=len(held_prior-successes),retained=len(trainwins),
                     lost=len(prior-trainwins),protected=m.count,sha=h)
            result.append(rec)
            print(tag,rec)
            prior=trainwins
            held_prior=successes
            start=k
        seal(D/f"{tag}.json",result)
if __name__=="__main__":train()
