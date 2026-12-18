"""Lock all actions and effect predictions before grading. No test-time updates."""
from evaluation.transport_fit import D,P,torch
from discovery.transfer_memory import Transfer
from evaluation.experience_confirm import packet,DOMAINS,library,LIB
from forma.paths import *
import numpy as np,secrets,sys
R=D/"general"
G=P/"general"

def design():
    path=R/"protocol.json"
    files=[sha(q) for q in [__file__,HOME/"evaluation/shared_world.py",HOME/"evaluation/relation_trial.py",
        HOME/"evaluation/consequence_trial.py",HOME/"discovery/transfer_memory.py",HOME/"discovery/transport_field.py",D/"protocol.json",
        D/"2200.json",D.parent/"projected/log.json"]]
    if not path.exists():
        orig=read(HOME/"results/experience/confirm/protocol.json")["jobs"]["original"]
        seed=lambda:((1<<62)+(1<<58))+secrets.randbits(51)
        jobs=dict(original=orig,software=[[k,seed()]for k in sorted(LIB)for _ in range(64)])
        for k in ("fresh_a","fresh_b","alternate"):
            jobs[k]=[[w,seed()]for w in DOMAINS for _ in range(256)]
        seal(path,dict(files=files,jobs=jobs,
              goal="Transfer after 2200 batches vs frozen. Primary combined two fresh V1 panels. Require >5 points and zero losses. Other models diagnostic only."))
    s=read(path)
    require(s["files"]==files,"versions")
    return s

def samples(tag,jobs):
    for j in jobs:
        case=library(*j) if tag=="software" else packet(tag,j)
        if case is not None:yield j,case

def load():
    f=P.parent/"projected/step-11.pt"
    require(sha(f)==read(D.parent/"projected/log.json")[-1]["version"],"training")
    return Transfer.load(f).connect(P/"2200.pt",read(D/"2200.json")["sha"])

@torch.inference_mode()
def run(s):
    torch.set_num_threads(2)
    m=load()
    records={}
    for tag,jobs in s["jobs"].items():
        public=[c[0]for j,c in samples(tag,jobs)]
        arms={}
        for i in range(0,len(public),32):
            x,z,r,q=[torch.tensor(np.stack(t),dtype=torch.float32)for t in zip(*public[i:i+32])]
            require(not (x[:,:,None]==q[:,None]).all(3).any(),"query visible")
            values,live,trust=m.policy(x,z,r,q)
            if i==0:
                require(torch.equal(m.choose(x,z,r,q),values["live"][0].argmax(1)),"deployed action mismatch")
            for k,(a,e) in values.items():
                codes=(e>0).long()@(1<<torch.arange(8))
                arms.setdefault(k,[]).extend(torch.cat([a.argmax(1)[:,None],codes,live.long()[:,None]],1).tolist())
        records[tag]=arms
        print(tag,flush=True)
    seal(R/"lock.json",dict(version=key(s),answers=seal(G/"answers.json",records)))

def grade(s):
    require(read(R/"lock.json")==dict(version=key(s),answers=sha(G/"answers.json")),"lock")
    scores={}
    diff=[]
    for tag,arms in read(G/"answers.json").items():
        truth=[(j[0],c[1]) for j,c in samples(tag,s["jobs"][tag])]
        hits={}
        effect={}
        for name,rows in arms.items():
            hits[name]=np.array([int(y[row[0]].all())for row,(_,(z,y))in zip(rows,truth,strict=True)])
            effect[name]=np.array([(np.asarray(row[1:9])==((z>0)@(1<<np.arange(8)))) for row,(_,(z,y))in zip(rows,truth,strict=True)])
        result={}
        for k,v in hits.items():
            delta=v-hits["previous"]
            e=effect[k]
            result[k]=dict(n=len(v),omitted=len(s["jobs"][tag])-len(v),total=int(v.sum()),wins=int((delta>0).sum()),losses=int((delta<0).sum()),
                exact_vectors=int(e.sum()),gained_vectors=int((e&~effect["previous"]).sum()),lost_vectors=int((~e&effect["previous"]).sum()),
                domains={w:int(sum(a for a,(t,_)in zip(v,truth)if t==w))for w in sorted({t for t,_ in truth})})
        result["activated"]=sum(row[-1] for row in arms["live"])
        scores[tag]=result
        print(tag,{k:v["total"]for k,v in result.items() if k!="activated"},result["activated"])
        if tag.startswith("fresh"):diff.extend(hits["live"]-hits["previous"])
    d=np.array(diff)
    scores["paired"]=dict(delta=float(d.mean()),ci=np.quantile(np.random.default_rng(814).choice(d,(5000,len(d))).mean(1),[.025,.975]).tolist(),
        wins=int((d>0).sum()),losses=int((d<0).sum()))
    print(scores["paired"])
    seal(R/"scores.json",scores)
if __name__=="__main__":
    s=design()
    if sys.argv[1]=="run":run(s)
    grade(s)
