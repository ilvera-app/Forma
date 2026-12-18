from roles import *
from scale import neighbors
class RoleBank(Compact):
    def __init__(self,w,Q,model):
        self.X=w.X
        self.Q=Q
        self.d=d=w.d
        self.model=model
        self.lib=library(d)
        self.S=source_bank(d)
        self.elapsed=0;self.count=0
        self.costs=np.array([len(str(e)) for e in self.lib])
        self.moves=np.vstack([np.arange(d),neighbors(np.arange(d),d)])
        self.fn=Kernel()
    def choose(self,x,y,mode,rng):
        d=self.d;count=32
        if mode=='random':
            ids=rng.permutation(len(self.lib))[:count]
            return ids,rng.random((count,d)).argsort(1)
        raw=moments(x,y[None,:])[0]
        if mode=='learned':v=raw@self.model['M'];W=self.model['W']
        else:v=raw;W=np.eye(raw.shape[-1],dtype='f')
        # Lower bound by relaxing the one-to-one condition, then solve the
        # exact assignment for shortlisted rules, in both output polarities.
        S=self.S
        cross=(S.reshape(-1,S.shape[2])@(W@v.T)).reshape(len(S),d,d)
        norm=(S@W*S).sum(2)[:,:,None]+(v@W*v).sum(1)[None,None,:]
        costs=np.concatenate([norm-2*cross,norm+2*cross])
        bound=np.maximum(costs.min(2).sum(1),costs.min(1).sum(1))
        m=96
        ids=np.argpartition(bound,m-1)[:m]
        perm=np.stack([linear_sum_assignment(c)[1] for c in costs[ids]])
        best=costs[ids[:,None],np.arange(d),perm].sum(1)
        order=np.argsort(best)[:count]
        return ids[order]%len(S),perm[order]
    def select(self,I,y,exclude,mode,k=16):
        x=self.X[I];d=self.d;y=np.asarray(y)
        rng=np.random.default_rng(411)
        ids,perm=self.choose(x,y,mode,rng)
        arrangements=perm[:,self.moves]
        errors=[]
        for i,p in zip(ids,arrangements):
            z=x[:,p].transpose(1,0,2).reshape(-1,d)
            v=self.fn(self.lib[i],z).reshape(len(p),len(I))
            errors.append((v!=y).sum(1))
        errors=np.ravel(errors)
        order=np.lexsort((rng.random(len(errors)),np.repeat(self.costs[ids],len(self.moves)),np.minimum(errors,len(I)-errors)))
        items=[];bits=[];pred=[];seen=set()
        grid=np.vstack([self.X,self.Q])
        for j in order:
            i,h=divmod(j,len(self.moves));a=rename(self.lib[ids[i]],arrangements[i,h])
            val=self.fn(a,grid)
            packed=np.packbits(val[:len(self.X)])
            key=packed.tobytes()
            if key in seen:continue
            seen.update((key,(~packed).tobytes()))
            items.append(a);bits.append(packed);pred.append(np.packbits(val[len(self.X):]))
            if len(items)==k:break
        self.packed=np.stack(bits);self.f=np.stack(pred)
        self.items=items;self.cost=np.array(list(map(lambda e:len(str(e)),items)))
        return np.arange(len(items))
def evaluate(tag,arms):
    data=read(P/'all.json') if tag=='cross' else read(HERE/(tag+'.json'))
    previous=np.load(HERE/(tag+'-compact.npz'))
    old=read(HERE/(tag+'-compact.json'))
    model=dict(np.load(B/'metric.npz'))
    outputs={k:previous[k].copy() for k in ('empty','wide-nearest')}
    for k in arms:outputs[k]=np.zeros_like(outputs['empty'])
    score=np.empty_like(outputs['empty'])
    log={};timing=Counter()
    for d in (3,4,5):
        w=Fast(d);Q=grids(d)[2];panel=table(w.rules,Q)
        start=time.perf_counter();b=RoleBank(w,Q,model)
        print(d,'setup',time.perf_counter()-start,'descriptor bytes',b.S.nbytes,'attempts',32*len(b.moves),'vs',len(b.lib)*math.factorial(d),flush=True)
        for i,(pkg,_,_,k,e) in enumerate(data):
            if k!=d:continue
            log[i]={}
            for name in arms:
                start=time.perf_counter()
                pred,ep=b.predict(w,e,panel,Q,mode=name)
                timing[name]+=time.perf_counter()-start
                assert ep['I'][:16]==old[str(i)]['empty'][0]['I'][:16]
                outputs[name][i]=pred
                log[i][name]=[ep,b.items]
                if name=='learned':
                    for r,a in enumerate(b.items):
                        np.testing.assert_array_equal(np.packbits(oracle(a,w.X)),b.packed[r])
                        np.testing.assert_array_equal(np.packbits(oracle(a,Q)),b.f[r])
            score[i]=oracle(e,Q)
    keep=np.array([r[3]>=3 for r in data])
    owners=np.array([r[0].lower().split('/')[0] for r in data])[keep]
    print(tag,sum(keep),len(set(owners)),{k:round(v*1000/sum(keep),3) for k,v in timing.items()},flush=True)
    stats={}
    for name,p in outputs.items():
        err=((p[keep]-score[keep])**2).mean(1)
        stats[name]=np.array([err[owners==o].mean() for o in np.unique(owners)])
        print(name,'owner loss',stats[name].mean(),'mean loss',err.mean(),'wrong',((p[keep]>.5)!=score[keep]).mean())
    for name,t in stats.items():
        diff=stats['learned']-t
        print('learned minus',name,np.quantile(np.random.default_rng(90).choice(diff,(5000,len(t))).mean(1),[.025,.975]))
    print('gain retained',np.mean(stats['empty']-stats['learned'])/np.mean(stats['empty']-stats['wide-nearest']))
    (B/(tag+'-log.json')).write_text(json.dumps(log))
    np.savez(B/(tag+'-scores.npz'),**{k:v[keep] for k,v in outputs.items()})
if __name__=='__main__':
    with threadpool_limits(limits=1):
        for tag in sys.argv[1:]:evaluate(tag,['learned','simple','random'])

