from fast import *
from engine import neg
from copy import copy
from itertools import permutations
def rename(e,p):
    if isinstance(e,list):return [e[0]]+[rename(a,p) for a in e[1:]]
    return e if isinstance(e,int) else 'v'+str(p[int(e[1:])])
class Bank:
    def __init__(self,w,records,Q,align=True):
        self.items=[];self.owner=[];self.origin=[]
        d=w.d
        unique=set()
        for i,(owner,e) in enumerate(records):
            for p in (permutations(range(d)) if align else [tuple(range(d))]):
                a=rename(e,p);k=(owner,str(a))
                if k not in unique:
                    self.owner.append(owner);self.origin.append(i)
                    self.items.append(a);unique.add(k)
        self.origin=np.array(self.origin);self.owner=np.array(self.owner,dtype=str)
        self.h=table(self.items,w.X);self.f=table(self.items,Q)
        self.packed=np.packbits(self.h.astype('B'),axis=1)
        self.keys=[a.tobytes() for a in self.packed]
        self.invkeys=[(~a).tobytes() for a in self.packed]
        self.cost=np.array([len(str(a)) for a in self.items])
        self.rank=np.random.default_rng(349).permutation(len(self.items))
        self.start=0;self.elapsed=0;self.count=0
    def select(self,I,y,exclude,mode,k=16):
        avail=self.owner!=exclude
        if mode=='all':return np.flatnonzero(avail)
        if mode=='random':order=np.argsort(self.rank)
        else:
            errors=(self.h[:,I]!=y).sum(1)
            distance=np.minimum(errors,len(I)-errors)
            order=np.lexsort((self.rank,self.cost,distance))
        used=set();keep=[]
        for i in order:
            if not avail[i] or self.keys[i] in used:continue
            keep.append(i);used.update([self.keys[i],self.invkeys[i]])
            if len(keep)>=k:break
        return np.array(keep,dtype=int)
    def attach(self,w,I,y,exclude,mode):
        start=time.perf_counter()
        idx=self.select(I,y,exclude,mode)
        self.last=idx
        new=copy(w)
        terms=[self.items[i] for i in idx];terms+=list(map(neg,terms))
        new.rules=w.rules+terms;new.leaves=w.leaves+terms
        h=self.h[idx];h=np.vstack([h,1-h])
        new.H=np.vstack([w.H,h])
        new.L=np.vstack([w.L,h])
        new.candidates=np.vstack([w.candidates,h[:,1152:1344]])
        new.columns=np.vstack([w.columns.T,h.astype(np.int8)]).T
        new.keys=w.keys.union(self.keys[i] for i in idx).union(self.invkeys[i] for i in idx)
        new.packed=np.vstack([w.packed,self.packed[idx],~self.packed[idx]])
        new.penalty=np.r_[w.penalty,self.cost[idx]*.0001,np.array([len(str(a))*.0001 for a in terms[len(idx):]])].astype('f')
        self.active=new
        self.elapsed+=time.perf_counter()-start;self.count+=1
        return new
    def predict(self,w,e,base,Q,exclude='',mode='nearest'):
        def reveal(i):return int(oracle(e,w.X[i:i+1])[0])
        def retrieve(w,I,y):return self.attach(w,I,y,exclude,mode)
        ep=w.episode(reveal,retrieve=retrieve)
        z=self.f[self.last]
        panel=np.vstack([base,z,1-z])
        return project(self.active,ep,Q,panel)[1],ep
def source(d):
    data=read(P/'all.json')
    return [(data[i][0],e) for i,e in read(ROOT/'memory.json')[str(d)]]
def nbytes(w):
    return sum(v.nbytes for v in vars(w).values() if isinstance(v,np.ndarray))

