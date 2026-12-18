"""Score within-person pair decisions and compare to the same person's other rating."""
from repeated import *
def observations(x,y,side,group):
    record=[]
    for i,person in enumerate(y):
        for h in (0,1):
            ids=np.flatnonzero((person>0)&(side==h))
            n=np.sum((side!=h)&(person>0))
            a,b=np.triu_indices(len(ids),1)
            for u,v in zip(ids[a],ids[b]):
                if group[u]==group[v]:continue
                record.append((i,u,v,n))
    ix=np.asarray(record,dtype=np.int32)
    i,a,b,n=ix.T
    valid=y[i,a]!=y[i,b]
    i,a,b,n=ix[valid].T
    return (i,a,b,n),dict(total=len(ix),ties=int((~valid).sum()),decisive=int(valid.sum()),people=len(np.unique(i)),sites=len(np.unique(np.r_[a,b])))
def evaluate(t,idx,x,y,p):
    i,a,b,n=idx
    sign=np.sign(y[i,a]-y[i,b])
    estim={k.split('-')[1]:p[k]for k in p.files if k.startswith(t+'-')}
    estim['repeat']=x
    point={}
    for k,item in estim.items():
        pred=np.sign(item[i,a]-item[i,b])
        point[k]=(1+pred*sign)*.5
    main=point['personal']
    prev=point['shared']
    best=max(['popularity','convention','shared'],key=lambda k:float(point[k].mean()))
    delta=main-point[best]
    subset={'both_decisive':point['repeat']!=.5,'clear_y':np.abs(y[i,a]-y[i,b])>=3,
            'flip':main!=prev,'support_low':n<8,'support_high':n>=12}
    sub={}
    for k,rows in subset.items():
        if rows.any():
            sub[k]=dict(n=int(rows.sum()),scores={q:float(v[rows].mean())for q,v in point.items()})
    paired=comparisons(dict(**point,vs_shared=main-prev,vs_exchanged=main-point['exchanged'],gain=delta),i,draws=5000)
    # Omit each website once to detect whether a result depends on one query item.
    diffs=[]
    for s in np.unique(np.r_[a,b]):
        diffs.append(float(delta[(a!=s)&(b!=s)].mean()))
    out=dict(best=best,mean_support=float(n.mean()),estimate=paired,sets=sub,omit_site=[min(diffs),max(diffs)],
        beat_controls=bool(main.mean()>=.70 and delta.mean()>=.10 and paired['vs_exchanged']['lo']>0),authority=None)
    print(t,{k:tuple(round(v[k2],4)for k2 in ('mean','lo','hi')) for k,v in paired.items()},flush=True)
    return out

def score():
    data=load(ROOT/'response-forecasts.json')
    assert load(ROOT/'response-lock.json')==pin()and data['lock']==sha(ROOT/'response-lock.json')
    assert data['digest']==sha(CACHE/'response-forecasts.npz')
    predictions=np.load(CACHE/'response-forecasts.npz')
    x,y,parts,_,_,side,group,info=setup()
    assert info==data['coverage']
    x,y=x[parts[2]],y[parts[2]]
    idx,tally=observations(x,y,side,group)
    print(tally,flush=True)
    report={k:evaluate(k,idx,x,y,predictions)for k in ['novel','known']}
    put(ROOT/'response-results.json',dict(partitions=info,pairs=tally,forecast=sha(ROOT/'response-forecasts.json'),report=report,passes_chapter=False))
if __name__=='__main__':
    assert __debug__
    score()
