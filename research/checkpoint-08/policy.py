"""No corpus access. A fixed prior over anonymous integer-valued slots."""
import numpy as np
def library(X):
    rng=np.random.default_rng(1287)
    a=[]
    for i,x in enumerate(X.T):
        for c in (-16,-4,-1,0,1,2,4,16):
            a.extend([x<c,x==c])
        for y in X.T[:i]:a.extend([x<y,y<x,x==y,x+y<0,x*y>0])
    A=np.array(a)
    out=[A,np.ones((1,len(X)),bool)]
    for depth in (2,3):
        v=A[rng.integers(len(A),size=(depth,256))]^rng.integers(2,size=(depth,256,1)).astype(bool)
        out.append(np.logical_and.reduce(v))
    base=np.vstack(out)
    return np.vstack([base,~base]).astype('f')
def distances(x):
    v=np.einsum('ij,ij->i',x,x)
    return v[:,None]+v[None,:]-2*x@x.T
class Protocol:
    def __init__(self,x):
        self.h=library(x)
        self.dist={'space':distances(x.astype('f')),'cover':distances(self.h.T)}
        self.starts={}
        for m,D in self.dist.items():
            seq=[0,1]
            for _ in range(30):
                score=D[seq].min(axis=0);score[seq]=-1
                seq.append(int(score.argmax()))
            self.starts[m]=seq
        self.starts['random']=list(range(32)) # candidate order is random
    def select(self,name,ask):
        if name in self.starts:
            return [(k,int(ask(k))) for k in self.starts[name]]
        h=self.h;asked=[];seq=[]
        w=np.full(len(h),1/len(h),dtype='f')
        for step in range(32):
            if step<2:k=step
            else:
                p=w@h
                if name=='uncertain':score=p*(1-p)
                else:
                    # Intervention utility: reduction of posterior squared error at other pool points.
                    # Estimate by a rotating panel of 32 unasked outcome coordinates.
                    ids=(np.arange(128)*47+13*step)%128
                    panel=ids[~np.isin(ids,asked)][:32]
                    cross=((h[:,panel].T-p[panel,None])*w)@h
                    q=.06+.88*p
                    score=(cross**2).sum(0)/(q*(1-q))
                score[asked]=-1
                k=int(score.argmax())
            y=int(ask(k));seq.append((k,y));asked.append(k)
            w*=np.where(h[:,k]==y,.94,.06).astype('f')
            w/=w.sum()
        return seq
def posterior(h,seq):
    idx,y=np.array(seq).T
    misses=(h[:,idx]!=y).sum(axis=1)
    w=(.06/.94)**(misses-misses.min())
    return (w/w.sum()).astype('f')


