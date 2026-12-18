from roles import *
from collections import defaultdict
def prepare(d,lib,diverse):
    rng=np.random.default_rng(9521+d)
    inputs=draws(rng,256,d);budget=2*d-2
    count=min(3*budget,math.factorial(d)-1)
    kernel=Kernel()
    out=[]
    for rule in lib:
        identity=tuple(range(d));seen={identity};pool=[identity]
        while len(pool)<=count:
            p=tuple(map(int,rng.permutation(d)))
            if p not in seen:seen.add(p);pool.append(p)
        selected=list(range(1,budget+1))
        if diverse:
            z=inputs[:,np.array(pool)].transpose(1,0,2).reshape(-1,d)
            bits=kernel(rule,z).reshape(len(pool),-1)
            dist=np.full(len(pool),257)
            selected=[];j=0
            for _ in range(budget):
                delta=(bits!=bits[j]).sum(1)
                dist=np.minimum(dist,np.minimum(delta,256-delta))
                dist[j]=-1
                j=int(dist.argmax());selected.append(j)
        out.extend(('sample',rename(rule,pool[j])) for j in selected)
    return out
def make(w,Q,diverse):
    import compact
    from build import Kernel
    records=prepare(w.d,library(w.d),diverse)
    try:
        compact.oracle=Kernel()
        return Compact(w,records,Q,False)
    finally:compact.oracle=oracle
def main():
    tags=['validation','test','cross']
    data={t:read(P/'all.json') if t=='cross' else read(HERE/(t+'.json')) for t in tags}
    pred={t:np.load(HERE/(t+'-compact.npz')) for t in tags}
    results=defaultdict(list);timebook=Counter()
    for d in (3,4,5):
        w=Fast(d);Q=grids(d)[2];panel=table(w.rules,Q)
        banks={}
        for name,val in [('diverse',True),('sampled',False)]:
            start=time.perf_counter();b=make(w,Q,val)
            print(d,name,len(b.items),nbytes(b),time.perf_counter()-start,flush=True)
            banks[name]=b
        start=time.perf_counter();banks['wide-nearest'],_=build(w,Q)
        print(d,'full',len(banks['wide-nearest'].items),nbytes(banks['wide-nearest']),time.perf_counter()-start,flush=True)
        for tag in tags:
            for i,(owner,_,_,k,e) in enumerate(data[tag]):
                if d!=k:continue
                out={'empty':pred[tag]['empty'][i]}
                names=list(banks)
                for name in names[i%3:]+names[:i%3]:
                    b=banks[name];start=time.perf_counter()
                    p,ep=b.predict(w,e,panel,Q)
                    timebook[name]+=time.perf_counter()-start
                    out[name]=p
                np.testing.assert_array_equal(out['wide-nearest'],pred[tag]['wide-nearest'][i])
                truth=oracle(e,Q)
                res={name:float(((p-truth)**2).mean()) for name,p in out.items()}
                results[tag].append([i,d,owner.lower().split('/')[0],res])
    (B/'portfolio.json').write_text(json.dumps(results))
    print('ms per task',{name:1000*t/sum(map(len,results.values())) for name,t in timebook.items()})
    for tag,rec in results.items():
        stats={}
        owners=np.array([r[2] for r in rec])
        for name in ['empty','wide-nearest','sampled','diverse']:
            err=np.array([r[-1][name] for r in rec])
            stats[name]=np.array([err[owners==o].mean() for o in np.unique(owners)])
            print(tag,name,stats[name].mean(),err.mean())
        for name in ('empty','wide-nearest','sampled'):
            dif=stats['diverse']-stats[name]
            print('diverse minus',name,np.quantile(np.random.default_rng(523).choice(dif,(5000,len(dif))).mean(1),[.025,.975]))
        print('retained',np.mean(stats['empty']-stats['diverse'])/np.mean(stats['empty']-stats['wide-nearest']))
if __name__=='__main__':
    with threadpool_limits(limits=1):main()
