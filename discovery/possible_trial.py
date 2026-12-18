"""Sealed experience, promotion and final evaluation. Only a proposed policy gets a new checkpoint."""
from .possible_worlds import A,TRAIN,EXTRA,scene,feedback,judge
from .possible import propose
from .concept_joint import load_joint
from forma.paths import *
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
import torch,numpy as np,sys,secrets,random
DEST=HOME/"results/possible"
BANK=STATE/"possible"
def pin():
    f=DEST/"trial.json"
    files={s:sha(HOME/"discovery"/(s+".py"))for s in ["possible","possible_worlds","possible_trial","reason","concept_lifetime","concept_joint","concept_cache","concept_policy","concept_agent"]}
    if not f.exists():
        seal(f,dict(files=files,train=TRAIN,extra=EXTRA,seed=secrets.randbits(42),
              counts=dict(experience=448,gate=192,test=192),base=sha(STATE/"neural_core/joint-2200.pt"),
              primary="hybrid vs neural, linked vs mixed, all plans including impossible. Promotion needs lower paired bound above zero vs hybrid on gate and no extra violations."))
    p=read(f)
    require(p["files"]==files and p["base"]==sha(STATE/"neural_core/joint-2200.pt"),"changed")
    return p
def cases(stage):
    p=pin()
    base=p["seed"]+10000000*["experience","gate","test"].index(stage)
    for k,kind in enumerate(TRAIN+(EXTRA if stage=="test"else [])):
        for i in range(p["counts"][stage]):yield kind,base+k*100000+i

def init():
    global M
    torch.set_num_threads(1)
    M=load_joint()
def raw(pair):
    kind,seed=pair
    world=scene(kind,seed)
    data,_,_=world
    arms,f=propose(M,*data,A,seed^32871)
    return world,arms,f
def experience(pair):
    world,arms,f=raw(pair)
    rng=random.Random(pair[1]+731)
    # One paid outcome per experience. No enumeration of hidden returns for training.
    k=rng.choice(list(arms))
    rank=rng.choice([1,1,1,2,4,8,32,256])
    idx=int(np.argsort(-arms[k])[rng.randrange(rank)])
    safe,desired=feedback(world,idx)
    return dict(feature=f[idx].tolist(),plan=idx,safe=safe,success=safe*desired)
def train(rows):
    from sklearn.linear_model import LogisticRegression
    a=np.array([v["feature"]for v in rows])
    mu=a.mean(0);sd=a.std(0)+.001
    params={}
    for k in ["safe","success"]:
        model=LogisticRegression(C=.25,max_iter=500).fit((a-mu)/sd,[r[k]for r in rows])
        params[k]=dict(w=model.coef_[0].tolist(),b=float(model.intercept_[0]))
    seal(BANK/"candidate.json",dict(params=params,mean=mu.tolist(),scale=sd.tolist(),evidence=sha(BANK/"experience.json")))
def predict(pair):
    _,arms,f=raw(pair)
    c=read(BANK/"candidate.json")
    x=(f-c["mean"])/c["scale"]
    prob={k:1/(1+np.exp(-x@v["w"]-v["b"]))for k,v in c["params"].items()}
    arms["student"]=prob["success"]+.12*prob["safe"]
    return {k:[int(v.argmax()),float(prob["success"][v.argmax()]),float(prob["safe"][v.argmax()])]for k,v in arms.items()}

def interval(d):
    d=np.asarray(d,dtype=float)
    res=np.random.default_rng(815).choice(d,(5000,len(d))).mean(1)
    return dict(delta=float(d.mean()),ci=np.quantile(res,[.025,.975]).tolist())
def grade(stage):
    f=BANK/(stage+".json")
    seal(DEST/(stage+"-lock.json"),dict(sha=sha(f),candidate=sha(BANK/"candidate.json"),trial=sha(DEST/"trial.json")))
    rows=read(f)
    totals={}
    ledger=[]
    for pair,arms in zip(cases(stage),rows,strict=True):
        kind=pair[0]
        safe,ok=judge(scene(*pair))
        record={}
        for name,(idx,pr,ps)in arms.items():
            success=int(ok[idx])
            record[name]=success
            for group in [kind,"familiar"if kind in TRAIN else "unseen"if kind!="noise"else "control"]:
                c=totals.setdefault(group+"/"+name,Counter())
                c.update(n=1,solved=success,preserved=int(safe[idx]),feasible=int(ok.any()),random=float(ok.mean()),
                         issued=int(pr>=.8 and ps>=.9),wrong=int(pr>=.8 and ps>=.9 and not success))
        ledger.append(dict(kind=kind,results=record))
    effects={}
    for group,names in [("familiar",TRAIN),("unseen",EXTRA[:-1])]:
        group_rows=[v["results"]for v in ledger if v["kind"]in names]
        if not group_rows:continue
        for a,b in [("student","hybrid"),("hybrid","neural"),("linked","mixed"),("hybrid","symbolic"),("linked","independent"),("hybrid","mixed_blend")]:
            effects[group+"/"+a+"-"+b]=interval([v[a]-v[b]for v in group_rows])
    seal(DEST/(stage+".json"),dict(totals=totals,effects=effects,ledger=ledger,lock=sha(DEST/(stage+"-lock.json"))))
    if stage=="gate":
        promote=effects["familiar/student-hybrid"]["ci"][0]>0 and totals["familiar/student"]["preserved"]>=totals["familiar/hybrid"]["preserved"]
        seal(DEST/"promotion.json",dict(promote=promote,gate=sha(DEST/"gate.json"),candidate=sha(BANK/"candidate.json")))
    for kind in TRAIN+EXTRA+["familiar","unseen"]:
        print(stage,kind,{k.split("/")[1]:v["solved"] for k,v in totals.items()if k.startswith(kind+"/")},flush=True)
def main():
    pin()
    with ProcessPoolExecutor(5,initializer=init)as pool:
        for stage in ["experience","gate","test"]:
            path=BANK/(stage+".json")
            if not path.exists():
                records=list(pool.map(experience if stage=="experience"else predict,cases(stage),chunksize=8))
                seal(path,records)
            if stage=="experience":train(read(path))
            else:grade(stage)
            print("done",stage,flush=True)
if __name__=="__main__":main()
