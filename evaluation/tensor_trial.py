"""Frozen neural induction with two input-only endpoint batches. Compare fixed attention."""
from evaluation.tensor_fit import load,TensorProcess,torch,D,P
from evaluation.bridge_data import train,queries,observe,NEW
from evaluation.terminal_fit import tensors
from forma.paths import *
import numpy as np,secrets,time,sys
FAMILIES=NEW+("braid","carousel","odometer")

class Fixed(TensorProcess):
    """Strong untrained attention control with the same third-degree activations."""
    def bind(self,x,y):
        dot=self.lift(x).transpose(1,2)@y/x.size(1)
        return dot*(dot.abs()*20).softmax(1)
    def read(self,ctx,q):return self.lift(q)@ctx

def design():
    path=D/"design.json"
    files=[sha(q)for q in (__file__,HOME/"evaluation/bridge_data.py",HOME/"evaluation/experience_unseen.py",
            HOME/"discovery/tensor_process.py",D/"log.json")]
    if not path.exists():
        seal(path,dict(files=files,systems=[[k,(1<<58)+secrets.randbits(51)]for k in FAMILIES for _ in range(16)],
                       sizes=[32,64,128],horizons=[12,48],n=64,
                       goal="Primary mixer at 64 observed endpoints, 12 steps. Require >90%. Report every family and strong fixed-attention control."))
    s=read(path)
    require(s["files"]==files,"versions")
    return s
@torch.inference_mode()
def run(s):
    torch.set_num_threads(3)
    systems=s["systems"]
    short,long=map(tensors,zip(*(train(k,i,64,64)for k,i in systems)))
    questions={t:tuple(z*2-1 for z in tensors([queries(i,s["n"],t)for k,i in systems]))for t in s["horizons"]}
    out={}
    timing={}
    models=dict(fixed=Fixed(),initial=load(0),final=load(8))
    for b in s["sizes"]:
        for name,m in models.items():
            n=b//2
            start=time.perf_counter()
            ctx=m.compile(tuple(t[:,:n]for t in short),tuple(t[:,:n]for t in long))
            timing[f"{name}-{b}"]=time.perf_counter()-start
            for t,(x,a) in questions.items():
                if t!=12 and (b!=64 or name=="initial"):continue
                start=time.perf_counter()
                pred=m.forecast(ctx,x,a)
                code=f"{name}-{b}-{t}"
                timing[code]=time.perf_counter()-start
                out[code]=((pred>0).long()@(1<<torch.arange(6))).tolist()
    seal(D/"lock.json",dict(version=key(s),answers=seal(P/"answers.json",out)))
    save(D/"time.json",timing)
def grade(s):
    require(read(D/"lock.json")==dict(version=key(s),answers=sha(P/"answers.json")),"lock")
    answers=read(P/"answers.json")
    report={}
    for t in s["horizons"]:
        y=np.stack([observe(k,i,*queries(i,s["n"],t)) for k,i in s["systems"]])
        truth=(y>0).astype(int)@(1<<np.arange(6))
        for code,data in answers.items():
            if not code.endswith(f"-{t}"):continue
            correct=(np.array(data)==truth)
            by_family=correct.reshape(len(FAMILIES),-1)
            report[code]=dict(all=float(correct.mean()),correct=int(correct.sum()),n=int(correct.size),
                   exact={k:int(r.sum())for k,r in zip(FAMILIES,by_family)},
                   per_family=int(by_family.shape[1]))
            print(code,report[code]["exact"])
    seal(D/"scores.json",report)
if __name__=="__main__":
    s=design()
    if sys.argv[1]=="run":run(s)
    grade(s)
