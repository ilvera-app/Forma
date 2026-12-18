"""Measure every declared perspective, even if the single learner is stronger."""
from perspectives import *
from response_score import observations

def contests(domain,x,y,c,lang,side,group):
    ix,counts=observations(x[c],y[c],side,group)
    i,l,h,n=ix
    match=lang[l]==lang[h]
    i,l,h,n=[x[match] for x in ix]
    true=np.sign(y[c[i],l]-y[c[i],h])
    assert len(i)=={'sites':291087,'code':15139}[domain]
    return i,l,h,n,true

def load_views(domain):
    meta=load(ROOT/f'panels-{domain}.json')
    lock=ROOT/f'view-{domain}-lock.json'
    assert sha(lock)==meta['design'] and load(lock)==method(domain)
    out=CACHE/f'view-{domain}-answers.npz'
    tables=CACHE/f'view-{domain}-prior.npz'
    assert sha(out)==meta['forecast'] and sha(tables)==meta['models']
    return np.load(out),np.load(tables)
def score(domain):
    forecasts,models=load_views(domain)
    x,y,(a,b,c),side,group,lang,_,report=data(domain)
    i,l,h,n,true=contests(domain,x,y,c,lang,side,group)
    hits={}
    ties={}
    for name in forecasts.files:
        scores=forecasts[name]
        gap=scores[i,l]-scores[i,h]
        pred=np.where(abs(gap)<1.e-9,0,np.sign(gap))
        ties[name]=int((pred==0).sum())
        hits[name]=.5*(1+true*pred)
    chosen=hits['views50-posterior']
    differences={'gain_'+k:chosen-v for k,v in hits.items() if k!= 'views50-posterior'}
    intervals=comparisons(dict(**hits,**differences),i)
    profile={}
    for name,ids in [('all',np.ones(len(i),bool)),('disagree',chosen!=hits['shared']),
         ('few',n<=4),('many',n>=10),('crowd_disagrees',chosen!=hits['separate-equal'])]:
        if ids.any():
            profile[name]=dict(votes=int(ids.sum()),people=len(np.unique(i[ids])),mean={k:float(v[ids].mean())for k,v in hits.items()})
    controls=('personal','shared','views50-exchanged','separate-equal','views12-posterior','views5-posterior')
    okay=all(intervals['gain_'+k]['lo']>0 for k in controls)
    high=chosen.mean()>=.70 and chosen.mean()-max(hits['shared'].mean(),hits['convention'].mean())>=.10
    print(domain,len(i),len(np.unique(i)),{k:round(z['mean'],5)for k,z in intervals.items()
        if 'posterior'in k or k in ('personal','shared','separate-equal','views50-equal','views50-exchanged','gain_personal','views50-single')},flush=True)
    put(ROOT/f'panel-results-{domain}.json',dict(scores=intervals,groups=profile,ties=ties,
       primary='views50-posterior',extra_cost_justified=bool(okay),numbers=bool(high),
       origin=sha(ROOT/f'panels-{domain}.json'),authority=None,passes_chapter=False))
if __name__=='__main__':
    assert __debug__
    for name in sys.argv[1:]:score(name)
