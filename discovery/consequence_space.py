"""Learn separate repair and regression effects. Preserve verified orderings in feature space."""
from .delta_rules import *
import numpy as np
from functools import lru_cache

OPS=("bind","return","reuse","operator","update","compare","offset","swap","constant","induced","project","connective")
@lru_cache(maxsize=4096)
def symbol(text):
    v=text.strip().strip("()")
    return [int(v.isidentifier()),int(v.lstrip("-").isdigit()),int(v in ("True","False")),int(v in ("0","1","-1")),
            int(v.startswith(("'",'"'))),int(v in ("None","[]","{}")),int("=="in v or "!="in v),
            int("<"in v or ">"in v),int("+"in v or "-"in v),int("["in v),min(len(v),64)/64]

def describe(src,baseline,ops):
    bits,visits=baseline
    bad={j for j,x in enumerate(bits)if not x}
    good=set(range(len(bits)))-bad
    lines=src.splitlines()
    result=[]
    occ=Counter(re.findall(r"\w+",src))
    for e in ops:
        k=e["op"].partition("/")[0]
        t=e["text"]
        old=src[e["lo"]:e["hi"]]
        line=e["line"]
        hit={idx for idx,row in enumerate(visits)if line in row}
        f=len(hit&bad)/max(1,len(bad))
        g=len(hit&good)/max(1,len(good))
        s=lines[line-1].lstrip()
        head=s.partition(" ")[0]
        result.append([1.,e["weight"],f,g,f-g,float(bool(visits)),float(bool(good)),len(bad)/max(1,len(bits)),
            line/len(lines),min(1,abs(len(t)-len(old))/32),float(len(t)>len(old)),
            min(occ[t],5)/5,min(occ[old],5)/5,float(t in src),float(t in s),
            float(head=="return"),float(head in ("if","while","elif")),float(head=="for"),
            *[float(k==op)for op in OPS],*symbol(old),*symbol(t),*symbol(t.removeprefix("return "))])
    if not result:return np.zeros((0,WIDTH))
    x=np.array(result)
    return np.c_[x,np.tanh(x@BASIS)]
BASIS=np.random.default_rng(9541).normal(0,.52,(63,96))
WIDTH=159
UTILITY=np.array([.3,-.25,.65])
def targets(bits,reply):
    y,done=reply or ([],False)
    fail=[i for i,b in enumerate(bits)if not b]
    control=[i for i,b in enumerate(bits)if b]
    fixes=sum(i<len(y)and y[i]for i in fail)
    broken=sum(i>=len(y)or not y[i]for i in control)
    return [fixes/max(len(fail),1),broken/max(len(control),1),int(bool(done and y and len(y)==len(bits)and all(y)))]

class Space:
    def __init__(self):
        self.A=np.eye(WIDTH)*2
        self.b=np.zeros((WIDTH,3))
        self.w=np.zeros_like(self.b)
        self.w[1,2]=.12
        self.constraints=np.empty((0,WIDTH))
        self.bound=np.empty(0)
        self.n=0
        self.count=0
    def observe(self,x,y):
        self.A+=x.T@x
        self.b+=x.T@y
        self.n+=len(x)
    def predict(self,x):
        return x@self.w
    def rank(self,x):
        return self.predict(x)@UTILITY
    def protect(self,x,y):
        # Protect one certified maximum against every measured unsuccessful rival.
        if len(x)<2:return
        z=self.rank(x)
        best=int(z.argmax())
        if not y[best,2]:return
        differences=x[best]-x[y[:,2]==0]
        if not len(differences):return
        margins=differences@(self.w@UTILITY)
        if margins.min()<=1e-8:return
        self.constraints=np.vstack([self.constraints,differences])
        self.bound=np.r_[self.bound,np.minimum(margins*.5,.002)]
        self.count+=1
    def consolidate(self,protect=True):
        candidate=np.linalg.solve(self.A,self.b)
        if protect and len(self.bound):
            # Project the predicted utility onto previous preference halfspaces.
            # Only the component parallel to the aggregate utility needs to move.
            w=candidate@UTILITY
            rows=self.constraints
            for _ in range(512):
                gaps=self.bound-rows@w
                i=gaps.argmax()
                if gaps[i]<1e-9:break
                p=rows[i]
                w+=1.1*gaps[i]*p/max(p@p,1e-12)
            if np.any(rows@w<self.bound-1e-8):
                # If nearly parallel constraints converge slowly, interpolate
                # from the last feasible checkpoint to the feasible boundary.
                last=self.w@UTILITY
                room=rows@last-self.bound
                step=rows@(last-w)
                mask=step>1e-10
                alpha=min(1.,float(np.min(np.maximum(room[mask],0)/step[mask]))) if mask.any()else 0.
                w=last+.99*alpha*(w-last)
            candidate+=np.outer(w-candidate@UTILITY,UTILITY)/(UTILITY@UTILITY)
            require(np.all(rows@(candidate@UTILITY)>=self.bound-1e-7),"prior order lost")
        self.w=candidate
    def store(self,path):
        import io
        out=io.BytesIO()
        np.savez_compressed(out,A=self.A,b=self.b,w=self.w,constraints=self.constraints,bound=self.bound,n=self.n,count=self.count)
        if not path.exists():atomic(path,out.getvalue())
        else:
            saved=self.restore(path)
            require(all(np.array_equal(v,getattr(saved,k))for k,v in vars(self).items()),"different model")
        return sha(path)
    @classmethod
    def restore(cls,path):
        obj=cls()
        with np.load(path,allow_pickle=False)as data:
            for k in vars(obj):setattr(obj,k,data[k]if data[k].ndim else int(data[k]))
        return obj
