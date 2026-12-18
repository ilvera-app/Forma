"""Learn one predictive coordinate at a time from archived traces. Run with Python, NumPy and CPU PyTorch."""
import os
for key in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[key]='1'
from pathlib import Path
import gzip, json, hashlib, time
import numpy as np
import torch
torch.set_num_threads(1)
torch.set_num_interop_threads(1)
folder=Path(__file__).resolve().parents[1]/'fork_az/guided/proj2/out'
rng=np.random.default_rng(1729)
positions=rng.choice(480,32,replace=False)
a,b=(rng.choice(2006,256,replace=False)+480).reshape(2,-1)
i,j=np.triu_indices(32,k=1)
X=[]; Y=[]; T=[]; pk=[]; history=[]
for file in sorted(folder.glob('*/read.json.gz')):
    with gzip.open(file,'rt',encoding='utf8') as f: data=json.load(f)
    for row in data['rows']:
        v=row.get('real') or []
        if len(v)!=2486:continue
        obs=np.asarray([v[p] for p in positions],dtype=object)
        X.append(obs[i]==obs[j])
        Y.append([v[p]==v[q] for p,q in zip(a,b)])
        T.append([v[p].startswith('s') for p in a])
        pk.append(data['pkg']); history.append(tuple(v[:480]))
X,Y,T=[np.array(z,dtype=float) for z in (X,Y,T)]
fold=np.array([int.from_bytes(hashlib.sha256(p.encode()).digest()[:4],'big')%5 for p in pk])
seen={h for h,f in zip(history,fold) if f!=0}
tr=fold>=2; va=fold==1; te=(fold==0)&np.array([h not in seen for h in history])
pkg=np.array(pk)[te]
names,gid=np.unique(pkg,return_inverse=True)
vary=Y[te].ptp(1)>0 if hasattr(Y,'ptp') else np.ptp(Y[te],axis=1)>0
print('n, train, validation, kept test, excluded, test packages, varied, varied packages:',len(X),tr.sum(),va.sum(),te.sum(),(fold==0).sum()-te.sum(),len(names),vary.sum(),len(np.unique(gid[vary])),flush=True)
X-=X[tr].mean(0)
def reader(z,target):
    m=target[tr].mean(0)
    if z.shape[1]==0:return np.broadcast_to(m,target.shape)
    z=z-z[tr].mean(0)
    z=z/np.maximum(z[tr].std(0),1e-6)
    w=np.linalg.solve(z[tr].T@z[tr]+np.eye(z.shape[1])*10,z[tr].T@(target[tr]-m))
    return m+z@w
def macro(v,mask=None):
    if mask is None:mask=np.ones(len(gid),bool)
    cnt=np.bincount(gid[mask])
    return np.bincount(gid[mask],weights=v[mask])[cnt>0]/cnt[cnt>0]
results={}
def report(name,z):
    err=((reader(z,Y).clip(0,1)-Y)**2).mean(1)
    trans=((reader(z,T).clip(0,1)-T)**2).mean(1)
    r=macro(err[te])
    results[name]=r
    print(name,'primary %.6f varied %.6f transfer %.6f val_micro %.6f'%(r.mean(),macro(err[te],vary).mean(),macro(trans[te]).mean(),err[va].mean()),flush=True)
def grow(target,seed):
    torch.manual_seed(seed)
    z=X[:,:0]
    for k in range(1,9):
        R=torch.Tensor((target-reader(z,target))[tr])
        features=np.hstack((X,z))
        U=torch.Tensor(features[tr])
        w=torch.nn.Parameter(torch.randn(U.shape[1],6)*0.04)
        bias=torch.nn.Parameter(torch.zeros(6))
        opt=torch.optim.Adam([w,bias],lr=.015)
        for step in range(60):
            h=torch.tanh(U@w+bias)
            h=h-h.mean(0)
            gain=(h.T@R).square().sum(1)/(h.square().sum(0)+1.)
            opt.zero_grad()
            (-gain.sum()).backward()
            opt.step()
        with torch.no_grad():
            h=torch.tanh(U@w+bias)
            h=h-h.mean(0)
            keep=((h.T@R).square().sum(1)/(h.square().sum(0)+1.)).argmax()
            col=np.tanh(features@w[:,keep].numpy()+bias[keep].item())
        z=np.column_stack((z,col))
        if k in (1,2,4,8):yield z
def joint(seed):
    torch.manual_seed(seed)
    model=torch.nn.Sequential(torch.nn.Linear(496,8),torch.nn.Tanh(),torch.nn.Linear(8,128))
    U=torch.Tensor(X[tr]); R=torch.Tensor(Y[tr]-Y[tr].mean(0))
    opt=torch.optim.Adam(model.parameters(),lr=.015)
    for step in range(480):
        loss=(model(U)-R).square().mean()
        opt.zero_grad();loss.backward();opt.step()
    with torch.no_grad():return model[:2](torch.Tensor(X)).numpy()
start=time.perf_counter()
report('mean',X[:,:0]); report('full',X)
V=np.linalg.eigh(X[tr].T@X[tr])[1][:,::-1]
random=X@rng.standard_normal((496,8))
for k in (1,2,4,8):
    report('pca'+str(k),X@V[:,:k]);report('random'+str(k),random[:,:k])
print('baseline seconds',round(time.perf_counter()-start,2))
for seed in (1,2,3):
    start=time.perf_counter()
    for z in grow(Y,seed):report('grow%d_%d'%(seed,z.shape[1]),z)
    print('growth seconds',round(time.perf_counter()-start,2))
    start=time.perf_counter()
    report('joint%d'%seed,joint(seed))
    print('joint seconds',round(time.perf_counter()-start,2))
shuf=Y.copy();shuf[tr]=rng.permutation(Y[tr])
report('shuffle',list(grow(shuf,1))[-1])
def avg(key):return np.mean([results[key%i] for i in (1,2,3)],0)
results['joint']=avg('joint%d')
indices=rng.integers(len(names),size=(10000,len(names)))
for key in ('pca8','full','joint','shuffle','random8'):
    diff=results[key]-avg('grow%d_8')
    print('error saved vs',key,'%.6f'%diff.mean(),'95pct package bootstrap',np.quantile(diff[indices].mean(1),[.025,.975]),'wins',int((diff>0).sum()),'of',len(diff))
