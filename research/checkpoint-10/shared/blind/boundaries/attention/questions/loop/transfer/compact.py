from retrieve import *

class Compact(Bank):
    """Same ranking, bit-packed rows, one scratch space per serial worker."""
    def __init__(self,w,records,Q,align=True):
        self.items=[];owners=[];bits=[];pred=[]
        d=w.d
        variants=list(permutations(range(d))) if align else [tuple(range(d))]
        X=np.vstack([w.X,Q])
        grid=np.vstack([X[:,p] for p in variants])
        assert len(w.X)%8==len(Q)%8==0
        unique=set()
        for owner,e in records:
            values=oracle(e,grid).reshape(len(variants),-1)
            packed=np.packbits(values,axis=1)
            for i,p in enumerate(variants):
                a=rename(e,p);k=(owner,str(a))
                if k in unique:continue
                owners.append(owner);self.items.append(a);unique.add(k)
                bits.append(packed[i,:len(w.X)//8]);pred.append(packed[i,len(w.X)//8:])
        self.owner=np.array(owners,dtype=str)
        self.packed=np.stack(bits);self.f=np.stack(pred)
        self.cost=np.array([len(str(a)) for a in self.items])
        self.rank=np.random.default_rng(349).permutation(len(self.items))
        self.tie=self.cost*len(self.items)+self.rank
        self.scale=int(self.tie.max()+1)
        self.elapsed=0;self.count=0
    def select(self,I,y,exclude,mode,k=16):
        avail=self.owner!=exclude
        if mode=='all':return np.flatnonzero(avail)
        k=min(k,int(avail.sum()))
        if not k:return np.empty(0,int)
        if mode=='random':score=self.rank.copy()
        else:
            ids=np.array(I)
            bits=(self.packed[:,ids//8]>>(7-ids%8).astype('B')[:,None].T)&1
            errors=(bits!=np.array(y,dtype='B')).sum(1)
            score=self.scale*np.minimum(errors,len(I)-errors)+self.tie
        score[~avail]=np.iinfo(np.int64).max
        size=min(2*k,len(score))
        while True:
            pool=np.argpartition(score,size-1)[:size]
            order=pool[np.argsort(score[pool])]
            keep=[];seen=set()
            for i in order:
                if not avail[i]:continue
                row=self.packed[i];key=row.tobytes()
                if key in seen:continue
                keep.append(i);seen.update((key,(~row).tobytes()))
                if len(keep)==k:break
            if len(keep)==k or size==len(score):return np.array(keep,dtype=int)
            size=min(2*size,len(score))
    def attach(self,w,I,y,exclude,mode):
        start=time.perf_counter()
        idx=self.select(I,y,exclude,mode)
        self.last=idx
        new=copy(w)
        terms=[self.items[i] for i in idx];terms+=list(map(neg,terms))
        new.leaves=w.leaves+terms
        new.rules=w.rules+terms
        h=np.unpackbits(self.packed[idx],axis=1)
        h=np.vstack([h,1-h]);p=self.packed[idx]
        rows=np.vstack([p,~p])
        cache=getattr(w,'workspace',None)
        if cache is None:
            cache={};w.workspace=cache
        def extend(name,base,extra):
            n=len(base)+len(extra)
            if name not in cache or len(cache[name])<n:
                v=np.empty((len(base)+max(128,len(extra)),base.shape[1]),base.dtype)
                v[:len(base)]=base
                cache[name]=v
            arr=cache[name][:n]
            arr[len(base):]=extra
            return arr
        new.H=extend('H',w.H,h)
        new.L=extend('L',w.L,h)
        new.candidates=extend('candidates',w.candidates,h[:,1152:1344])
        new.columns=extend('columns',w.columns.T,h).T
        new.keys=w.keys.union(row.tobytes() for row in rows)
        new.packed=extend('packed',w.packed,rows)
        new.penalty=np.r_[w.penalty,np.array([len(str(a))*.0001 for a in terms])].astype('f')
        self.active=new
        self.elapsed+=time.perf_counter()-start;self.count+=1
        return new
    def predict(self,w,e,base,Q,exclude='',mode='nearest'):
        def reveal(i):return int(oracle(e,w.X[i:i+1])[0])
        def retrieve(w,I,y):return self.attach(w,I,y,exclude,mode)
        ep=w.episode(reveal,retrieve=retrieve)
        z=np.unpackbits(self.f[self.last],axis=1)
        panel=np.vstack([base,z,1-z])
        return project(self.active,ep,Q,panel)[1],ep

