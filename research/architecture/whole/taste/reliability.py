"""A finite upper bound on one anonymous predictor over all observed cross-ratings."""
from opinions import *
def bounds(rows,labels,models,k):
    app=np.array([v['project'] for v in rows])
    matrix=np.full((len(labels),max(len(group)for group in labels)),np.nan)
    for i,group in enumerate(labels):
        for j,y in enumerate(group):
            if y[k]!=None:matrix[i,j]=y[k]
    a,b=np.triu_indices(len(rows),1)
    ok=app[a]!=app[b]
    a,b=a[ok],b[ok]
    diff=matrix[a,:,None]-matrix[b,None,:]
    wins=(diff>0).sum(axis=(1,2))
    losses=(diff<0).sum(axis=(1,2))
    ties=int((diff==0).sum())
    n=int(wins.sum()+losses.sum())
    oracle=np.maximum(wins,losses)
    assert np.all(oracle<=wins+losses)
    mu=np.divide(np.nansum(matrix,axis=1),np.isfinite(matrix).sum(1).clip(min=1))
    def score(p):
        direction=comparisons(p,a,b)
        return float(np.where(direction==0,(wins+losses)*.5,np.where(direction>0,wins,losses)).sum()/n)
    scores={name:score(estimate[:,k]) for name,estimate in models.items()}
    ceiling=float(oracle.sum()/n)
    assert max([score(mu),*scores.values()])<=ceiling+1.e-10
    return dict(strict=n,ties=ties,opposing_votes=int(((wins>0)&(losses>0)).sum()),
                considered=int((wins+losses>0).sum()),ceiling=ceiling,mean_order=score(mu),models=scores)

def run(split):
    rows=panel(split)
    y=load(RAW/(split+'-targets.json'))
    all_refs=load(RAW/(split+'-assisted.json'))
    report=dict(unmatched=sum(not t['aligned'] for t in all_refs),
                no_critique=sum(not t['critique'] for t in all_refs),
                missing=sum(x is None for group in y for row in group for x in row),
                assessments=sum(map(len,y)))
    models=restore(split)['screen']
    report['bounds']={k:bounds(rows,y,models,i)for i,k in enumerate(AXES)}
    print(split,report['bounds'][AXES[0]])
    put(D/('reliability-'+split+'.json'),report)
if __name__=='__main__':
    assert __debug__
    split=sys.argv[1]
    if split=='test':
        assert load(D/'lock.json')==pins()
        assert sha(RAW/'test-estimates.json')==load(D/'forecast.json')['predictions']
        assert (D/'results.json').exists()
    run(split)
