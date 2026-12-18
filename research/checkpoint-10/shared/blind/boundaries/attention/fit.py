from core import *
from sklearn.ensemble import HistGradientBoostingRegressor
from threadpoolctl import threadpool_limits
import pickle
if __name__=='__main__':
    rng=np.random.default_rng(952)
    rows=rng.permutation(np.load(D/'dev.npz')['rows'])
    examples=[example(a,b,t) for a,b in zip(rows[::2],rows[1::2]) for t in (8,16,24)]
    X=[];Y=[]
    with threadpool_limits(limits=1):
        for i,ex in enumerate(examples,1):
            for f,y in traces(ex,rng):X.append(f);Y.append(y)
            if i in (96,768,len(examples)):
                x=np.vstack(X);y=np.concatenate(Y)
                print('pairs',i//3,x.shape,'mean penalty',y.mean(),flush=True)
                model=HistGradientBoostingRegressor(max_iter=100,max_leaf_nodes=19,l2_regularization=1,early_stopping=False,random_state=83).fit(x,y)
                (A/f'model{i//3}.pkl').write_bytes(pickle.dumps(model))
    for f in ['plan.md','core.py','fit.py','model32.pkl','model256.pkl','model1338.pkl']:
        print(f,hashlib.sha256((A/f).read_bytes()).hexdigest())
