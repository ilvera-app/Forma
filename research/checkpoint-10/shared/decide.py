from learn import *
from world import ACTIONS,FIELDS
from functools import lru_cache
from collections import Counter
import itertools
def goals(y):
    logged,visible,duplicate,overwrite,wrote=np.moveaxis(y,-1,0)
    cost=np.array([0,.01,.03,.07])+.025*wrote
    return {'receipt':logged*(1-duplicate)-cost,
            'display':visible-.1*duplicate-cost,
            'preserve':logged*(1-duplicate)*(1-overwrite)-.2*overwrite-cost}
def read(t,row):
    path=[]
    while 'field' in t:
        j=t['field'];path.append(j)
        if row[j] not in t['children']:break
        t=t['children'][row[j]]
    return t['members'],path
def compare(c,b):
    # Triplets are the unit of resampling, since the decision-time snapshot is identical.
    diff=(c-b).reshape(-1,3).mean(1)
    return np.round([diff.mean(),*np.quantile(np.random.default_rng(873).choice(diff,(3000,len(diff))).mean(1),[.025,.975])],5)
def evaluate():
    tick=time.perf_counter()
    assert hashlib.sha256((D/'views.json').read_bytes()).hexdigest() in (D/'frozen.txt').read_text(encoding='utf-8-sig')
    trees=json.loads((D/'views.json').read_text())
    X,Y=data('development');xx,yy=data('heldout')
    assert all((xx[::3]==xx[j::3]).all() for j in [1,2])
    print('distinct test snapshots',len(set(map(tuple,xx))),'previously observed',sum(tuple(r) in set(map(tuple,X)) for r in np.unique(xx,axis=0)))
    def decisions(t,values,name):
        cache={};rank=[];dist=[];reads=[];margins=[]
        for row in xx:
            ids,path=read(t,row);reads.append(len(path))
            key=ids[0],len(ids)
            if key not in cache:
                y=Y[ids];center=y.mean(0)
                cache[key]=(values[ids].mean(0),center,goals(center)[name])
            a,b,c=cache[key];rank.append(a);dist.append(b);margins.append(c)
        return np.array(rank),np.array(dist),np.mean(reads),np.array(margins)
    true=goals(yy);result={}; choices={};selected={}
    for name,val in goals(Y).items():
        # Specialist optimizes goal-specific empirical regret directly.
        specialist=fit(X,val,np.arange(len(X)),list(range(X.shape[1])),2,cost=regret)
        models={**trees,'independent':trees['shared'],'specialist':specialist}
        actual=true[name];best=actual.max(axis=1)
        regrets={};print('goal',name)
        for m,t in models.items():
            forecasts,dist,num,margins=decisions(t,val,name)
            if m=='independent':forecasts=margins
            ix=np.argmax(forecasts,axis=1);chosen=actual[np.arange(len(ix)),ix]
            regrets[m]=best-chosen
            values=[np.mean(regrets[m]),np.mean((forecasts-actual)**2),np.mean((dist-yy)**2),num]
            print(m,*np.round(values,5))
            result[name,m]=regrets[m]
            if m=='shared':
                choices[name]=ix;selected[name]=forecasts
                assert (ix[::3]==ix[1::3]).all() and (ix[::3]==ix[2::3]).all()
                print('choices',Counter(ACTIONS[k] for k in ix))
        for m in ['none','fixed','independent','specialist']:
            print('regret shared minus',m,compare(regrets['shared'],regrets[m]))
    for a,b in itertools.combinations(choices,2):print('switches',a,b,int((choices[a]!=choices[b]).sum()))
    # Preference-only change, keeping outcome payoffs and evidence fixed.
    other=selected['receipt']-np.array([0,0,0,.25])
    print('preference switches',int((other.argmax(axis=1)!=choices['receipt']).sum()))
    print('observation-equivalent triples with different visible results for resend',int((np.ptp(yy.reshape(-1,3,4,5)[:,:,1,1],axis=1)>0).sum()))
    print('mean regret',{m:round(float(np.mean([result[g,m] for g in true])),6) for m in models})
    with open(D/'heldout.jsonl') as f:raw=list(map(json.loads,f))
    for j in range(0,len(xx),3):
        if len(set(choices[g][j] for g in true))<2:continue
        members,path=read(trees['shared'],xx[j])
        sample=dict(episode=j,reads={FIELDS[k]:str(xx[j,k]) for k in path},support=len(members),goals={g:dict(action=ACTIONS[choices[g][j]],estimated=selected[g][j].round(4).tolist()) for g in true},
                    outcomes=[r['branches'] for r in raw[j:j+3]],support_ids=members)
        (D/'trace.json').write_text(json.dumps(sample,indent=2))
        print('trace',j,sample['reads'],sample['goals']);break
    print('seconds',round(time.perf_counter()-tick,3))
if __name__=='__main__':evaluate()
