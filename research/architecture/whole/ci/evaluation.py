"""Independent scorekeeper. Grade only complete, recorded predictions."""
from views import D,RAW,DATA,VIEWS,START,WIDTH,load,put,sha
import numpy as np
from collections import Counter
import math,sys

def targets(project):
    base=DATA/project
    x=load(base/'public.json')['jobs']
    offsets,roster,answers=(np.load(base/(name+'.npy'),allow_pickle=False) for name in ('offsets','rosters','observations'))
    lo=min(len(x),START)
    return x[lo:],offsets[lo:]-offsets[lo],roster[offsets[lo]:],answers[offsets[lo]:]

def practice(project):
    if project not in load(D/'bundles.json')['fit']:raise ValueError('not a training project')
    return targets(project)

def cuts(jobs,offset,roster,answer):
    # A query-independent pairing order. Labels select disagreements only during grading.
    lhs=[]
    rhs=[]
    groups=[]
    for i in range(0,len(jobs)-1,2):
        a,b=jobs[i:i+2]
        if a['changes']==b['changes'] or set(a['commits'])&set(b['commits']):continue
        start,mid,stop=offset[i:i+3]
        _,a,b=np.intersect1d(roster[start:mid],roster[mid:stop],assume_unique=True,return_indices=True)
        a+=start
        b+=mid
        valid=answer[a]!=answer[b]
        if not valid.any():continue
        winner=np.where(answer[a[valid]],a[valid],b[valid])
        loser=np.where(answer[a[valid]],b[valid],a[valid])
        lhs.extend(winner)
        rhs.extend(loser)
        groups.extend([i]*len(winner))
    return np.array(lhs,int),np.array(rhs,int),np.array(groups,int)

def first(risk,bad):
    # For each model column compute expected passing count before first failure and hit probabilities.
    # bad is a Boolean array. Equal scores incur no positional advantage.
    good_count=len(bad)-bad.sum()
    best=risk[bad].max(axis=0)
    ahead=(risk>best).sum(axis=0)
    tied=(risk==best).sum(axis=0)
    nt=(risk[bad]==best).sum(axis=0)
    ties_pass=tied-nt
    cost=ahead+ties_pass/(nt+1.)
    def chance(k):
        no=np.ones_like(best,dtype=float)
        for j in range(k):
            no*=np.where((j+ahead)<k,np.maximum(0,ties_pass-j)/np.maximum(1,tied-j),1.)
        return 1-no
    return np.stack((1-cost/good_count,chance(1),chance(5),cost+1),axis=1)

def grade(project,arrays,probabilities,save_examples=False):
    jobs,o,r,truth=targets(project)
    assert len(truth) and len(jobs)+1==len(o) and o[-1]==len(truth)
    names=list(arrays)
    x=np.stack(list(arrays.values()),axis=1)
    assert x.shape==(len(truth),len(names)) and np.isfinite(x).all()
    results=[]
    indexes=[]
    for i,(a,b) in enumerate(zip(o,o[1:])):
        active=truth[a:b].astype(bool)
        if b-a>=5 and 0<active.sum()<b-a:
            results.append(first(x[a:b],active))
            indexes.append(i)
    win,lose,pair=cuts(jobs,o,r,truth)
    success=((x[win]>x[lose]).astype(float)+.5*(x[win]==x[lose]))
    true_pairs,ids,counts=np.unique(pair,return_index=True,return_counts=True)
    by_pair=np.add.reduceat(success,ids,axis=0)/counts[:,None] if len(pair) else np.empty((0,len(names)))
    measurement={}
    if results:summary=np.mean(results,axis=0)
    for j,key in enumerate(names):
        out={}
        if results:out.update(dict(zip(('attention','hit','five','reads'),map(float,summary[j]))))
        if len(pair):
            out['investigate']=float(by_pair[:,j].mean())
            out['pair_ties']=float(np.mean(x[win,j]==x[lose,j]))
        if key in probabilities:
            pred=x[:,j].astype(np.float64)
            assert np.min(pred)>=0 and np.max(pred)<=1,key
            out['brier']=float(np.mean((pred-truth)**2))
            out['mean_p']=float(pred.mean())
            out['logloss']=float(-np.log(np.clip(np.where(truth,pred,1-pred),1.e-9,1)).mean())
        measurement[key]=out
    panel=dict(jobs=len(jobs),rows=len(truth),failures=int(truth.sum()),rate=float(truth.mean()),
               informative=len(results),pair_events=len(pair),pairs=len(counts),methods=measurement)
    if not save_examples:return panel
    details=dict(job_indices=indexes,pairs=true_pairs.tolist(),methods=names,
        attention=np.array(results).round(7).tolist(),investigation=by_pair.round(7).tolist())
    return panel,details

def combined(table):
    results={}
    keys=list(next(iter(table.values()))['methods'])
    for k in keys:
        stats=[v['methods'][k] for v in table.values()]
        results[k]={q:float(np.mean([m[q] for m in stats if q in m])) for q in sorted(set().union(*stats))}
    return results

def compare(table,main,controls,metric):
    projects=[p for p,v in table.items() if metric in v['methods'][main]]
    if not projects:return dict(n=0)
    x=np.array([[table[p]['methods'][k][metric] for k in [main]+list(controls)] for p in projects])
    high=metric not in ('brier','reads','logloss')
    y=x if high else -x
    rng=np.random.default_rng(848211)
    trends=y[rng.integers(len(y),size=(10000,len(y)))].mean(axis=1)
    advantage=trends[:,0]-trends[:,1:].max(1)
    baseline=int(y[:,1:].mean(0).argmax())
    delta=y[:,0]-y[:,1+baseline]
    return dict(n=len(projects),projects=projects,comparator=controls[baseline],value=float(x[:,0].mean()),
                difference=float(delta.mean()),ci=np.quantile(advantage,[.025,.975]).tolist(),wins=int((delta>0).sum()),
                worst=projects[int(delta.argmin())],worst_difference=float(delta.min()))

def check():
    # Exhaustive tie arithmetic on small panels.
    import itertools
    for n in range(2,7):
        grid=np.array(list(itertools.product([0,1],repeat=n))[1:-1],bool)
        for row in ([1]*n,list(range(n)),[i%2 for i in range(n)]):
            orders=[x for x in itertools.permutations(range(n)) if all(row[a]>=row[b] for a,b in zip(x,x[1:]))]
            dist=np.argmax(grid[:,orders],axis=2)+1
            for i,y in enumerate(grid):
                scores=first(np.array(row)[:,None],y)[0]
                seen=dist[i]
                expect=[1-(seen.mean()-1)/(~y).sum(),np.mean(seen<=1),np.mean(seen<=5),seen.mean()]
                assert np.allclose(scores,expect),(scores,expect)
    print('Tie arithmetic verified.')
if __name__=='__main__':check()
