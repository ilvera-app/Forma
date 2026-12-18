from compact import *
from judge import check
from collections import defaultdict
def measure(tag,methods):
    data=read(P/'all.json') if tag=='cross' else read(HERE/(tag+'.json'))
    results={k:np.full((len(data),256),np.nan) for k in methods}
    spent=Counter();build=Counter();selection=Counter()
    traces={};sizes=Counter()
    for d in range(2,6):
        group=[(i,r) for i,r in enumerate(data) if r[3]==d]
        start=time.perf_counter()
        w=Fast(d);Q=grids(d)[2];panel=table(w.rules,Q)
        build['base']+=time.perf_counter()-start
        banks={}
        for name in ['plain','aligned','matched','wide','original']:
            if not any(k.startswith(name) for k in methods):continue
            entries=source(d)
            if name=='matched':
                opts=[(pkg,e) for pkg,_,_,k,e in read(P/'all.json') if k==d]
                rng=np.random.default_rng(952)
                entries=[opts[j] for j in rng.permutation(len(opts))[:len(entries)]]
            if name in ('wide','original'):
                entries=[('old',e) for e in library(d)]
            start=time.perf_counter()
            bank=Compact(w,entries,Q,name not in ('plain','original'))
            banks[name]=bank
            build[name]+=time.perf_counter()-start;sizes[name]+=nbytes(bank)
        for i,(pkg,_,_,_,e) in group:
            trace={}
            for name in methods:
                start=time.perf_counter()
                if name=='empty':
                    ep=run(w,e);a=project(w,ep,Q,panel)[1];idx=[]
                else:
                    family,mode=name.split('-')
                    b=banks[family]
                    before=b.elapsed
                    exclude=pkg if tag=='cross' else ''
                    a,ep=b.predict(w,e,panel,Q,exclude,mode)
                    idx=b.last.tolist()
                    assert exclude not in b.owner[b.last]
                    selection[name]+=b.elapsed-before
                spent[name]+=time.perf_counter()-start
                trace[name]=[ep,idx];results[name][i]=a
                assert ep['I'][:16]==trace['empty'][0]['I'][:16]
            traces[i]=trace
        print(tag,d,len(group),flush=True)
    assert all(np.isfinite(v).all() for v in results.values())
    np.savez(HERE/(tag+'-compact.npz'),**results)
    (HERE/(tag+'-compact.json')).write_text(json.dumps(traces))
    print('prediction hash',digest(HERE/(tag+'-compact.npz')))
    print('build',dict(build),'array bytes',dict(sizes),'run',dict(spent),'selection+attach',dict(selection))
    targets=np.empty((len(data),256))
    for d in range(2,6):
        Q=grids(d)[2]
        for i,(_,_,_,k,e) in enumerate(data):
            if k==d:targets[i]=oracle(e,Q)
    owner=np.array([r[0].lower().split('/')[0] for r in data])
    groups=np.unique(owner)
    losses={}
    for name,p in results.items():
        errors=((p-targets)**2).mean(1)
        losses[name]=np.array([errors[owner==g].mean() for g in groups])
        print(name,'owner',round(losses[name].mean(),6),'task',round(errors.mean(),6),'wrong',round(((p>.5)!=targets).mean(),6),'perfect',sum(((p>.5)==targets).all(1)))
    indices=np.random.default_rng(81).integers(len(groups),size=(10000,len(groups)))
    for name,z in losses.items():
        diff=losses['aligned-nearest']-z
        print('aligned minus',name,round(diff.mean(),6),np.quantile(diff[indices].mean(1),[.025,.975]),'wins',int(sum(diff<0)),'losses',int(sum(diff>0)))
    for name in ('empty','original-nearest','wide-random','aligned-nearest'):
        diff=losses['wide-nearest']-losses[name]
        print('wide minus',name,round(diff.mean(),6),np.quantile(diff[indices].mean(1),[.025,.975]),'wins',int(sum(diff<0)),'losses',int(sum(diff>0)))
    if tag!='cross':
        for name in ('empty','aligned-nearest','wide-nearest'):
            start=time.perf_counter()
            stats=Counter(check(r[3],r[4],traces[i][name][0]['rule'])[0] for i,r in enumerate(data) if traces[i][name][0]['accept'])
            print('audit',name,stats,'seconds',round(time.perf_counter()-start,3))
if __name__=='__main__':
    methods=['empty','plain-all','plain-nearest','aligned-nearest','aligned-random','matched-nearest','wide-nearest','original-nearest','wide-random']
    with threadpool_limits(limits=1):
        for tag in sys.argv[1:]:
            measure(tag,methods)

