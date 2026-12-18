"""Post-forecast comparison of exact interpretation and subsequent sensitivity decisions."""
import sys
from pathlib import Path
from collections import Counter
import numpy as np
from transfer import *
from records import grades,signature
from impact import compare
from witness import Physical
from partition import plain,fingerprint,norm
sys.path.append(str(D.parent))
from resampling import comparisons

def family(t):
    return fingerprint(sorted(plain(v)for v in t['header']))

def truth(d):
    if d.split=='test':
        from sealed import check_all
        check_all()
    labels=grades(d.split)
    current=Shared(d.split)
    assert all(x['id']==y['id']for x,y in zip(current.questions,labels,strict=True))
    programs=[r['target']for r in labels]
    gold=current.compute(programs)
    # Independent execution across *all* supported columns, not just those the label mentions.
    checked=Counter()
    with Physical()as physical:
        for i,k in enumerate(gold):
            if k is None:
                checked['unavailable']+=1
                continue
            t=current.tables[current.questions[i]['table']]
            assert Interventions(t).detached(programs[i],physical)==k
            checked['verified']+=1
            checked['changed_tables']+=len(t['types'])
    train,tab=unlabelled('train')
    prefix=np.random.default_rng(69288).permutation(len(train))[:len(train)//8]
    known={family(tab[train[i]['table']])for i in prefix}
    schema={k:family(t)for k,t in current.tables.items()}
    keys=np.array([v['table']for v in current.questions])
    names=np.array([schema[k]for k in keys])
    # The prefix was defined independently of the test set. Re-read all subset identities.
    # Only the 17,984 referenced training tables were observations. The supplied
    # catalog has another 601 tables. Counting those changes 17 development flags.
    distinct={family(tab[k])for k in {r['table']for r in train}}
    prompts={norm(r['request'])for r in train}
    assert all((name in distinct)==row['prior'][3] for name,row in zip(names,labels,strict=True))
    assert all((norm(q['request'])in prompts)==r['prior'][4]for q,r in zip(current.questions,labels))
    old=np.array([v in known for v in names])
    many=np.array([len(t['conds'])>=2 for t in programs])
    cold=np.array([not v['prior'][3]for v in labels])
    new=np.array([not any(v['prior'])for v in labels])
    return dict(target=programs,signatures=[signature(p)for p in programs],effects=gold,
                widths=[len(current.tables[k]['types'])for k in keys],cluster=keys,schema=names,
                subsets=dict(all=np.ones(d.n,bool),familiar=old,unfamiliar=~old,novel=cold,distinct=new,
                   many=many,novel_many=cold&many,one=~many,empty=np.array([v==0 for v in gold])),
                checked=checked)

def assess_one(d,config,key,context):
    pred=predictions(d,key,config)
    impacts=verify_meta(d.split,key,config)['effects']
    n=d.n
    a=np.zeros((n,2),dtype=np.int8)
    counts=Counter();ranks=[]
    for i,(p,ref,m,g,width)in enumerate(zip(pred,context['signatures'],impacts,context['effects'],context['widths'],strict=True)):
        sig=signature(p)
        a[i,0]=int(sig==ref)
        counts['projection']+=int(sig[0]==ref[0])
        counts['reduction']+=int(sig[1]==ref[1])
        counts['conditions']+=int(sig[2]==ref[2])
        counts['unsupported_target']+=int(g is None)
        counts['unsupported_prediction']+=int(m is None)
        if g is None or m is None:continue
        obs=compare(m,g,width)
        counts['evaluated']+=1
        for k in ('missed','extra','positive','negative'):counts[k]+=obs[k]
        a[i,1]=int(obs['exact'])
        if obs['ranking'] is not None:ranks.append(obs['ranking'])
    counts['rankable']=len(ranks)
    counts['ranking']=float(np.mean(ranks)) if ranks else None
    summary={}
    for s,mask in context['subsets'].items():
        summary[s]=dict(n=int(mask.sum()),exact=int(a[mask,0].sum()),effects=int(a[mask,1].sum()))
    return a,dict(counts=dict(counts),subsets=summary)

def evaluate(d,configs,signatures):
    verify_predictions(d.split,configs,signatures)
    context=truth(d)
    matrix={}
    reports={}
    for key,config in configs.items():
        matrix[key],reports[key]=assess_one(d,config,key,context)
    key=save_forecast(fdir(d.split)/'assessments.npz',matrix)
    return context,matrix,dict(models=reports,verified=context['checked'],signature=key)

DIMS=('interpretation','impact')
def delta(measures,selector,context,subset,group='cluster'):
    metrics={f'{name}/{axis}':diff[:,j] for name,diff in measures.items() for j,axis in enumerate(DIMS)}
    vals=comparisons(metrics,context[group],rows=context['subsets'][subset])
    return {name:{axis:vals[name+'/'+axis] for axis in DIMS}for name in selector}

def lesson_grade(matrix,context):
    by_arm={arm:np.stack([matrix[f'{arm}.{seed}']for seed in SEEDS])for arm in ARMS}
    means={k:v.mean(0) for k,v in by_arm.items()}
    differences={k:means['mentor']-v for k,v in means.items()if k!='mentor'}
    intervals={k:delta(differences,differences,context,k)for k in ('all','familiar','unfamiliar','novel','many','distinct')}
    sensitivity=delta(differences,differences,context,'novel','schema')
    dist={arm:{key:dict(n=int(mask.sum()),score=v[:,mask].mean(1).tolist(),mean=v[:,mask].mean((0,1)).tolist())
          for key,mask in context['subsets'].items()}for arm,v in by_arm.items()}
    controls=('chance','mixed','entropy','old','clock')
    seeds={}
    for k in (*controls,'parent','repeat'):
        v=(by_arm['mentor']-by_arm[k]).mean(1)
        seeds[k]=dict(difference=v.tolist(),both=int((v>0).all(1).sum()))
    checks={}
    for k in controls:
        for j in DIMS:
            checks[k+'-'+j+'-all']=intervals['all'][k][j]['lo']>0.
            for s in ('unfamiliar','novel'):
                checks[k+'-'+j+'-'+s]=intervals[s][k][j]['mean']>0.
        checks[k+'-majority']=seeds[k]['both']>len(SEEDS)//2
    checks['majority-parent']=seeds['parent']['both']>len(SEEDS)//2
    for j in DIMS:checks['retention-'+j]=intervals['familiar']['parent'][j]['mean']>=0.
    costs={}
    for arm in POLICIES:
        items=[]
        for seed in SEEDS:
            s=load(D/f'pupil-{seed}-{arm}.json')
            t=load(D/f'lesson-{seed}.json')
            extra=t['cpu'] if arm in ('mentor','mixed','entropy','repeat')else 0.
            items.append(dict(steps=s['steps'],seconds=s['cpu_seconds'],selection=extra,total=s['cpu_seconds']+extra,
                   goal=s['cpu_target'],overshoot=s['cpu_seconds']-s['cpu_target'] if arm=='clock'else None,
                   peak_mib=s['peak_mib'],wall_s=s['fit_wall']))
        costs[arm]=items
    return dict(axes=DIMS,seeds=SEEDS,results=dist,intervals=intervals,novel_by_schema=sensitivity,seed_checks=seeds,
            checks=checks,costs=costs,passed_local=all(checks.values()),
            disposition='eligible for independent review'if all(checks.values())else 'retain predecessor',applied=False)

def dev():
    cfg=practice()
    index=load(D/'dev-practice-forecasts.json')
    d=Data('dev')
    context,models,report=evaluate(d,cfg,index)
    trial=lesson_grade(models,context)
    for k,x in trial['results'].items():print(k,x['all']['mean'],flush=True)
    print(trial['disposition'],trial['seed_checks']['entropy'],flush=True)
    put(D/'practice-dev.json',dict(inputs=index,models=report,practice=trial,
        method=sha(D/'assessment.py'),intervals=sha(D.parent/'resampling.py'),decision='development only'))
if __name__=='__main__':
    assert __debug__ and sys.argv[1:]==['dev']
    dev()
