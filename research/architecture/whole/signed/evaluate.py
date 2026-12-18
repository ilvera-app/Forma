"""Independent grading of participant and operation sets. No SQL execution."""
from forecast import *
from labels import get,OPS,targets,examples
from resampling import comparisons

def totals(y,p,n):
    mask=y>=0
    return dict(correct=int((y==p).sum()),available=int(mask.sum()),n=n,positive=int((y==1).sum()),
                missed=int(((y==1)&(p==0)).sum()),extra=int(((y==0)&(p==1)).sum()))

def risk(prob,bits):
    valid=(bits>=0)
    scores={}
    for t in (0.,.05,.1,.2,.3,.4,.5,.75,.9,.95,.99,.999):
        commit=prob>=t
        scores[str(t)]=dict(exposed=int(commit.sum()),incorrect=int((commit&(bits!=1)).sum()),withheld=int((~commit).sum()))
    return dict(brier=float(((prob[valid]-bits[valid])**2).mean()),average=float(prob.mean()),thresholds=scores)
def negative(prob,bit):
    rows={}
    for low,high in [(0.,1.),(.0001,.9999),(.001,.999),(.01,.99),(.05,.95),(.1,.9),(.25,.75),(.5,.5)]:
        plus=prob>=high
        minus=(prob<=low)&~plus
        rows[str(low)]=dict(positive=int(plus.sum()),negative=int(minus.sum()),unknown=int((~(plus|minus)).sum()),
                            missed=int((minus&(bit==1)).sum()),extra=int((plus&(bit==0)).sum()))
    return rows

def grade_one(records,labels,subsets,width):
    ok=np.array([v is not None for v in labels])
    actual=np.array([v['ops']if v is not None else [-1]*len(OPS)for v in labels])
    op=np.array([z['ops']for z in records])
    assert op.shape==actual.shape and np.isin(op,[0,1]).all()
    assert all(v['tables'] and v['tables']==sorted(set(v['tables'])) and 0<=min(v['tables'])<=max(v['tables'])<w for v,w in zip(records,width))
    roles=np.all(op==actual,axis=1)&ok
    chosen=np.array([a is not None and r['tables']==a['tables']for r,a in zip(records,labels)])
    exact=chosen&roles
    aux=dict(operations={k:totals(actual[:,i],op[:,i],len(op)) for i,k in enumerate(OPS)})
    if 'p'in records[0]:
        p=np.array([v['p']for v in records])
        aux['confidence']=risk(p,np.where(ok,exact,-1))
    if records[0]['exclusion']is not None:
        p=np.array([v['exclusion']for v in records])
        aux['polarity']=negative(p,actual[:,-1])
        aux['exclusion_brier']=float(((p[ok]-actual[ok,-1])**2).mean())
    if 'reordered'in records[0]:
        same=np.array([v['tables']==v['reordered']['tables'] and v['ops']==v['reordered']['ops']for v in records])
        after=np.array([a is not None and a['tables']==v['reordered']['tables'] and a['ops']==v['reordered']['ops'] for v,a in zip(records,labels)])
        aux['permutation']=dict(different=int((~same).sum()),correct=int(after.sum()),lost=int((exact&~after).sum()))
    sub={}
    for key,ids in subsets.items():
        truth=actual[ids,-1]
        forecast=op[ids,-1]
        sub[key]=dict(n=int(ids.sum()),supported=int(ok[ids].sum()),complete=int(exact[ids].sum()),roles=int(roles[ids].sum()),
                      participants=int(chosen[ids].sum()),exclusions=totals(truth,forecast,int(ids.sum())))
    return dict(subsets=sub,**aux),np.stack([exact,chosen,roles,op[:,-1]==actual[:,-1]],axis=1).astype('i')

def grade(split,stage,configs,seals,main='all-joint'):
    assert __debug__
    if split=='test':
        from score import ensure_predictions
        ensure_predictions()
    check(split,stage,configs,seals)
    examples()
    if split=='test':
        labels,errors=targets('test')
    else:
        labels=get('dev')
        errors=load(D/'references.json')['dev']['unavailable']
    questions,catalogs=inputs(split)
    db=np.array([v['catalog']for v in questions])
    w=np.array([len(catalogs[key]['tables'])for key in db])
    patterns=Counter(tuple(t['ops'])for t in get('fit')if t is not None)
    held=np.array([t is not None and tuple(t['ops'])not in patterns for t in labels])
    exclusion=np.array([t is not None and t['ops'][-1]==1 for t in labels])
    several=np.array([t is not None and len(t['tables'])>=2 for t in labels])
    size=np.array([sum(t['ops']) if t else -1 for t in labels])
    train,_=inputs('fit')
    familiar={norm(r['request'])for r in train}
    seen=np.array([norm(r['request'])in familiar for r in questions])
    sub=dict(all=np.ones(len(w),bool),exclusions=exclusion,several=several,many=size>=2,complex=size>=5,
             novel_roles=held,up_to_three=w<=3,middle=(w>=4)&(w<=7),wide=w>=8,new_prompt=~seen)
    results,raw,clock={},{},{}
    for key in seals:
        pred=load(saved(split,stage,key))
        m,r=grade_one(pred['records'],labels,sub,w)
        results[key]=m
        raw[key]=r
        clock[key]=pred['time']
        n=m['subsets']['all']
        if stage=='trial'or key.startswith('all-'):print(key,n['complete'],n['participants'],n['roles'],n['exclusions']['missed'],n['exclusions']['extra'],flush=True)
    strongest=max((k for k in seals if k!=main),key=lambda k:int(raw[k][:,0].sum()))
    primary=raw[main]
    axes=('complete','sources','operations','exclusion')
    diffs={k:primary-r for k,r in raw.items()if k!=main}
    gaps={k+'/'+axis:v[:,j] for k,v in diffs.items() for j,axis in enumerate(axes)}
    tested=comparisons(gaps,db)
    variation=counts_db(db,primary)
    winner=results[main]['subsets']['all']
    excludes=winner['exclusions']
    rivals=['nearest','lexical','linear',*[k for k in configs if k.startswith('all-')and k!=main]]
    passes=dict(sufficient=winner['complete']*10>=len(w)*9,no_missed_exclusions=excludes['missed']==0,
                measured=winner['supported']==len(w),above_controls=all(tested[k+'/complete']['lo']>0. for k in rivals))
    return dict(split=split,stage=stage,n=len(w),primary=main,no_exclusion_accuracy=float(np.mean(~exclusion))if not errors else None,
           errors=errors,subgroups={k:int(t.sum())for k,t in sub.items()},models=results,timing=clock,
           database_counts=variation,strongest_other=strongest,checks=passes,release='hold'if not all(passes.values())else 'scope review only',
           intervals=tested,verification=seals,source=sha(D/'evaluate.py'),resampling=sha(D.parent/'resampling.py'),
           authority=0)
def counts_db(groups,values):
    return [dict(size=int((groups==name).sum()),complete=int(values[groups==name,0].sum()),score=float(values[groups==name,0].mean()))
            for name in sorted(set(groups))]
if __name__=='__main__':
    assert __debug__ and sys.argv[1:] in (['trial'],['all'])
    stage=sys.argv[1]
    seals=load(D/('dev-'+stage+'.json'))
    data=grade('dev',stage,seals['models'],seals['predictions'],'all-joint'if stage=='all'else 'joint-239-88-24-8')
    put(D/('assessment-'+stage+'.json'),data)
