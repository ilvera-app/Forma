"""Frozen predictions before and after the coding stream, with a practice-only retention gate."""
from evaluation.joint_choices import *
from discovery.joint_choice import packet
from .joint_bank import F as human
from discovery.joint_core import D as results,P as archive
import sys
ROOT=results/"retention"
STORE=archive/"retention"
def extract(items):
    x,_,_=proposals(*map(np.stack,zip(*(make("v1",j)[0]for j in items))))
    return x.tolist()
def protocol():
    path=ROOT/"protocol.json"
    files=[sha(p)for p in [__file__,HOME/"discovery/joint_core.py",HOME/"discovery/joint_choice.py",results/"choices/protocol.json",results/"human/protocol.json"]]
    if not path.exists():
        seal(path,dict(files=files,calibration=[[k,secrets.randbits(51)]for k in [*KINDS,"temporal"]for _ in range(24)],
            criterion="largest blend in [1,.5,.25,.125,0] with no practice MSE or hits regression vs pre-code. Never choose on test cases."))
    p=read(path)
    require(p["files"]==files,"changed")
    return p
def bank():
    p=protocol()
    with ProcessPoolExecutor(4,initializer=start)as pool:
        jobs=p["calibration"]
        b=list(pool.map(packet,[jobs[t:t+11]for t in range(0,len(jobs),11)]))
        u,y=[np.concatenate(v)for v in zip(*b)]
        seal(STORE/"calibration.json",dict(x=u.tolist(),y=y.tolist()))
        original=tasks("v1")
        xs=sum(pool.map(extract,[original[i:i+12]for i in range(0,len(original),12)]),[])
        seal(STORE/"features.json",xs)
    seal(ROOT/"lock.json",dict(files=[sha(STORE/f"{k}.json")for k in ["calibration","features"]],protocol=key(p)))
def predict():
    p=protocol()
    require(read(ROOT/"lock.json")==dict(files=[sha(STORE/f"{k}.json")for k in ["calibration","features"]],protocol=key(p)),"bank")
    models=dict(before=read(archive/"model4.json")["state"],bugs=read(archive/"bugs/joint/30.json")["after"])
    for j in (81,163):
        file=human/f"proposals/{j}.json"
        require(sha(file)==read(results/f"human/lock{j//82}.json")["head"],"coding model")
        models[str(j+1)]=read(file)["state"]["joint"]["core"]
    cal=read(STORE/"calibration.json")
    x=np.array(cal["x"])
    y=np.array(cal["y"])
    qs=np.array(read(STORE/"features.json"))
    out={}
    def stats(logits):
        return [float(np.mean((logits-y)**2)),int(y[np.arange(len(y)),logits.argmax(1)].sum())]
    initial=Core(models["before"])
    prior=initial.predict(x)[0]
    q0=initial.predict(qs)[0]
    l,h=stats(prior)
    for k,m in models.items():
        core=Core(m)
        proposed=core.predict(x)[0]
        q1=core.predict(qs)[0]
        for alpha in (1.,.5,.25,.125,0.):
            err,hits=stats(prior+(proposed-prior)*alpha)
            if err<=l and hits>=h:break
        out[k]=dict(n=core.n,alpha=alpha,validation=stats(proposed),raw=q1.argmax(1).tolist(),
                    guarded=(q0+(q1-q0)*alpha).argmax(1).tolist())
    seal(STORE/"decisions.json",out)
    seal(ROOT/"outputs.json",dict(output=key(out)))
def check():
    out=read(STORE/"decisions.json")
    require(key(out)==read(ROOT/"outputs.json")["output"],"predictions")
    old=read(archive/"choices/v1.json")
    labels=[]
    for i,job in enumerate(tasks("v1")):
        require(out["before"]["raw"][i]==old[i]["4"][0],"replay")
        labels.append(make("v1",job)[1][1].all(1))
    w=np.stack(labels)
    totals={k:dict(n=v["n"],alpha=v["alpha"],validation=v["validation"],
                   **{a:int(w[np.arange(len(w)),v[a]].sum())for a in ["raw","guarded"]})for k,v in out.items()}
    print(totals)
    seal(ROOT/"scores.json",totals)
if __name__=="__main__":
    if sys.argv[1]=="bank":bank()
    else:predict();check()
