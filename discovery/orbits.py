"""Learn a permanent prior over local computations, with no supplied function names."""
from .possible import *
from collections import Counter
import json

@lru_cache(maxsize=32)
def subsets(d,k):
    select=np.asarray(list(itertools.combinations(range(d),k)))
    word=1<<np.arange(k)
    axes=(1<<select).sum(1)
    ids=np.arange(1<<d,dtype=np.int32)
    cells=np.zeros((len(ids),len(select)),np.uint8)
    for i in range(k):
        cells|=(((ids[:,None]>>select[:,i])&1)<<i).astype(np.uint8)
    return select,axes,cells

def constraints(states,y,k,x):
    roles,axes,cells=subsets(x.shape[1],k)
    val=(1<<cells[states].astype(np.int32))
    pos=np.bitwise_or.reduce(val[y>0],axis=0)
    neg=np.bitwise_or.reduce(val[y<0],axis=0)
    return pos,neg

@lru_cache(maxsize=None)
def orbit(k,t):
    # The same operation may be measured in different orders or polarities.
    variants=set()
    for perm in itertools.permutations(range(k)):
        for mask in range(1<<k):
            transformed=0
            for i in range(1<<k):
                v=sum(((i>>j)&1)<<q for q,j in enumerate(perm))^mask
                transformed|=((t>>v)&1)<<i
            variants.add(transformed)
            variants.add(transformed^((1<<(1<<k))-1))
    return tuple(sorted(variants))

def extract(counts,x,y):
    ids=codes(x)
    for target in y.T:
        for k in (1,2,3):
            a,b=constraints(ids,target,k,x)
            possible=np.flatnonzero((a&b)==0)
            if not len(possible):continue
            if len(possible)==1:
                j=possible[0]
                if (a[j]|b[j])==(1<<(1<<k))-1:
                    cls=orbit(k,int(a[j]))[0]
                    counts[f"{k}/{cls}"]+=1
            break

class Library:
    def __init__(self,counts,flat=False):
        self.maps={}
        for k in (1,2,3):
            n=1<<(1<<k)
            prior=np.ones(n,dtype=float)*.01
            if not flat:
                for s,c in counts.items():
                    a,b=map(int,s.split("/"))
                    if a!=k:continue
                    ind=list(orbit(k,b))
                    prior[ind]+=c/len(ind)
            prior/=prior.sum()
            self.maps[k]=prior
    def candidate(self,x,y,credit,seed,w):
        r=np.random.default_rng(seed)
        ids=codes(x)
        learned={}
        for j,target in enumerate(y.T):
            if len(set(target))==1:continue
            for k,prior in self.maps.items():
                a,b=constraints(ids,target,k,x)
                valid=np.flatnonzero((a&b)==0)
                if not len(valid):continue
                functions=np.arange(len(prior))
                eligible=((functions&a[valid,None])==a[valid,None])&((functions&b[valid,None])==0)
                row,op=np.nonzero(eligible)
                columns=valid[row]
                roles=subsets(x.shape[1],k)[0][columns]
                importance=(.2+x.shape[1]*credit[j,roles]).prod(1)
                prob=prior[op]*importance
                source=r.choice(len(prob),size=w,p=prob/prob.sum())
                learned[j]=(k,columns[source],op[source])
                break
        return learned

class Filled(Program):
    def __init__(self,x,y,mask,rng,slots):
        super().__init__(x,y,mask,rng)
        self.slots=slots
    def __call__(self,states):
        z=super().__call__(states)
        for j,(k,columns,functions)in self.slots.items():
            code=subsets(self.x.shape[1],k)[2][states,columns[:,None]]
            z[:,:,j]=((functions[:,None]>>code)&1)*2-1
        return z

def plans(model,data,A,seed,libs,w=48):
    x,y,r,start=data
    states,prior,cx,cr=compile_views(model,x,y,r,start,A)
    rng=np.random.default_rng(seed)
    tx=alternatives(x,y,cx,rng,w,True)
    tr=alternatives(y,r,cr,rng,w,True)
    results={}
    for name in ["unchanged",*libs]:
        lib=libs.get(name)
        slots=lib.candidate(x,y,cx,seed+21,w)if lib else {}
        goals=lib.candidate(y,r,cr,seed+13,w)if lib else {}
        random=np.random.default_rng(seed+71)
        effect=Filled(x,y,tx,random,slots)
        judge=Filled(y,r,tr,random,goals)
        for f,obs,want in [(effect,x,y),(judge,y,r)]:
            require(bool((f(np.broadcast_to(codes(obs),(w,len(obs))))==want[None]).all()),"inconsistent program")
        mid=effect(np.broadcast_to(codes(states),(w,len(A))))
        safe=judge(codes(mid))[:,:,1]>0
        src=np.repeat(codes(mid),len(A),1)|(np.tile(codes(A),len(A))[None]<<y.shape[1])
        valid=np.repeat(safe,len(A),1)&(judge(codes(effect(src)))>0).all(2)
        score=.65*valid.mean(0)+.35*prior
        results[name]=[int(score.argmax()),len(slots),len(goals)]
    return results
