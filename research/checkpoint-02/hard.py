"""Post hoc diagnostic: ignore pairs containing the original value. Report repeated-value and new-value cases."""
from score import *
from sklearn.tree import DecisionTreeClassifier
rows=read(); group=groups(rows)
X,Y,S,J,L=build(rows)
# Recover which side was randomly assigned, in the same order as build().
rng=np.random.default_rng(576)
obs=[]
for r in rows:
    for i,u,y,a,b,ya,yb in r['pairs']:
        if rng.integers(2):a,b,ya,yb=b,a,yb,ya
        obs.append((u,y,a,b,ya,yb))
assert all(list(t)==[int(ya!=y),int(yb!=y)] for t,(u,y,a,b,ya,yb) in zip(Y,obs))
active=(X[:,:,21]==0).all(1)&(J>=8)
effect=active&(Y[:,0]!=Y[:,1])
def fit(x):
    p=np.zeros_like(Y,float)
    for tr,te in GroupKFold(n_splits=5).split(x,Y,group[S]):
        # Include all training pairs. Test calibration outcomes are only used by infer() below.
        m=DecisionTreeClassifier(min_samples_leaf=40,max_depth=10,random_state=42)
        m.fit(x[tr].reshape(-1,x.shape[-1]),Y[tr].ravel())
        p[te]=m.predict_proba(x[te].reshape(-1,x.shape[-1]))[:,1].reshape(-1,2)
    return p
P=fit(X)
routed=P.copy();mem=P.copy();unknown=np.ones(len(S),bool)
for s in range(len(rows)):
    cal=np.flatnonzero((S==s)&(J<8))
    test=np.flatnonzero((S==s)&(J>=8))
    for arm in [0,1]:
        weights=infer(P[cal],Y[cal,arm])
        routed[test,arm]=P[test]@weights
    # Extra evidence: both branches of eight earlier interventions on this site, labelled with correct source.
    # No target outputs from later inputs. Estimate the modal final result for a previously seen value.
    cache=collections.defaultdict(list)
    for idx in cal:
        u,y,a,b,ya,yb=obs[idx]
        cache[a].append(ya);cache[b].append(yb)
    for idx in test:
        u,y,a,b,_,_=obs[idx]
        for j,c in enumerate([a,b]):
            if c in cache:
                unknown[idx]=False
                mem[idx,j]=np.mean([prev!=y for prev in cache[c]])
def report(mask):
    if not mask.sum():return
    ids=group[S[mask]]
    print('pairs, sites, families',sum(mask),len(np.unique(S[mask])),len(np.unique(ids)))
    for name,p in [('blind',P.mean(1,keepdims=True).repeat(2,axis=1)),('exact',P),('inferred',routed),('extra memory',mem)]:
        pred=p[mask]; y=Y[mask]
        pair=np.where(y[:,0]>y[:,1],pred[:,0]-pred[:,1],pred[:,1]-pred[:,0])
        score=(pair>0)+.5*(pair==0)
        err=((pred-y)**2).mean(1)
        means=np.array([[err[ids==i].mean(),score[ids==i].mean()] for i in np.unique(ids)])
        print(name,'brier',round(err.mean(),5),'family brier',round(means[:,0].mean(),5),end=' ')
        if mask is not active:print('rank',round(score.mean(),4),'family rank',round(means[:,1].mean(),4),'ties',sum(pair==0))
        else:print()
for label,mask in [('ALL DOUBLE CHANGE',active),('CONTRASTS',effect),('NEITHER VALUE SEEN IN CALIBRATION',effect&unknown),('AT LEAST ONE VALUE REPEATS',effect&~unknown)]:
    print(label);report(mask)

