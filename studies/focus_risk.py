"""Train candidate survival and then the risk of the selected action on separate worlds."""
import sys
import numpy as np
from forma import focus_confidence as c,focus_search as s,apprentice as a
from forma.mind import pack
from forma.paths import *
from .focus_teacher import examples,world
from .focus_sources import LOCAL,OUT

def collect(part):
    real=examples()
    policy=c.load_policy(LOCAL/"actions.npz")
    x=[];y=[];groups=[];skipped=0
    for i in [*range(part,len(real),4),*range(9000+part,12200,4)]:
        if i<9000:rows=real[i][2]
        else:
            task=world(i)
            if task is None:continue
            rows=task[0]
        if len(rows)<3 or not 1<=len(rows[0][0])<=4 or key(rows[0][0])==key(rows[1][0]):continue
        terms,_=s.propose(rows[:2],policy)
        if not terms:
            skipped+=1
            continue
        x.extend(c.describe(terms,rows[:2],policy)[0])
        for t in terms:
            y.append(int(all(a.same(c.experiment(t,v),expected)for v,expected in rows[2:])))
            groups.append(i)
    dest=LOCAL/f"risk-{part}.npz"
    pack(dest,x=x,y=y,g=groups)
    print(part,len(set(groups)),len(y),skipped)

def fit():
    from sklearn.ensemble import ExtraTreesClassifier
    files=[LOCAL/f"risk-{i}.npz"for i in range(4)]
    x,y,g=[np.concatenate([np.load(f,allow_pickle=False)[k]for f in files])for k in ("x","y","g")]
    counts=np.bincount(g)
    # Reserve entire simulated programs unseen by either upstream teacher.
    reserved=(g>=9000)&(g%5==1)
    w=np.where(g<9000,3.,1.)/np.sqrt(counts[g])
    receipts={}
    for tag,X,Y,W in [('rank',x[~reserved],y[~reserved],w[~reserved]),('risk',None,None,None)]:
        if tag=='risk':
            X=[];Y=[]
            for i in np.unique(g[reserved]):
                z=x[g==i];p=rank.predict_proba(z)[:,1];j=int(p.argmax())
                X.append(c.risk_inputs(p,z,j));Y.append(y[g==i][j])
            X=np.asarray(X,dtype='f');Y=np.array(Y)
        model=ExtraTreesClassifier(n_estimators=96,min_samples_leaf=5 if tag=='rank' else 10,
                    max_features=.36,n_jobs=2,random_state=492).fit(X,Y,sample_weight=W)
        f=LOCAL/(tag+".npz")
        a.save_forest(model,f)
        rank=a.Forest(f)
        require(np.allclose(rank.predict_proba(X),model.predict_proba(X)),"Export mismatch")
        receipts[tag]=dict(n=len(Y),hits=int(sum(Y)),sha=sha(f))
    receipts.update(real=len(np.unique(g[g<9000])),generated=len(np.unique(g[g>=9000])),
                    training=[sha(f)for f in files],teacher=sha(__file__),runtime=sha(c.__file__),
                    policy=sha(LOCAL/"actions.npz"),threshold=.75)
    print(receipts)
    seal(OUT/"risk-model.json",receipts)

if __name__=="__main__":
    if sys.argv[1]=="fit":fit()
    else:collect(int(sys.argv[1]))
