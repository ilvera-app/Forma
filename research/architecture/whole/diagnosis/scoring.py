"""Post-forecast metrics on detections and on an identical fixed information set."""
from rivals import *
import itertools

KNOTS=(1,2,4,8,16,32)
MAX=max(KNOTS)
def ap(score,actual):
    """Expected average precision under a uniformly random ordering of each tied block."""
    assert len(score)==len(actual)and np.isin(actual,[0,1]).all()and np.isfinite(score).all()
    hits=int(actual.sum())
    if not hits:return 0.
    ranked=np.argsort(-score,kind='stable')
    sorted_scores=score[ranked]
    expected=0.
    starts=np.r_[0,np.flatnonzero(sorted_scores[1:]!=sorted_scores[:-1])+1]
    lengths=np.diff(np.r_[starts,len(score)])
    counts=np.add.reduceat(actual[ranked].astype(float),starts)
    prev=counts.cumsum()-counts
    # Conditional on a hit at local position t, the expected earlier hits in its block are
    # (t-1)*(count-1)/(length-1). Every position has probability count/length.
    terms=counts/lengths
    slope=(counts-1)/np.maximum(1,lengths-1)
    first=np.repeat(terms*(prev+1-slope*starts),lengths)
    additional=np.repeat(terms*slope,lengths)
    indexes=np.arange(len(score))
    return float(np.sum((first+additional*indexes)/(indexes+1))/hits)
def early(selection,y):
    idx=np.asarray(selection,int)
    assert len(idx)==min(len(y),MAX)and len(set(selection))==len(selection)and idx.min()>=0 and idx.max()<len(y)
    good=np.flatnonzero(y[idx])
    first=int(good[0]+1)if len(good)else MAX+1
    totals=[float(first<=k)for k in KNOTS]
    return dict(first_or_above=first,at=totals,score=sum(totals)/len(totals))
def random_exact(y):
    hits=int(y.sum());n=len(y)
    miss=1.
    outcome=[]
    for i in range(MAX):
        if i<n:miss*=max(0.,(n-hits-i)/(n-i))
        if i+1 in KNOTS:outcome.append(1.-miss)
    return dict(first_or_above=None,at=outcome,score=sum(outcome)/len(outcome))
def effects(p,y,initial):
    i=np.ones(len(y),bool);i[initial]=False
    actual=y[i]
    values=p[i]
    stats=dict(ap=ap(values,actual),positive=int(actual.sum()),left=int(i.sum()))
    if np.all((values>=0)&(values<=1)):
        stats['brier']=float(np.square(values-actual).mean())
    return stats

def audit():
    from catalog import HERE,put,sha
    rng=np.random.default_rng(1168)
    maximum=0.
    examples=0;states=0
    for _ in range(75):
        n=int(rng.integers(2,7))
        y=rng.integers(2,size=n,dtype='B')
        risk=rng.integers(3,size=n)
        r=ap(risk,y)
        every=np.array(list(itertools.permutations(range(n))))
        accepted=every[(np.diff(risk[every],axis=1)<=0).all(1)]
        brute=float((((np.cumsum(y[accepted],axis=1)*y[accepted])/(1+np.arange(n))).sum(1)/max(1,int(y.sum()))).mean())
        maximum=max(maximum,abs(brute-r))
        exp=np.mean([early(a,y)['score']for a in every])
        maximum=max(maximum,abs(exp-random_exact(y)['score']))
        examples+=len(every)
        d=int(rng.integers(1,12))
        x=rng.integers(2,size=(n,d),dtype='B')
        b=Basis(x)
        selected=diversity(b,n)
        labels=np.column_stack([x,np.zeros(n)])
        past=[];used=[]
        for j in selected:
            def direct(old):
                result=np.zeros(n)
                for a,c in itertools.combinations(range(d+1),2):
                    if np.all(labels[old,a]==labels[old,c]):result+=labels[:,a]!=labels[:,c]
                result[used]=-np.inf
                return result
            v=direct(past)
            if v.max()<=0:past=[];v=direct(past)
            assert j==int(v.argmax())
            used.append(j);past.append(j)
            states+=1
    assert maximum<1.e-10
    x=np.array([[1,1,1,1,0,0],[1,1,0,0,1,0],[0,0,1,1,0,1]],dtype='B')
    model=Law(Basis(x),np.zeros(P))
    initial=model.select(2)
    def score(choices):
        obs=[]
        risk=1.
        for j in choices:
            risk*=1.-model.predict(model.posterior(obs)[0])[j]
            obs.append((j,0))
        return 1.-risk
    trials={str(choices):score(choices)for choices in itertools.combinations(range(3),2)}
    print('adversarial',trials,initial,flush=True)
    if score(initial)>=max(trials.values())-1.e-7:
        # Lift the common neighborhood's fidelity to remove differences in impact noise.
        w=np.zeros(P);w[U]=4.;model=Law(Basis(x),w)
        initial=model.select(2)
        trials={str(choices):score(choices)for choices in itertools.combinations(range(3),2)}
    ratio=score(initial)/max(trials.values())
    print('verification',maximum,examples,states,initial,ratio,flush=True)
    assert .75<=ratio<.99999
    put(HERE/'scoring-check.json',dict(orders=examples,diversity_split_states=states,max_metric_error=maximum,
            counterexample=trials,greedy_order=initial,ratio=ratio,offset=float(model.w[U]),
            source=sha(HERE/'scoring.py'),controls=sha(HERE/'rivals.py'),method=sha(HERE/'basis.py')))
if __name__=='__main__':
    assert __debug__
    audit()
