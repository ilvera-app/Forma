"""Frozen common measurement for the Joint checkpoint family. No updates during scoring."""
from forma.paths import *
from .shared_world import DOMAINS,case
from discovery.neural_mind import NeuralMind
from discovery.concept_joint import load_joint,Joint
import numpy as np
import torch,secrets,sys
D=HOME/"results/shared-v1"
P=STATE/"shared-v1"
N=256
STEPS=(0,250,1000,2200)
def protocol():
    source={f:sha(HOME/f)for f in ["evaluation/shared_world.py","evaluation/shared_score.py",
        "discovery/neural_mind.py","discovery/concept_joint.py","discovery/concept_policy.py",
        "discovery/concept_cache.py","discovery/concept_agent.py","discovery/concept_net.py"]}
    path=D/"protocol.json"
    if not path.exists():
        seal(path,dict(files=source,domains=DOMAINS,seeds=[secrets.randbits(55)for _ in range(N*len(DOMAINS))],
          checkpoints={str(j):sha(STATE/f"neural_core/joint-{j}.pt")for j in STEPS},
          primary="joint-2200, correct unique action satisfying both requirements out of 8. Equal domains. Versus joint-0, ExtraTrees, nearest and 12.5% chance. Secondary exact effect vector across all candidates."))
    p=read(path)
    require(source==p["files"]and list(DOMAINS)==p["domains"],"new version required")
    return p

def jobs(p):
    for i,seed in enumerate(p["seeds"]):yield DOMAINS[i//N],seed

def visible(p):
    rows=[case(*j)[0]for j in jobs(p)]
    x,z,r,q=map(np.stack,zip(*rows))
    assert np.all((x[:,:,None,:]!=q[:,None,:,:]).any(3))
    return x,z,r,q

def encode(idx,state):
    return [int(idx),((state>0).astype(int)@(1<<np.arange(8))).tolist()]

def neural(m,data):
    model=NeuralMind("cold",m)
    answers=[]
    for i in range(0,len(data[0]),32):
        x,z,r,q=(a[i:i+32]for a in data)
        model.observe(x,z,r)
        pred=model.predict(q)
        answers.extend(encode(j,s-.5)for j,s in zip(pred["choice"],pred["state"]))
    return answers

def controls(data):
    from sklearn.ensemble import ExtraTreesRegressor
    near=[]
    forest=[]
    for x,z,r,q in zip(*data):
        ids=(q@x.T).argmax(1)
        near.append(encode(r[ids].sum(1).argmax(),z[ids]))
        v=ExtraTreesRegressor(n_estimators=32,random_state=16,n_jobs=1).fit(x,np.c_[z,r]).predict(q)
        forest.append(encode((1+v[:,8:]).prod(1).argmax(),v[:,:8]))
    return dict(nearest=near,trees=forest)

def predict(p,tag):
    torch.set_num_threads(1)
    f=P/(tag+".json")
    if not f.exists():
        data=visible(p)
        if tag=="controls":rows=controls(data)
        elif tag.isdigit():
            require(sha(STATE/f"neural_core/joint-{tag}.pt")==p["checkpoints"][tag],"checkpoint changed")
            rows={tag:neural(load_joint(int(tag)),data)}
        else:
            path=Path(sys.argv[2])
            require(sha(path)==tag,"candidate changed")
            m=Joint()
            m.load_state_dict(torch.load(path,map_location="cpu",weights_only=True))
            rows={tag:neural(m.eval(),data)}
        seal(f,rows)
    seal(D/(tag+"-lock.json"),dict(protocol=sha(D/"protocol.json"),outputs=sha(f)))

def grade(p,tags):
    rows={}
    for tag in tags:
        f=P/(tag+".json")
        require(read(D/(tag+"-lock.json"))==dict(protocol=sha(D/"protocol.json"),outputs=sha(f)),"unlocked")
        rows.update(read(f))
    require(all(len(r)==len(DOMAINS)*N for r in rows.values()),"missing answers")
    ledger=[]
    for i,j in enumerate(jobs(p)):
        effects,labels=case(*j)[1]
        assert labels.all(1).sum()==1
        actual=encode(0,effects)[1]
        rec={}
        for arm,values in rows.items():
            idx,codes=values[i]
            require(0<=idx<8 and len(codes)==8,"invalid answer")
            exact=np.asarray(codes)==actual
            success=int(labels[idx].all())
            rec[arm]=dict(success=success,guard_failure=int(1-labels[idx,1]),effects=int(exact.sum()),
                          both=success*int(exact[idx]))
        ledger.append(dict(domain=j[0],scores=rec))
    totals={}
    for domain in [*DOMAINS,"all"]:
        batch=[r["scores"]for r in ledger if domain=="all" or r["domain"]==domain]
        totals[domain]={a:dict(n=len(batch),**{k:sum(r[a][k]for r in batch)for k in batch[0][a]})for a in rows}
        print(domain,{k[:8]:v["success"]for k,v in totals[domain].items()})
    current=tags[-1]
    diffs={}
    for a in rows:
        if a==current:continue
        d=np.array([r["scores"][current]["success"]-r["scores"][a]["success"]for r in ledger]).reshape(len(DOMAINS),N)
        rng=np.random.default_rng(945)
        samples=sum(rng.choice(v,(5000,N)).mean(1)for v in d)/len(DOMAINS)
        diffs[a]=dict(delta=float(d.mean()),ci=np.quantile(samples,[.025,.975]).tolist())
    out="baseline"if current=="2200"else current
    seal(D/(out+".json"),dict(totals=totals,ledger=ledger,paired=diffs,locks={s:sha(D/(s+"-lock.json"))for s in tags}))
    print(totals["all"],diffs)

if __name__=="__main__":
    p=protocol()
    tags=["controls",*map(str,STEPS)]
    op=sys.argv[1]
    if op=="grade":grade(p,tags)
    elif op=="compare":
        candidate=sha(Path(sys.argv[2]))
        predict(p,candidate)
        grade(p,tags+[candidate])
    elif op=="freeze":print(sha(D/"protocol.json"))
    elif op in tags:predict(p,op)
    else:raise ValueError(op)
