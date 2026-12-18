"""Sealed project forecasts. Do not select or refit parameters in this script."""
from pathlib import Path
import hashlib,sys,time,json,os
STARTED=time.perf_counter()
import model,identify,views
from views import D,RAW,DATA,VIEWS,load,put,sha
import numpy as np
import pickle,psutil
PANELS=('A','B')
SIMPLE=['random','historical','most_recent','recency','smoothed','change_count','conditional',
        'proximity','spelling','context','size','prior','minimal_mix','equal_mix']
REMOVALS=dict(attention=['drop_link','drop_history','drop_both'],
              investigate=['drop_link','drop_job','drop_both'])
COMPETING=['original_shared','original_no_rank','original_tree','original_time_tree',
           'original_pairs','original_inverse','relative','likelihood','anchored','global']
PROB=set(SIMPLE[:5]+['prior','minimal_mix','equal_mix'])
PROB.update(['original_'+p for p in model.PROBABILITIES])
PROB.update(['original_seed'+str(i) for i in range(len(model.SEEDS))])
FILES='source.py collect.py prepare.py views.py checks.py model.py evaluation.py develop.py rebuild.py transport.py anchored.py identify.py final.py source.json bundles.json census.json checks.json dev.json baselines.json raw/comparison.pkl raw/fitting.npz candidate-fit.json transport-fit.json anchor-models.json anchor-dev.json two-models.json two-dev.json protocol.md revision.md residual.md identification.md final.md'.split()
OUT=RAW/'forecasts'

def pins():
    groups=load(D/'bundles.json')
    base=load(D/'baselines.json')
    assert base==dict(artifact=sha(RAW/'comparison.pkl'),score=sha(D/'dev.json'),method=sha(D/'model.py'))
    projects=load(D/'census.json')
    assert sorted(projects)==sorted(sum(groups.values(),[])) and len(projects)==20
    saved={k:sha(D/k) for k in FILES}
    for p,r in projects.items():
        assert load(DATA/p/'source.json')==r
        for k,digest in r['data'].items():assert sha(DATA/p/k)==digest
        if p in groups['fit']+groups['dev']:
            saved['views/'+p]=sha(VIEWS/p/'view.json')
    return saved

def projects():
    groups=load(D/'bundles.json')
    return groups['A']+groups['B']

def certify():
    assert pins()==load(D/'lock.json')

def canonical_history(p,v):
    """Identical input classes share the same prefix. Do not award numerical noise."""
    o,r=(np.load(DATA/p/(k+'.npy'),allow_pickle=False)for k in ('offsets','rosters'))
    off=o[views.START:]
    max_change=0.
    n=0
    for i in range(0,len(off)-1,views.WIDTH):
        a,b=off[i],off[min(i+views.WIDTH,len(off)-1)]
        x=v[a-off[0]:b-off[0]]
        _,first,which=np.unique(r[a:b],return_index=True,return_inverse=True)
        canon=x[first[which]]
        err=np.abs(x-canon)
        n+=int((err>0).sum())
        max_change=max(max_change,float(err.max(initial=0)))
        assert max_change<1.e-5
        x[:]=canon
    return dict(max_difference=max_change,modified=n)

def make():
    certify()
    OUT.mkdir(exist_ok=True)
    with (RAW/'comparison.pkl').open('rb') as f:base=pickle.load(f) # our pinned local artifact only
    for p in projects():
        report=OUT/(p+'.json')
        if report.exists():
            assert snapshot(p)==load(report)['pins']
            continue
        t=time.perf_counter()
        views.build(p)
        t1=time.perf_counter()
        original=model.forecast(base,p)
        jitter=canonical_history(p,original['history'])
        t2=time.perf_counter()
        estimates=identify.final_small(p)
        t3=time.perf_counter()
        for k,v in original.items():
            if k in SIMPLE:assert np.array_equal(v,estimates[k])
            else:estimates['original_'+k]=v
        assert set(SIMPLE+COMPETING).issubset(estimates)
        path=OUT/(p+'.npz')
        if path.exists():
            with np.load(path,allow_pickle=False) as old:
                assert old.files==list(estimates)
                for k,v in estimates.items():assert np.array_equal(old[k],v)
        else:
            tmp=path.with_suffix('.partial')
            with tmp.open('wb') as f:np.savez(f,**estimates)
            tmp.replace(path)
        stats=dict(rows=len(estimates['two']),methods=len(estimates),window_seconds=t1-t,
                   original_seconds=t2-t1,small_seconds=t3-t2,history_correction=jitter,
                   process_peak_mib=psutil.Process().memory_info().peak_wset/2**20,pins=snapshot(p))
        put(report,stats)
        print('predicted',p,stats['rows'],stats['methods'],round(t3-t,3),'seconds',flush=True)
        del original,estimates
    put(D/'forecast.json',forecast_pins())

def snapshot(p):
    return dict(predictions=sha(OUT/(p+'.npz')),features=sha(VIEWS/p/'view.json'),lock=sha(D/'lock.json'))

def forecast_pins():
    reports={p:load(OUT/(p+'.json'))for p in projects()}
    for p,r in reports.items():assert r['pins']==snapshot(p)
    return reports

def decide(records):
    from evaluation import combined,compare
    groups=load(D/'bundles.json')
    def summarize(names):return combined({k:records[k]for k in names})
    panels={p:summarize(groups[p]) for p in PANELS}
    combined_all=combined(records)
    requirements={}
    for metric,count in [('attention','informative'),('investigate','pairs')]:
        arms=dict(simple=SIMPLE,removal=REMOVALS[metric],negative=['wrong'],specialists=COMPETING)
        contrasts={k:compare(records,'two',v,metric)for k,v in arms.items()}
        required=sorted(set(SIMPLE+REMOVALS[metric]+['wrong']))
        effects={p:(s['two'][metric]-max(s[k][metric]for k in required))if metric in s['two'] else None
                 for p,s in panels.items()}
        n=sum(t[count]for t in records.values())
        nprojects=contrasts['simple']['n']
        good_seeds=[i for i in range(len(model.SEEDS)) if metric in combined_all['two']
                     and combined_all['trial'+str(i)][metric]>max(combined_all[k][metric] for k in required)]
        ok=bool(n>=100 and nprojects>=6 and all(q!=None and q>0 for q in effects.values())
                     and len(good_seeds)>=2 and all(contrasts[k]['ci'][0]>0 for k in ('simple','removal','negative')))
        requirements[metric]=dict(meets=ok,comparisons=contrasts,by_panel=effects,n=n,winning_seeds=good_seeds)
    return dict(per_project=records,summary=combined_all,panels=panels,criteria=requirements,
                accepted=all(q['meets'] for q in requirements.values()),release=False)

def assess():
    certify()
    assert forecast_pins()==load(D/'forecast.json')
    from evaluation import grade
    records={}
    for p in projects():
        with np.load(OUT/(p+'.npz'),allow_pickle=False) as f:
            a={k:f[k] for k in f.files}
        is_probability=PROB|{k for k in a if k not in SIMPLE and not k.startswith('original_')}
        rec,details=grade(p,a,is_probability,True)
        for k in ['drop_both','original_history','original_time_tree','smoothed']:
            assert rec['methods'][k].get('pair_ties',1.)==1.,(p,k,rec['methods'][k])
        put(OUT/(p+'-scores.json'),details)
        records[p]=rec
        print(p,rec['jobs'],rec['informative'],rec['pairs'],flush=True)
        del a,details
    result=decide(records)
    put(D/'results.json',result)
    for k in ['two','equal_mix','size','smoothed','original_shared','original_inverse','original_tree','wrong']:
        print(k,{m:round(v,5) for m,v in result['summary'][k].items()if m in ('attention','hit','reads','investigate','brier')})
    print('accepted',result['accepted'])
if __name__=='__main__':
    assert __debug__
    mode=sys.argv[1]
    if mode=='freeze':
        assert not any((VIEWS/p/'view.json').exists()for p in projects())
        body=pins()
        with (D/'lock.json').open('x')as f:json.dump(body,f,indent=2)
        print('locked',len(body),sha(D/'lock.json'))
    elif mode=='predict':make()
    elif mode=='grade':assess()
    else:raise ValueError(mode)
