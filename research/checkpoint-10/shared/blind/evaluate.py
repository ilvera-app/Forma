from memory import *
import json,hashlib
def questions(alphabet):
    rng=np.random.default_rng(20261212)
    status=(alphabet[:,None].astype(int)>>(2*np.arange(8)))&3
    assert not (status==2).any()
    state=np.minimum(status,2)
    q=[]
    for _ in range(512):
        a,b,c=rng.choice(8,3,replace=False)
        table=rng.integers(2,size=(3,3,3))
        q.append(table[state[:,a],state[:,b],state[:,c]])
    benefit=rng.uniform(0,1,(128,8))
    # Call rejected, accepted with changed mapping, or same mapping.
    cost=np.stack([rng.uniform(.2,1.4,128),rng.uniform(.5,2,128),np.zeros(128)],axis=1)
    return np.array(q).T,benefit[None,:,:]-cost[:,state].transpose(1,0,2)

def run():
    for line in (D/'frozen.txt').read_text(encoding='utf-8-sig').splitlines()[1:]:
        f,digest=line.split()
        assert hashlib.sha256((D/f).read_bytes()).hexdigest()==digest
    dev,ev=[json.loads((D/(s+'.json')).read_text()) for s in ('dev','eval')]
    assert not set(tuple(t[1]) for t in dev)&set(tuple(t[1]) for t in ev)
    test=np.load(D/'eval.npz');model=np.load(D/'frozen.npz')
    labels=test['pkg'];pkgs=np.unique(labels)
    print('examples',len(labels),'packages',len(pkgs),'prefix dictionary bytes (uint16 ID + uint8 canonical length, incl escape)',3*(1+len(model['symbols'])))
    print('axes shared parameters float64 + symbol id bytes',len(model['symbols'])*(8*9+2))
    bootstrap=np.random.default_rng(11).integers(len(pkgs),size=(10000,len(pkgs)))
    def group(x):return np.array([x[labels==p].mean() for p in pkgs])
    for case in ('rows','shift'):
        rows=test[case];alphabet=np.union1d(rows,model['symbols'])
        Q,U=questions(alphabet); U=U.reshape(len(alphabet),-1)
        print(case,'unseen calls',np.sum(~np.isin(rows,model['symbols'])),'distinct patterns per history',Counter(len(set(r)) for r in rows))
        for budget in (8,16,32):
            errors={}
            print('bytes',budget,'method / MAE / regret / exact fraction')
            for name,H in views(rows,alphabet,model,budget):
                np.testing.assert_allclose(H.sum(1),1)
                u=(H@U).reshape(len(H),128,8)
                if name=='exact':truth=H;actual=u
                best=np.round(u,12).argmax(2)
                loss=actual.max(2)-np.take_along_axis(actual,best[:,:,None],2)[:,:,0]
                errors[name]=group(abs((H-truth)@Q))
                exact=group(np.max(abs(H-truth),1)<1e-12)
                print(name,*[round(x,8) for x in (errors[name].mean(),group(loss).mean(),exact.mean())])
            for compare in ('ternary','axes2677','frequent'):
                diff=errors['prefix']-errors[compare]
                print('prefix minus',compare,np.quantile(diff[bootstrap].mean(1),[.025,.975]))
if __name__=='__main__':run()
