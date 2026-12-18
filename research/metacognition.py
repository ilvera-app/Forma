"""Prediction and value-of-information replay. No package code execution."""
import os
for var in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[var]='1'
from pathlib import Path
import gzip, json, hashlib
import numpy as np
from sklearn.ensemble import ExtraTreesRegressor
folder=Path(__file__).resolve().parents[1]/'fork_az/guided/proj2/out'
rng=np.random.default_rng(1729)
pos=rng.choice(480,32,replace=False)
a,b=rng.choice(2006,256,replace=False).reshape(2,-1)+480
i,j=np.triu_indices(32,k=1)
X=[];Y=[];history=[];pk=[]
for file in sorted(folder.glob('*/read.json.gz')):
    with gzip.open(file,'rt',encoding='utf8') as f: data=json.load(f)
    for row in data['rows']:
        v=row.get('real') or []
        if len(v)!=2486:continue
        obs=np.asarray([v[p] for p in pos],dtype=object)
        X.append(obs[i]==obs[j])
        Y.append([v[p]==v[q] for p,q in zip(a,b)])
        history.append(tuple(v[:480]))
        pk.append(data['pkg'])
X,Y=np.array(X,float),np.array(Y,float)
fold=np.array([int.from_bytes(hashlib.sha256(p.encode()).digest()[:4],'big')%5 for p in pk])
seen={h for h,f in zip(history,fold) if f!=0}
tr=fold>=2; va=fold==1; te=(fold==0)&np.array([h not in seen for h in history])
names,gid=np.unique(np.array(pk)[te],return_inverse=True)
n=int(te.sum()); k=n//4
def train(z):
    m=Y[tr].mean(0)
    z=z-z[tr].mean(0)
    z=z/np.maximum(z[tr].std(0),1e-6)
    w=np.linalg.solve(z[tr].T@z[tr]+np.eye(z.shape[1])*10,z[tr].T@(Y[tr]-m))
    return (m+z@w).clip(0,1)
def allocation(score):
    cut=np.sort(score)[-k]
    above=score>cut
    tied=score==cut
    return above.astype(float)+tied*((k-above.sum())/tied.sum())
def loss(p):return ((p-Y)**2).mean(1)
def features(x,p):
    return np.column_stack((x, (p*(1-p)).mean(1),1-x.mean(1)))
def choose(x,p,models):
    f=features(x,p)
    return {name:allocation(s) for name,s in zip(('different','uncertain','error','gain'),
        [f[:,-1],f[:,-2],models[0].predict(f),models[1].predict(f)])}
cheap=X[:,j<8].copy()
p=train(cheap); q=train(X)
err=loss(p); gain=err-loss(q)
models=[ExtraTreesRegressor(n_estimators=150,min_samples_leaf=8,n_jobs=1,random_state=42).fit(
    features(cheap[va],p[va]),t[va]) for t in (err,gain)]
policies=choose(cheap[te],p[te],models)
# Destroy every held-out Y and every extra X comparison. Rebuild predictions and allocations.
y0=Y[te].copy(); x0=X[te].copy()
Y[te]=np.nan
X[np.ix_(te,j>=8)]=np.nan
cp=X[:,j<8]
other=choose(cp[te],train(cp)[te],models)
assert all(np.allclose(policies[key],other[key]) for key in policies)
Y[te]=y0; X[te]=x0
print('no hidden test outcome used by allocation: PASS')
print('train, meta, test, packages, budget:',tr.sum(),va.sum(),n,len(names),k)
def macro(v):return np.bincount(gid,weights=v)/np.bincount(gid)
vary=np.ptp(Y[te],axis=1)>0
e=err[te];g=gain[te]
allpol={'never':np.zeros(n),'always':np.ones(n),'random':np.full(n,k/n),**policies,'hindsight':allocation(g)}
results={}
print('policy, calls upgraded, Brier, package Brier, varied Brier, starting error of selected, selected improved, selected worsened')
for name,w in allpol.items():
    if name not in ('never','always'):assert abs(w.sum()-k)<1e-6
    v=e-w*g;results[name]=v
    print(name,round(w.sum()),*(round(float(x),6) for x in (v.mean(),macro(v).mean(),v[vary].mean(),w@e/max(1,w.sum()),w@(g>1e-10),w@(g< -1e-10))))
ix=rng.integers(len(names),size=(10000,len(names)))
for name in ['random','different','uncertain','error']:
    diff=np.bincount(gid,weights=results[name]-results['gain'])
    delta=diff[ix].sum(1)/np.bincount(gid)[ix].sum(1)
    print('gain savings vs',name,round(diff.sum()/n,6),'paired package 95%',np.quantile(delta,[.025,.975]))
for name in ('uncertain','error','gain'):
    w=policies[name]
    print('fraction of total error selected',name,round(w@e/e.sum(),4))
confident=(p[te]<=.01)|(p[te]>=.99)
wrong=confident&((p[te]>.5)!=Y[te])
print('near-endpoint predictions, errors, functions affected',confident.sum(),wrong.sum(),wrong.any(1).sum())
for name,target,m in zip(['error','gain'],[e,g],models):
    forecast=m.predict(features(cheap[te],p[te]))
    print(name,'forecast mean, true mean, correlation',forecast.mean(),target.mean(),np.corrcoef(forecast,target)[0,1])
