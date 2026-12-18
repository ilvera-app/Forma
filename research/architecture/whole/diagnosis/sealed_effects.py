"""Stage order, partial observation, remaining forecasts and only then evaluation."""
from development import *
from limits import outside,artificial
from resampling import comparisons
from functools import lru_cache
import sklearn,scipy,platform

CODES={'catalog.py','retrieve.py','isolate.py','worlds.py','basis.py','checks.py','rivals.py','scoring.py','limits.py',
       'development.py','sealed_effects.py','../resampling.py','../witnesses.py','final.md','algebra.md','protocol.md',
       'checks.json','scoring-check.json','limits-check.json','inventory.json','trial-Chart.json','trial-Lang.json'}
HOME=RAW/'frozen'
HOME.mkdir(exist_ok=True)
def write(path,a):
    # Times are recorded once. Content changes are not allowed on replay.
    if path.exists():
        if load(path)!=a:raise ValueError('a different decision exists')
    else:
        tmp=path.with_suffix('.partial')
        tmp.write_text(json.dumps(a,allow_nan=False,sort_keys=True,separators=(',',':'),ensure_ascii=True),encoding='ascii')
        tmp.replace(path)
def sources():
    return dict(method=method(),environment=dict(python=platform.python_version(),sklearn=sklearn.__version__,
                scipy=scipy.__version__,numpy=np.__version__),files={p:sha(HERE/p)for p in sorted(CODES)},
                sources={g:sha(HERE/('observations-'+g+'.json'))for g in DEV+TEST})
def tree_key(tree):
    check=hashlib.sha256()
    def absorb(value):check.update(np.ascontiguousarray(value).tobytes())
    for col in tree._bin_mapper.bin_thresholds_:absorb(col)
    absorb(tree._baseline_prediction)
    for it in tree._predictors:
        for unit in it:
            for field in unit.nodes.dtype.names:absorb(unit.nodes[field])
            absorb(unit.binned_left_cat_bitsets)
            absorb(unit.raw_left_cat_bitsets)
    return check.hexdigest()
def trees(train):
    return [learned(train,False),learned(train,True)]
def stage():
    x=load(HERE/'decision-lock.json')
    assert x['inputs']==sources()
    return x
def freeze():
    if (HERE/'decision-lock.json').exists():
        stage()
        print('checked freeze',flush=True)
        return
    assert len(keys(TEST))==263 and len(keys(DEV))==90
    assert load(HERE/'checks.json')['source']==sha(HERE/'basis.py')
    assert load(HERE/'scoring-check.json')['controls']==sha(HERE/'rivals.py')
    assert load(HERE/'limits-check.json')['implementation']==sha(HERE.parent/'witnesses.py')
    assert all(load(HERE/f'trial-{s}.json')['method']==method()for s in DEV)
    data=sources()
    train=cache(DEV)
    costs={}
    models={}
    for k,arg in MODES.items():
        dest=HOME/('trained-'+k+'.json')
        if not dest.exists():
            t=time.perf_counter();cpu=time.process_time()
            out=fit(train,*arg)
            budget=dict(seconds=time.perf_counter()-t,cpu=time.process_time()-cpu)
            write(dest,dict(model=out,source=data,cost=budget))
            print(k,out['steps'],round(budget['seconds'],2),flush=True)
        info=load(dest)
        assert info['source']==data
        costs[k]=info['cost']
        models[k]=info['model']
    t=time.perf_counter();cpu=time.process_time()
    stamps=[tree_key(v) for v in trees(train)]
    costs['trees']=dict(seconds=time.perf_counter()-t,cpu=time.process_time()-cpu)
    write(HERE/'decision-lock.json',dict(inputs=data,models=models,learning=costs,trees=stamps,
                peak_mib=psutil.Process().memory_info().peak_wset/2**20))
    print('frozen',sha(HERE/'decision-lock.json'),flush=True)
def fitted(lock):
    v=trees(cache(DEV))
    assert [tree_key(t)for t in v]==lock['trees']
    return v
def plans():
    lock=stage()
    tree=fitted(lock)[0]
    security=sha(HERE/'decision-lock.json')
    sig={}
    for j,(g,v)in enumerate(keys(TEST)):
        path=HOME/(v+'-blind.json')
        if not path.exists():
            start=time.perf_counter()
            b=Basis(at(g,v))
            start1=time.perf_counter()
            actions=predict(b,lock['models'],tree)
            start2=time.perf_counter()
            test=artificial(b,actions['actions'])
            finish=time.perf_counter()
            calls=dict(prepare=start1-start,first=start2-start1,challenge=finish-start2)
            payload=dict(name=v,choices=actions,calibration=test,world=b.summary(),lock=security,
                  seconds=calls,peak_mib=psutil.Process().memory_info().peak_wset/2**20)
            write(path,payload)
            if j%15==0:print('blind planning',j,v,round(finish-start,2),flush=True)
        assert load(path)['lock']==security
        sig[v]=sha(path)
    write(HERE/'initial-forecasts.json',dict(versions=sig,source=security))
def check_initial():
    lock=stage()
    record=load(HERE/'initial-forecasts.json')
    assert record['source']==sha(HERE/'decision-lock.json')
    assert record['versions']=={v:sha(HOME/(v+'-blind.json'))for g,v in keys(TEST)}
    return lock
def read_first(g,v,indexes):
    member=manifest(g)[v]
    path=RAW/'reserved'/(v+'.npy')
    assert sha(path)==member['reference']
    assert len(set(indexes))==len(indexes)==min(8,member['rows']-1)
    assert indexes==load(HOME/(v+'-blind.json'))['choices']['prefix']
    data=np.load(path,mmap_mode='r',allow_pickle=False)
    return [(i,int(data[i]))for i in indexes]

def observe():
    lock=check_initial()
    tree=fitted(lock)
    dig=sha(HERE/'initial-forecasts.json')
    seals={}
    for j,(g,v)in enumerate(keys(TEST)):
        path=HOME/(v+'-remaining.json')
        file=HOME/(v+'-remaining.npz')
        if not path.exists():
            t=time.perf_counter()
            b=Basis(at(g,v))
            proposal=load(HOME/(v+'-blind.json'))['choices']
            assert proposal['prefix']==observation(b)
            seen=read_first(g,v,proposal['prefix'])
            t1=time.perf_counter()
            predictions=locate(b,lock['models'],tree,seen)
            assert all(len(x)==b.n and np.isfinite(x).all()for x in predictions.values())
            t2=time.perf_counter()
            tmp=file.with_suffix('.partial')
            with tmp.open('wb')as f:np.savez(f,**predictions)
            tmp.replace(file)
            write(path,dict(seal=dig,measurements=seen,rest=sha(file),clock=dict(inputs=t1-t,conditional=t2-t1),
                 peak_mib=psutil.Process().memory_info().peak_wset/2**20))
            if j%30==0:print('conditional predictions',j,v,flush=True)
        rec=load(path)
        assert rec['seal']==dig and rec['rest']==sha(file)
        seals[v]=sha(path)
    write(HERE/'conditional-forecasts.json',dict(records=seals,source=dig))
@lru_cache(1)
def require_forecasts():
    check_initial()
    seal=load(HERE/'conditional-forecasts.json')
    assert seal['source']==sha(HERE/'initial-forecasts.json')
    assert set(seal['records'])=={v for _,v in keys(TEST)}
    for v,h in seal['records'].items():
        fp=HOME/(v+'-remaining.json')
        record=load(fp)
        assert h==sha(fp)and record['seal']==seal['source']
        assert record['rest']==sha(HOME/(v+'-remaining.npz'))
    return True

def rank(items,groups,task):
    metric='score'if task=='detection'else 'ap'
    scores={k:np.array([v[task][k][metric]for v in items])for k in items[0][task]}
    data={k:scores['full']-v for k,v in scores.items() if k!='full'}
    first=comparisons(data,groups)
    second=comparisons(data,np.arange(len(items)))
    avg={k:float(v.mean())for k,v in scores.items()}
    subgroup={g:{k:float(v[groups==g].mean())for k,v in scores.items()}for g in TEST}
    top=max(data,key=lambda k:avg[k])
    no_decline=all(x['full']+1.e-13>=max(x.values())for x in subgroup.values())
    stats=dict(advantage=all(v['lo']>0 for v in first.values()),consistent=no_decline)
    result=dict(by_project=first,by_version=second,overall=avg,individual=subgroup,strongest_other=top,checks=stats)
    if task=='detection':
        result['budgets']=KNOTS
        result['success_at']={k:np.mean([v[task][k]['at']for v in items],axis=0).tolist()for k in scores}
    return result

def judge():
    if not require_forecasts():raise ValueError('no lock')
    rows={};groups=[];history=Counter();clock=defaultdict(list);cal=defaultdict(Counter)
    peak=0.;structure=Counter()
    for j,(g,v) in enumerate(keys(TEST)):
        first=load(HOME/(v+'-blind.json'))
        remaining=load(HOME/(v+'-remaining.json'))
        actions=first['choices']['actions'];prefix=first['choices']['prefix']
        b=Basis(at(g,v));y=grade(g,v)
        assert [[i,int(y[i])]for i in prefix]==remaining['measurements']
        observed=int(y[prefix].sum());left=int(y.sum())-observed
        opening={k:early(a,y)for k,a in actions.items()}
        opening['random_exact']=random_exact(y)
        with np.load(HOME/(v+'-remaining.npz'),allow_pickle=False)as f:
            after={k:effects(f[k],y,prefix)for k in f.files}
        groups.append(g)
        rows[v]=dict(detection=opening,location=after,known=observed,remaining=left,available=b.n,group=g)
        history.update(outside(b,y,prefix))
        history.update(triggering=int(y.sum()),catalog_exposure=int(y[b.active==0].sum()),no_failure=int(y.sum()==0),
              known=int(observed>0),remaining_positive=int(left>0),both=int(left>0 and observed>0))
        for k,r in first['calibration'].items():cal[k].update(r)
        for k,time_s in {**first['seconds'],**remaining['clock']}.items():clock[k].append(time_s)
        peak=max(peak,first['peak_mib'],remaining['peak_mib'])
        structure.update(first['world'])
        if j%60==0:print('grading',j,v,flush=True)
    stats={k:rank(list(rows.values()),np.asarray(groups),k)for k in ('detection','location')}
    check=all(all(t['checks'].values())for t in stats.values()) and all(z['incorrect']==0 for z in cal.values())
    cost={k:dict(sum=sum(v),p50_p95=np.percentile(v,[50,95]).tolist())for k,v in clock.items()}
    write(HOME/'graded.json',rows)
    result=dict(evaluation=stats,scope=history,finite=cal,held=sha(HERE/'conditional-forecasts.json'),
                detail=sha(HOME/'graded.json'),summary=totals(rows),worlds=structure,
                cost=cost,peak_mib=peak,verified_claims_outside=0,promoted=False,
                status='qualified for further research' if check else 'reject shared advantage')
    write(HERE/'results.json',result)
    for k,x in stats.items():print(k,x['strongest_other'],x['overall']['full'],x['overall'][x['strongest_other']],x['checks'])
    print(result['status'],dict(history),flush=True)
def dry():
    # Development inputs only. Test repeated tree fingerprints and the complete ungraded plan before locking.
    train=cache(['Chart'])
    models=load(HERE/'trial-Chart.json')['learned']
    net=trees(train)
    assert [tree_key(v)for v in net]==[tree_key(v)for v in trees(train)]
    for b,y in train[:2]:
        selected=predict(b,models,net[0])
        c=artificial(b,selected['actions'])
        assert all(not z['incorrect']for z in c.values())
        r=locate(b,models,net,readings(b,y))
        print(b.summary(),outside(b,y,observation(b)),len(r),flush=True)
if __name__=='__main__':
    assert __debug__ and sys.argv[1:]
    for mode in sys.argv[1:]:
        dict(dry=dry,freeze=freeze,plan=plans,observe=observe,verify=require_forecasts,judge=judge)[mode]()
