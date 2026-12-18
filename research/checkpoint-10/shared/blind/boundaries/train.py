from pathlib import Path
import sys
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B.parent))
from collect import np,D,hashlib
from sklearn.cluster import KMeans
from threadpoolctl import threadpool_limits

def stream(rows,seed):
    rng=np.random.default_rng(seed)
    n=rng.integers(8,65,len(rows))
    return np.concatenate([r[:k] for r,k in zip(rng.permutation(rows),n)]),n.cumsum()[:-1]

def infer(x,params,fit=False):
    p,E,h=params
    N=len(x)
    emit=E.T[x]
    f=np.empty_like(emit)
    scale=np.empty(N)
    q=p
    hp=h*p
    for i,e in enumerate(emit):
        y=q*e
        scale[i]=z=y.sum()
        f[i]=a=y/z
        q=a*(1-h)+hp
    # Backward likelihood normalized by the predictive scales.
    b=np.ones_like(p);reset=np.zeros(N)
    counts=np.zeros_like(E.T);initial=np.zeros_like(p)
    for i in reversed(range(N)):
        if fit:counts[x[i]]+=f[i]*b
        v=emit[i]*b/scale[i]
        if i:
            starts=hp*v
            reset[i]=r=starts.sum()
            if fit:initial+=starts
            b=(1-h)*v+r
        elif fit:initial+=p*v
    if fit:
        assert np.allclose(counts.sum(),N) and np.isclose(initial.sum(),reset.sum()+1)
        initial+=.1
        counts+=.02
        return (initial/initial.sum(),(counts/counts.sum(0)).T,reset.sum()/(N-1)),-np.log2(scale).mean()
    return scale,reset

def train(x,k,L):
    # Arbitrary windows straddle boundaries. Only used for initialization.
    bags=np.eye(L)[x[:len(x)//12*12]].reshape(-1,12,L).sum(1)
    with threadpool_limits(limits=1):
        km=KMeans(n_clusters=k,n_init=2,random_state=711).fit(bags**.5)
    counts=np.full((k,L),.05)
    np.add.at(counts,km.labels_,bags)
    model=(np.ones(k)/k,counts/counts.sum(1,keepdims=True),.05)
    for j in range(10):
        model,loss=infer(x,model,True)
        if j in (0,9):print('step',j,'bits',round(loss,5),'restart',round(model[2],6),flush=True)
    return model

if __name__=='__main__':
    raw,_=stream(np.load(D/'dev.npz')['rows'],711)
    alphabet,x=np.unique(raw,return_inverse=True)
    out=dict(alphabet=alphabet)
    print('calls',len(x))
    for label,seq,k in [('full',x,32),('small',x,8),('quarter',x[:len(x)//4],32),('shuffled',np.random.default_rng(711).permutation(x),32)]:
        print(label,flush=True)
        for key,a in zip('pEh',train(seq,k,len(alphabet))):out[label+key]=a
    np.savez(B/'model.npz',**out)
    for name in ['plan.md','train.py','model.npz']:
        print(name,hashlib.sha256((B/name).read_bytes()).hexdigest())
