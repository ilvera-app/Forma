"""Compare models on one held-out development project in each direction."""
import os
for k in ('MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
from worlds import *
from scoring import *
import psutil
from collections import defaultdict

MODES={'full':('full',1.,'positive'),'stiff':('full',5.,'positive'),'loose':('full',.3,'positive'),
       'root':('full',3.,'root'),'row':('row',1.,'positive'),'prior':('prior',1.,'positive'),
       'sensitivity':('fidelity',1.,'positive'),'fixed':('fixed',1.,'positive')}
def method():
    return dict(files={v:sha(HERE/v) for v in ['basis.py','checks.py','rivals.py','scoring.py','scoring-check.json','checks.json',
                 'worlds.py','isolate.py','development.py','algebra.md','protocol.md','catalog.py','retrieve.py','inventory.json']},
         train={g:sha(HERE/('observations-'+g+'.json'))for g in DEV})
def cache(groups):
    assert set(groups)<=set(DEV)
    return [(Basis(at(s,k)),grade(s,k))for s,k in keys(groups)]
def build(group):
    assert group in DEV
    t=time.perf_counter()
    reports={}
    train=cache([group])
    models={}
    for tag,(mode,ridge,weight)in MODES.items():
        path=RAW/(group+'-model-'+tag+'.json')
        if not path.exists():
            st=time.perf_counter();cpu=time.process_time()
            rec=fit(train,mode,ridge,weight)
            timing=dict(seconds=time.perf_counter()-st,cpu=time.process_time()-cpu)
            put(path,dict(model=rec,time=timing,method=method()))
            print(group,tag,rec.get('loss'),rec['steps'],round(timing['seconds'],2),flush=True)
        a=load(path)
        assert a['method']==method()
        models[tag]=a['model'];reports[tag]=a['time']
    learned_models=[]
    for label,flag in [('independent',False),('after',True)]:
        st=time.perf_counter()
        tree=learned(train,flag)
        learned_models.append(tree)
        reports[label]=dict(seconds=time.perf_counter()-st)
    print('fit',group,round(time.perf_counter()-t,2),flush=True)
    return models,learned_models,reports

def predict(b,models,classifier):
    schedules=priors(b,MAX)
    for name,p in models.items():
        schedules[name]=Law(b,p['weights'],p['kind']).select(MAX)
    a=classifier.predict_proba(data(b))[:,1]
    schedules['tree']=order(a,MAX)
    prefix=observation(b)
    assert prefix==schedules['additional'][:len(prefix)]
    return dict(actions=schedules,prefix=prefix)

def locate(b,models,trees,seen):
    scores=conditional(b,seen)
    for name,p in models.items():
        local=Law(b,p['weights'],p['kind'])
        w,outside=local.posterior(seen)
        scores[name]=local.predict(w)
        if name=='full':scores['prior_only']=local.predict(local.posterior([])[0])
    scores['tree']=trees[0].predict_proba(data(b))[:,1]
    scores['reactive']=trees[1].predict_proba(data(b,seen))[:,1]
    return scores

def totals(results):
    result={}
    for sub in ('detection','location'):
        rows=[v[sub] for v in results.values()]
        avg={}
        axis='score'if sub=='detection'else 'ap'
        for name in rows[0]:
            stats=np.array([v[name][axis]for v in rows])
            measured=np.array([v['remaining']>0 for v in results.values()])
            partial=np.array([v['known']>0 and v['remaining']>0 for v in results.values()])
            avg[name]=dict(all=float(stats.mean()),available=float(stats[measured].mean())if measured.any()else None,
                            linked=float(stats[partial].mean())if partial.any()else None)
        result[sub]=avg
    return result
def validate(source):
    target=next(g for g in DEV if g!=source)
    models,trees,cost=build(source)
    rows={}
    st=time.perf_counter()
    for i,(g,key) in enumerate(keys([target])):
        b=Basis(at(g,key))
        actions=predict(b,models,trees[0])
        idx=actions['prefix']
        y=grade(g,key)
        read=[(i,int(y[i]))for i in idx]
        risk=locate(b,models,trees,read)
        first={k:early(v,y)for k,v in actions['actions'].items()}
        first['random_exact']=random_exact(y)
        outcome={k:effects(p,y,idx)for k,p in risk.items()}
        hit=int(y[idx].sum());left=int(y.sum())-hit
        rows[key]=dict(detection=first,location=outcome,known=hit,remaining=left,
                       available=len(y),n_artificial=b.d,types=b.m)
        if i%20==0:print(target,i,round(time.perf_counter()-st,2),flush=True)
    save=RAW/('trial-'+source+'.json')
    put(save,rows)
    summary=totals(rows)
    for name,group in summary.items():
        print(target,name,{k:round(p['all'],4)for k,p in group.items()},flush=True)
    result=dict(source=source,target=target,method=method(),reports=cost,learned=models,summary=summary,
                analysis=sha(save),peak_mib=psutil.Process().memory_info().peak_wset/2**20)
    dest=HERE/('trial-'+source+'.json')
    if dest.exists():
        prev=load(dest)
        assert all(prev[k]==result[k]for k in ['source','target','method','learned','summary','analysis'])
    else:put(dest,result)

if __name__=='__main__':
    assert __debug__ and sys.argv[1:]and set(sys.argv[1:])<=set(DEV)
    for group in sys.argv[1:]:validate(group)
