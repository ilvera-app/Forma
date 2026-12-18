from test import *

def mix(P,rate):
    if rate==0:
        joint=np.log(P).cumsum(axis=0)
        logmass=np.logaddexp.reduce(joint,axis=1)-np.log(P.shape[1])
        return np.exp(np.diff(np.r_[0.,logmass])),None
    w=np.ones(P.shape[1])/P.shape[1]
    out=np.empty(len(P));weights=np.empty_like(P)
    for i,r in enumerate(P):
        weights[i]=w
        z=w*r;out[i]=z.sum()
        w=(1-rate)*z/out[i]+rate/len(w)
    return out,weights

def stress():
    # New synthetic signatures with >32 positional arguments, disjoint from
    # earlier synthetic streams and filtered against package shapes.
    rng=random.Random(47913)
    known={tuple(k) for tag in ('dev','eval') for _,k,*_ in json.loads((D/(tag+'.json')).read_text())}
    rows=[]
    while len(rows)<450:
        n=rng.randint(33,50);p=rng.randrange(n);k=rng.randrange(7)
        key=(n,p,rng.randint(0,n),k,rng.randint(0,k),bool(rng.randrange(2)),bool(rng.randrange(2)),rng.randrange(p,n))
        if key in known:continue
        known.add(key);rows.append(history(key,len(rows)%2))
    return stream(np.array(rows),613)[0]

def main():
    m=np.load(B/'model.npz')
    t=np.load(D/'eval.npz')
    raw=stream(t['rows'],1821)[0]
    parts=[raw,stream(t['shift'],1821)[0],np.random.default_rng(3).permutation(raw),stress(),stream(t['rows'],719)[0]]
    raw=np.concatenate(parts)
    a=m['alphabet'];x=np.searchsorted(a,raw);assert np.array_equal(a[x],raw)
    prior=np.bincount(np.searchsorted(a,stream(np.load(D/'dev.npz')['rows'],711)[0]))/96246
    assert np.isclose(prior.sum(),1)
    s,_=infer(x,tuple(m['full'+k] for k in 'pEh'))
    b,_=bayes(x,prior)
    P=np.column_stack([s,b,prior[x]])
    # Keep one fixed model and one switching strategy under equal prior mass.
    fixed,_=mix(P,0)
    local,w=mix(P,.001)
    safe,_=mix(np.c_[fixed,local],0)
    loss=-np.log2(np.c_[P,fixed,local,safe])
    assert np.all(loss[:,5].cumsum()<=loss[:,:3].cumsum(0).min(1)+np.log2(6)+1e-5)
    print('calls learned bayes iid fixed-mixture switching combined | mean switching weights')
    start=0
    for part in parts:
        stop=start+len(part)
        print(len(part),loss[start:stop].mean(0).round(5),w[start:stop].mean(0).round(3))
        start=stop
    print('all',loss.mean(0).round(5))
if __name__=='__main__':main()
