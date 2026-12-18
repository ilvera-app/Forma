"""Shared world and self prediction. No package code execution."""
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
z=X[:,j<8].copy()
def direct():
    sums={};counts={}
    m=Y[tr].mean(0)
    for x,y in zip(z[tr],Y[tr]):
        key=x.tobytes()
        sums[key]=sums.get(key,0)+y
        counts[key]=counts.get(key,0)+1
    def conditional(x):
        key=x.tobytes()
        return (sums.get(key,0)+5*m)/(counts.get(key,0)+5)
    return np.stack((train(z),np.broadcast_to(z.mean(1,keepdims=True),Y.shape),
                    np.stack([conditional(x) for x in z])),axis=1)
def evaluate():
    preds=direct()
    y=Y[va]
    loss=((preds[va]-y[:,None,:])**2).mean(axis=2)
    sy=np.sqrt(y.var(0).sum());sl=np.sqrt(loss.var(0).sum())
    def fit(target):
        model=ExtraTreesRegressor(n_estimators=150,random_state=42,min_samples_leaf=8,n_jobs=1)
        return model.fit(z[va],target).predict(z[te])
    joint=fit(np.column_stack((y/sy,loss/sl)))
    separate=fit(loss)
    shuffled=fit(np.column_stack((y/sy,rng_local().permutation(loss)/sl)))
    return dict(preds=preds[te],fixed=int(loss.mean(0).argmin()),val=loss.mean(0),
        joint=joint[:,-3:]*sl,separate=separate,shuffle=shuffled[:,-3:]*sl,
        world=joint[:,:128]*sy,worldonly=fit(y))
def rng_local():return np.random.default_rng(42)
# Keep target answers out of every model and selector during both training and scoring forecasts.
truth=Y[te].copy()
Y[te]=np.nan
out=evaluate()
Y[te]=truth
check=evaluate()
for key in out:np.testing.assert_allclose(out[key],check[key])
print('held-out label masking: pass')
print('train, meta, heldout, packages',tr.sum(),va.sum(),n,len(names))
print('validation losses ridge rate lookup',out['val'],'fixed',out['fixed'])
p=out['preds']
L=((p-truth[:,None,:])**2).mean(2)
r={s:L[:,k] for k,s in enumerate(['ridge','rate','lookup'])}
r['fixed']=L[:,out['fixed']]
r['random']=L.mean(1)
r['average']=((p.mean(1)-truth)**2).mean(1)
for lab in ('world','worldonly'):
    r[lab]=((out[lab]-truth)**2).mean(1)
for lab in ('joint','separate','shuffle'):
    score=out[lab]
    ix=score.argmin(1)
    r[lab]=L[np.arange(n),ix]
    print(lab,'choices',np.bincount(ix,minlength=3),'changed from fixed',int((ix!=out['fixed']).sum()),
        'best ties included',int((r[lab]==L.min(1)).sum()),'better/worse than fixed',
        int((r[lab]<r['fixed']).sum()),int((r[lab]>r['fixed']).sum()))
    if lab=='joint':
        r['wrong-label']=L[np.arange(n),(ix+1)%3]
        print('predicted and observed loss means',score.mean(0),L.mean(0))
        print('loss correlations',*[round(float(np.corrcoef(score[:,c],L[:,c])[0,1]),4) for c in range(3)])
        print('gain correlations vs ridge',*[round(float(np.corrcoef(score[:,0]-score[:,c],L[:,0]-L[:,c])[0,1]),4) for c in (1,2)])
r['oracle']=L.min(1)
r['pattern_oracle']=np.zeros(n)
patterns,inv=np.unique(z[te],axis=0,return_inverse=True)
for k in range(len(patterns)):
    mask=inv.ravel()==k
    best=L[mask].mean(0).argmin()
    r['pattern_oracle'][mask]=L[mask,best]
print('policy function-error package-error')
cnt=np.bincount(gid)
for key,v in r.items():
    print(key,'%.8f %.8f'%(v.mean(),(np.bincount(gid,weights=v)/cnt).mean()))
idx=rng_local().integers(len(names),size=(10000,len(names)))
for a,b in [('fixed','joint'),('separate','joint'),('average','joint'),('shuffle','joint'),('worldonly','world')]:
    diff=np.bincount(gid,weights=r[a]-r[b])
    boot=diff[idx].sum(1)/cnt[idx].sum(1)
    print('error saved',a,'minus',b,round(float(diff.sum()/n),7),'95pct',np.quantile(boot,[.025,.975]))
