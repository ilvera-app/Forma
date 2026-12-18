from train import *
from collect import random,json,history
from sklearn.metrics import average_precision_score
from scipy.special import gammaln

def fresh():
    known={tuple(k) for tag in ('dev','eval') for _,k,*_ in json.loads((D/(tag+'.json')).read_text())}
    for seed,n in [(82211,1500),(912022,1500),(93412,600)]:
        rng=random.Random(seed);keys=[]
        while len(keys)<n:
            a=rng.randint(2,32);p=rng.randrange(a);k=rng.randrange(7)
            key=(a,p,rng.randint(0,a),k,rng.randint(0,k),bool(rng.randrange(2)),bool(rng.randrange(2)),rng.randrange(p,a))
            if key not in known:known.add(key);keys.append(key)
    return np.array([history(k,False) for k in keys])

def bayes(x,prior,h=.05,K=256):
    # State r is the number of earlier calls in this run. Force restart after K.
    N=len(x);f=np.zeros((N,K));lik=np.zeros_like(f);scale=np.empty(N)
    q=np.zeros(K);q[0]=1
    den=np.arange(K)+1
    for i,t in enumerate(x):
        L=min(i+1,K)
        e=lik[i,:L];e[0]=prior[t]
        e[1:]=prior[t]+np.cumsum(x[i-L+1:i][::-1]==t)
        e/=den[:L]
        z=q[:L]*e;scale[i]=v=z.sum()
        f[i,:L]=z/v
        q[1:]=(1-h)*f[i,:-1];q[0]=h+(1-h)*f[i,-1]
    b=np.ones(K);post=np.zeros(N)
    for i in range(N-1,0,-1):
        a=b*lik[i]/scale[i]
        post[i]=(h+(1-h)*f[i-1,-1])*a[0]
        b[:-1]=h*a[0]+(1-h)*a[1:];b[-1]=a[0]
    assert np.isclose(b[0],1)
    return scale,post

def baseline(x,prior,starts,window=None):
    counts=np.zeros_like(prior);s=np.empty(len(x));last=0
    for i,t in enumerate(x):
        if starts[i]:counts[:]=0;last=i
        if window and i>=window:counts[x[i-window]]-=1;last=i-window+1
        s[i]=(counts[t]+prior[t])/(i-last+1);counts[t]+=1
    return s

def metrics(starts,p):
    cut=np.flatnonzero(p>=.5)
    y=set(np.flatnonzero(starts));exact=len(set(cut)&y)
    left=sorted(y);j=0;near=0
    for i in cut:
        while j<len(left) and left[j]<i-2:j+=1
        if j<len(left) and left[j]<=i+2:j+=1;near+=1
    return (len(cut),exact,round(exact/max(len(cut),1),4),round(exact/len(y),4),round(average_precision_score(starts[1:],p[1:]),4),round(2*near/(len(cut)+len(y)),4))

def evaluate(tag,raw,ends,m):
    A=m['alphabet'];x=np.searchsorted(A,raw)
    assert np.array_equal(A[x],raw)
    trainx=np.searchsorted(A,stream(np.load(D/'dev.npz')['rows'],711)[0])
    prior=np.bincount(trainx)/len(trainx)
    starts=np.zeros(len(x),bool);starts[ends]=True
    mark=np.ones((len(A),len(A)))*.1
    np.add.at(mark,(trainx[:-1],trainx[1:]),1)
    mark/=mark.sum(1,keepdims=True)
    print(tag,len(x),'changes',len(ends),'cuts exact precision recall AP nearF1',flush=True)
    def score(name,s,b=None):
        assert np.all((s>0)&(s<=1.0000001))
        z=-np.log2(s)
        print(name,round(z.mean(),5),metrics(starts,b) if b is not None else '',flush=True)
        return z
    score('iid',prior[x])
    mk=np.r_[prior[x[0]],mark[x[:-1],x[1:]]]
    score('markov',mk,prior[x]/mk*.05)
    score('window',baseline(x,prior,np.zeros_like(starts),16))
    score('known-start-counts',baseline(x,prior,starts))
    ref=score('bayes',*bayes(x,prior))
    for label in ('small','quarter','shuffled','full'):
        params=tuple(m[label+k] for k in 'pEh')
        s,b=infer(x,params)
        z=score(label,s,b)
    # Force a restart at the supplied true boundaries and nowhere else.
    p,E,h=params;q=p
    prob=[]
    for i,t in enumerate(x):
        if starts[i]:q=p
        a=q*E[:,t];prob.append(a.sum());q=a/a.sum()
    score('known-start-learned',np.array(prob))
    diff=np.array([v.mean() for v in np.array_split(z-ref,50)])
    res=np.random.default_rng(16).choice(diff,(5000,len(diff))).mean(1)
    print('full minus bayes CI',np.quantile(res,[.025,.975]))
    if tag=='base':
        np.savez(B/'base.npz',raw=raw,b=b,starts=starts)
if __name__=='__main__':
    m=np.load(B/'model.npz')
    test=np.load(D/'eval.npz')
    for tag in ('rows','shift'):
        raw,ends=stream(test[tag],1821)
        evaluate('base' if tag=='rows' else tag,raw,ends,m)
    raw,ends=stream(test['rows'],1821)
    evaluate('scrambled',np.random.default_rng(3).permutation(raw),ends,m)
    evaluate('fresh',*stream(fresh(),2119),m)


