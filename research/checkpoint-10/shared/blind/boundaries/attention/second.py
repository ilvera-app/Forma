from run import *
import core,run
from sklearn.ensemble import HistGradientBoostingRegressor
old=core.visible
def enhanced(n,M,t,a,b):
    answer,ids,F=old(n,M,t,a,b)
    if ids is None:return answer,ids,F
    total=n@M
    lo=np.maximum(a@M,total-32+b@(1-M))
    hi=np.minimum(total-b@M,32-a@(1-M))
    need=decide(total,t,lo,hi)[0]
    m=M[ids][:,need]
    w=n[ids]
    distance=(m[:,None,:]!=m[None,:,:]).sum(2)
    same=distance==0
    mass=same@w
    protect=mass==mass.max()
    others=np.where(same,0,mass).max(1)
    # After reading j, the largest remaining class can be skipped entirely.
    penalty=mass.max()-np.maximum(mass-w,others)
    extra=np.column_stack([mass,protect,others,penalty,penalty/w,
        distance@w,(distance==1)@w,(distance==2)@w,
        mass/w,(w.sum()-mass.max())/w, same.sum(1)])
    return answer,ids,np.column_stack([F,extra])
def fit():
    core.visible=enhanced
    rng=np.random.default_rng(952)
    rows=rng.permutation(np.load(D/'dev.npz')['rows'])
    examples=[example(a,b,t) for a,b in zip(rows[::2],rows[1::2]) for t in (8,16,24)]
    X=[];Y=[]
    for ex in examples:
        for f,y in traces(ex,rng):X.append(f);Y.append(y)
    x=np.vstack(X);y=np.concatenate(Y)
    for name in ('fraction','group','both'):
        inp=x[:,:25] if name=='fraction' else x
        out=y if name=='group' else y/x[:,0]
        model=HistGradientBoostingRegressor(max_iter=100,max_leaf_nodes=19,l2_regularization=1,early_stopping=False,random_state=83).fit(inp,out)
        (A/(name+'.pkl')).write_bytes(pickle.dumps(model))
        print(name,hashlib.sha256((A/(name+'.pkl')).read_bytes()).hexdigest(),flush=True)
def choose(name,F,model,rng):
    if name=='protect':return F[:,6]-100*F[:,28]
    if model is not None:F=F[:,:model.n_features_in_]
    return policy(name,F,model,rng)
def test():
    models=load()
    models={k:pickle.loads((A/(k+'.pkl')).read_bytes()) for k in ('fraction','group','both')}|{'1338':models['1338']}
    rows=np.load(A/'new.npy')
    pairs=list(zip(rows[::2],rows[1::2]))
    run.policy=choose
    for t,extra in [(16,False),(8,False),(24,False),(16,True)]:
        print(t,extra,flush=True)
        ex=[example(a,b,t,extra) for a,b in pairs]
        results={}
        for name in ['density','protect',*models]:
            run.visible=enhanced if name in ('protect','both','group') else old
            start=time.perf_counter()
            results[name]=play(ex,name,models.get(name))
            print(name,results[name].sum(),round(time.perf_counter()-start,3),flush=True)
        boot=np.random.default_rng(83).integers(len(pairs),size=(5000,len(pairs)))
        for name in ('density','protect','1338'):
            diff=results['both']-results[name]
            print('both minus',name,np.quantile(diff[boot].mean(1),[.025,.975]))
        np.savez(A/f'new{t}_{int(extra)}.npz',**results)
if __name__=='__main__':
    with threadpool_limits(limits=1):
        if '--fit' in sys.argv:fit()
        else:test()
