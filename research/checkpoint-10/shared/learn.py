"""Only diagnostic channels and outcome vectors enter representation learning."""
from world import D,json,time,hashlib
import numpy as np
from collections import defaultdict
def data(tag):
    rows=[json.loads(l) for l in (D/(tag+'.jsonl')).read_text().splitlines()]
    return np.array([r['fields'] for r in rows],str),np.array([[v for v,h in r['branches']] for r in rows],float)
def split(x,ids,j):
    groups=defaultdict(list)
    for i in ids:groups[x[i,j]].append(int(i))
    return {k:np.array(v) for k,v in sorted(groups.items())}
def variance(y,ids):
    z=y[ids].reshape(len(ids),-1)
    return z.var(axis=0).sum()*len(ids)
def regret(y,ids):
    z=y[ids]
    return z.max(axis=1).sum()-z.sum(axis=0).max()
def fit(x,y,ids,features,depth,cost=variance):
    leaf={'members':ids.tolist()}
    if not depth or len(ids)<2:return leaf
    scores=[]
    for j in features:
        groups=split(x,ids,j)
        if len(groups)>1:scores.append((sum(cost(y,v) for v in groups.values()),j))
    if not scores:return leaf
    _,j=min(scores)
    leaf.update(field=j,children={k:fit(x,y,v,[f for f in features if f!=j],depth-1,cost) for k,v in split(x,ids,j).items()})
    return leaf
def fixed(x,y,ids,cols):
    leaf={'members':ids.tolist()}
    if cols:
        j=cols[0]
        leaf.update(field=j,children={k:fixed(x,y,v,cols[1:]) for k,v in split(x,ids,j).items()})
    return leaf
def leaves(t):
    if 'field' in t:
        for v in t['children'].values():yield from leaves(v)
    else:yield np.array(t['members'])
def compress():
    import itertools
    tick=time.perf_counter();x,y=data('development')
    ids=np.arange(len(x));cols=list(range(x.shape[1]))
    adaptive=fit(x,y,ids,cols,2)
    def score(p):return sum(variance(y,i) for i in leaves(fixed(x,y,ids,p)))
    pair=min(itertools.combinations(cols,2),key=score)
    # Exact episodic retrieval is allowed to see every channel.
    out=dict(shared=adaptive,fixed=fixed(x,y,ids,pair),one=fit(x,y,ids,cols,1),none=fixed(x,y,ids,[]),full=fixed(x,y,ids,cols))
    (D/'views.json').write_text(json.dumps(out))
    print('adaptive',adaptive['field'],{k:v.get('field') for k,v in adaptive['children'].items()},'fixed',pair)
    print('leaf counts',{m:len(list(leaves(t))) for m,t in out.items()},'seconds',time.perf_counter()-tick)
    print('frozen',hashlib.sha256((D/'views.json').read_bytes()).hexdigest())
if __name__=='__main__':compress()
