"""Independent check of blinded rankings and the price of changing the second selection."""
from chapter_views import *
from resampling import comparisons
def one(data,lock,name):
    src=F/(name+'.npz')
    assert sha(src)==lock['source']
    with np.load(src)as z:
        ids=z['ids']
        decisions=z['chosen']
        pred={k:z[k]for k in z.files if k not in ('ids','chosen')}
    truth=data[-2]
    all_scores=truth.sum(2).reshape(-1,6)[ids-704]
    assert all_scores.min()>=3 and all_scores.max()<=15
    groups=np.arange(len(ids))
    a,b=np.triu_indices(ids.shape[1],1)
    rates={};totals={}
    for j,key in enumerate(AXES):
        gold=np.sign(all_scores[:,a,j]-all_scores[:,b,j])
        mask=gold!=0
        actual=np.broadcast_to(groups[:,None],mask.shape)
        estimates={k:np.sign(np.round(v[:,a,j]-v[:,b,j],10))for k,v in pred.items()}
        scores={k:(.5*(1+gold*estimate))[mask]for k,estimate in estimates.items()}
        rates[key]=comparisons({**scores,**{'vs_'+k:scores['combined']-v for k,v in scores.items() if k!='combined'}},actual[mask])
        totals[key]=dict(true_ties=int((~mask).sum()),compared=int(mask.sum()))
    assert np.array_equal(pick(pred['combined'],lock['train_sd']),decisions)
    chosen=all_scores[groups[:,None],decisions].astype(int)
    qual=all_scores[:,:,GOOD].sum(2)
    surprise=all_scores[:,:,3]
    eligible=(qual>=qual[groups,decisions[:,1]][:,None])&(surprise>surprise[groups,decisions[:,1]][:,None])
    eligible[groups,decisions[:,0]]=False
    after={}
    for k,index in [('challenge',2),('unconstrained',3)]:
        delta=chosen[:,index]-chosen[:,1]
        q=delta[:,GOOD].sum(1)
        s=delta[:,3]
        joint=(s>0)&(q>=0)
        changed=decisions[:,index]!=decisions[:,1]
        assert not (joint&~eligible.any(1)).any()
        score=comparisons(dict(**{key:delta[:,j]/3. for j,key in enumerate(AXES)},quality=q/9.),groups)
        after[k]=dict(changed=int(changed.sum()),better_surprise=int((s>0).sum()),worse_surprise=int((s<0).sum()),
            worse_quality=int((q<0).sum()),worse_per_axis={AXES[j]:int((delta[:,j]<0).sum())for j in GOOD},
            better_surprise_ok_quality=int(joint.sum()),can_do_better=int(eligible.any(1).sum()),differences=score,
            average_success=bool(score['Surprise']['lo']>0 and score['quality']['lo']>=0),
            strict_success=bool((s>0).any()and (delta[:,GOOD]>=0).all()))
    return dict(preference=rates,totals=totals,alternate=after,people_counts=data[-1])
def grade():
    assert guard()==load(ROOT/'story-prediction-lock.json')
    lock=load(ROOT/'story-forecast.json')
    assert lock['lock']==sha(ROOT/'story-prediction-lock.json')
    held=setup(True)
    assessments={name:one(held,k,name) for name,k in lock['metadata'].items()}
    put(ROOT/'story-results.json',dict(scores=assessments,forecast=sha(ROOT/'story-forecast.json'),authority=None,passes_chapter=False))
    for k,v in assessments.items():
        print(k,{a:[round(r[key]['mean'],4)for key in ('combined','wrong','producer','distance')]for a,r in v['preference'].items()})
        print(k,{q:{n:m for n,m in r.items()if n!='differences'}for q,r in v['alternate'].items()},flush=True)
if __name__=='__main__':
    assert __debug__
    grade()
