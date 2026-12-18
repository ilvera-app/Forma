"""New seeds, equal budget. No peeking at solver results during search."""
from challenge import *
def main():
    lib=library(6);model=dict(np.load(B/'metric.npz'));S=source_bank(6)
    out=[]
    for seed in [8321,3124]:
        n=10;r=np.random.default_rng(seed)
        for i,fun in enumerate(lib):
            p=r.permutation(n)[:6];flip=int(r.integers(2))
            x=draws(r,32,n);q=draws(r,512,n)
            pool=r.permutation(np.vstack([draws(r,256,n),r.integers(-1,3,size=(256,n))]))
            pool=pool[np.sort(np.unique(pool,axis=0,return_index=True)[1])]
            assert not set(map(tuple,pool))&set(map(tuple,np.vstack([q,x])))
            assert len(set(map(tuple,x)))==32 and len(set(map(tuple,pool)))==len(pool)
            def oracle_call(x):return oracle(fun,x[:,p])^flip
            for name in ['ordinary','random','active','simple-active','blind-active']:
                fn=Kernel();start=time.perf_counter()
                budget=32 if name=='ordinary' else 24
                xx=x[:budget];y=oracle_call(xx)
                if name=='blind-active':
                    orders=np.random.default_rng(seed+i+77).random((2,n)).argsort(1)[:,:6]
                else:
                    orders=align(S[i:i+1],moments(xx,y[None,:])[0],None if name=='simple-active' else model)[:,0]
                a,b,count,miss=beam(fun,xx,y,fn,orders,np.random.default_rng(9001+i+seed))
                retry=0;asked={}
                if budget==24:
                    def ask(t):
                        if t not in asked:asked[t]=int(oracle_call(pool[t:t+1])[0])
                        return asked[t]
                    a,b,retry=update(fun,xx,y,a,b,fn,ask,pool,name!='random',415+i+seed)
                elapsed=time.perf_counter()-start
                assert budget+len(asked)==32
                pred=oracle(fun,q[:,a])^b
                loss=float((pred!=oracle_call(q)).mean())
                actual=rename(fun,p.tolist());est=rename(fun,a.tolist())
                proof,wit=check(10,neg(actual) if flip else actual,neg(est) if b else est)
                assert proof!='proved' or loss==0
                out.append([seed,i,name,loss,elapsed,proof,retry,wit,p.tolist(),a.tolist(),list(asked)])
    (B/'equal.json').write_text(json.dumps(out))
    for name in ['ordinary','random','active','simple-active','blind-active']:
        rows=[z for z in out if z[2]==name]
        print(name,'loss',np.mean([z[3] for z in rows]),'perfect',sum(z[3]==0 for z in rows),'ms',np.mean([z[4] for z in rows])*1000,'status',Counter(z[5] for z in rows),'retry',sum(z[6] for z in rows))
    for name in ('ordinary','random','simple-active','blind-active'):
        for field in (3,5):
            def metric(k):return np.array([z[field] if field==3 else int(z[field]=='proved') for z in out if z[2]==k]).reshape(2,-1).mean(0)
            diff=metric('active')-metric(name)
            print('active minus',name,field,np.quantile(np.random.default_rng(168).choice(diff,(5000,len(diff))).mean(1),[.025,.975]))
if __name__=='__main__':
    with threadpool_limits(limits=1):main()

