from refine import *
from judge import check
from collections import Counter
def candidates(fun,x,y,j,inv,fn):
    # Local alternatives that fit all current observations. Retry the wider
    # search after challenge if all the nearby hypotheses are contradicted.
    alt=np.vstack([j,expand(j[None,:],10)])
    loss,flip=match(fun,x,y,alt,fn)
    ok=loss==loss.min()
    return alt[ok],flip[ok].astype('B')
def update(fun,x,y,j,inv,fn,ask,pool,active,seed):
    opts,sign=candidates(fun,x,y,j,inv,fn)
    votes=labels(fun,pool,opts,fn)^sign[:,None]
    picked=[];wrong=np.zeros(len(opts),int)
    for k in range(8):
        if active:
            w=.02**(wrong-wrong.min())
            p=(w@votes)/w.sum()
            gain=p*(1-p);gain[picked]=-1
            q=int(gain.argmax())
        else:q=k
        picked.append(q)
        wrong+=votes[:,q]!=ask(q)
    xs=np.vstack([x,pool[picked]]);ys=np.r_[y,[ask(t) for t in picked]]
    i=int(wrong.argmin())
    if wrong[i]==0 and not np.any((oracle(fun,x[:,opts[i]])^sign[i])!=y):
        return opts[i],int(sign[i]),0
    pair=np.vstack([j,opts[i]])
    a,b,_,_=beam(fun,xs,ys,fn,pair,np.random.default_rng(seed))
    return a,b,1
def main():
    S=source_bank(6);model=dict(np.load(B/'metric.npz'));lib=library(6)
    out=[];ref=json.loads((B/'refine.json').read_text())
    for seed in [142,219]:
        n=10;r=np.random.default_rng(seed+n)
        for i,fun in enumerate(lib):
            p=r.permutation(n)[:6];flip=int(r.integers(2))
            x=draws(r,32,n);q=draws(r,512,n)
            y=oracle(fun,x[:,p])^flip
            target=oracle(fun,q[:,p])^flip
            r.random((2,n));r.random((2+2*len(steps(n)),n))
            fn=Kernel();init=align(S[i:i+1],moments(x,y[None,:])[0],model)[:,0]
            j,inv,count,miss=beam(fun,x,y,fn,init,np.random.default_rng(9001+i+seed))
            # Shared ordinary and small-integer probe pool, randomized order.
            rand=np.random.default_rng(2313+seed*100+i)
            pool=rand.permutation(np.vstack([draws(rand,256,n),rand.integers(-1,3,size=(256,n))]))
            assert not set(map(tuple,pool))&set(map(tuple,np.vstack([q,x])))
            def ask(t):return int(oracle(fun,pool[t:t+1,p])[0])^flip
            for name in ['base','random','active']:
                start=time.perf_counter()
                if name=='base':a,b,retry=j,inv,0
                else:
                    cache={}
                    def observe(t):
                        if t not in cache:cache[t]=ask(t)
                        return cache[t]
                    a,b,retry=update(fun,x,y,j,inv,fn,observe,pool,name=='active',415+i+seed)
                    assert len(cache)==8
                elapsed=time.perf_counter()-start
                pred=oracle(fun,q[:,a])^b
                loss=float((pred!=target).mean())
                if name=='base':assert loss==next(v[6] for v in ref if v[:4]==[10,seed,i,'refine'])
                actual=rename(fun,p.tolist());est=rename(fun,a.tolist())
                proof,wit=check(10,neg(actual) if flip else actual,neg(est) if b else est)
                assert proof!='proved' or loss==0
                out.append([seed,i,name,loss,elapsed,proof,retry,wit])
    (B/'challenge.json').write_text(json.dumps(out))
    for name in ['base','random','active']:
        rows=[z for z in out if z[2]==name]
        print(name,'loss',np.mean([z[3] for z in rows]),'perfect',sum(z[3]==0 for z in rows),'ms extra',np.mean([z[4] for z in rows])*1000,'status',Counter(z[5] for z in rows),'retry',sum(z[6] for z in rows))
    for name in ('base','random'):
        for field in (3,5):
            def metric(k):return np.array([z[field] if field==3 else int(z[field]=='proved') for z in out if z[2]==k]).reshape(2,-1).mean(0)
            diff=metric('active')-metric(name)
            print('active minus',name,field,np.quantile(np.random.default_rng(168).choice(diff,(5000,len(diff))).mean(1),[.025,.975]))
if __name__=='__main__':
    with threadpool_limits(limits=1):main()
