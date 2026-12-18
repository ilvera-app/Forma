"""Checkpoint 01. Reads saved traces only. Run locally on CPU."""
import os
for var in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[var]='1'
from pathlib import Path
import numpy as np
import gzip, hashlib, json, time, sys
import torch
from torch import nn
torch.set_num_threads(2)
torch.set_num_interop_threads(1)
torch.use_deterministic_algorithms(True)
D=Path(__file__).resolve().parent
def read():
    folder=D.parents[1]/'fork_az/guided/proj2/out'
    rng=np.random.default_rng(2357)
    pos=rng.choice(480,16,replace=False)
    a,b=rng.choice(2006,256,replace=False).reshape(2,-1)+480
    hist=[];pkg=[];outputs=[];Y=[]
    for path in sorted(folder.glob('*/read.json.gz')):
        with gzip.open(path,'rt',encoding='utf8') as f: data=json.load(f)
        for row in data['rows']:
            v=row.get('real') or []
            if len(v)!=2486:continue
            outputs.append([v[k] for k in pos])
            Y.append([[v[x]==v[y] for x,y in zip(a,b)],[v[x].startswith('s') for x in a]])
            pkg.append(data['pkg']);hist.append(tuple(v[:480]))
    assert len(pkg)==5407
    fold=np.array([int.from_bytes(hashlib.sha256(p.encode()).digest()[:4],'big')%5 for p in pkg])
    seen={h for h,f in zip(hist,fold) if f!=0}
    tr=fold>=2; va=fold==1; te=(fold==0)&np.array([h not in seen for h in hist])
    names,gid=np.unique(np.array(pkg)[te],return_inverse=True)
    X=np.zeros((len(pkg),16,16),np.float32)
    for k,row in enumerate(outputs):
        for j,s in enumerate(row):
            u=np.frombuffer(s[1:].encode('utf-8','surrogatepass'),dtype=np.uint8)
            X[k,j]=np.bincount(u%16,minlength=16)/max(1,len(u))
    O=np.array(outputs,object)
    type_rate=np.array([sum(v.startswith('s') for v in row)/16 for row in outputs])
    E=(O[:,:,None]==O[:,None,:]) & ~np.eye(16,dtype=bool)
    return X,E,type_rate,np.array(Y,np.float32),tr,va,te,gid
class Thought(nn.Module):
    def __init__(self,width,rounds,heads):
        super().__init__()
        self.rounds=rounds
        self.init=nn.Linear(16,width)
        self.position=nn.Parameter(torch.randn(16,width)*.1)
        if rounds:self.update=nn.Linear(width*2,width)
        self.head=nn.Linear(width,heads*128)
    def forward(self,x,e):
        h=torch.tanh(self.init(x)+self.position)
        for _ in range(self.rounds):
            msg=torch.bmm(e,h)
            h=.5*h+.5*torch.tanh(self.update(torch.cat((h,msg),dim=2)))
        return self.head(h.mean(1)).reshape(len(x),-1,128).sigmoid()
class Split(nn.Module):
    def __init__(self):
        super().__init__()
        self.a=Thought(8,1,1);self.b=Thought(8,1,1)
    def forward(self,x,e):
        return torch.cat([self.a(x,e),self.b(x,e)],dim=1)
def run():
    X,E,t,Y,tr,va,te,gid=read()
    print('data',tr.sum(),va.sum(),te.sum(),len(set(gid)),'torch',torch.__version__,flush=True)
    metrics={}
    def report(key,p):
        v=((p-Y[te])**2).mean(2)
        per=np.stack([v[gid==g].mean(0) for g in np.unique(gid)])
        metrics.setdefault(key,[]).append(per)
        print(key,*(round(float(x),6) for x in [*per.mean(0),per.mean()]),flush=True)
    def ridge(z):
        z=z.astype(float)
        z=(z-z[tr].mean(0))/np.maximum(z[tr].std(0),1e-6)
        tar=Y[tr].reshape(tr.sum(),-1).astype(float)
        m=tar.mean(0)
        weights=np.linalg.solve(z[tr].T@z[tr]+np.eye(z.shape[1])*10,z[tr].T@(tar-m))
        return (m+z[te]@weights).reshape(-1,2,128).clip(0,1)
    i,j=np.triu_indices(16,1)
    bits=E[:,i,j]
    start=time.perf_counter()
    report('mean',Y[tr].mean(0))
    report('bits',ridge(bits))
    report('flat',ridge(np.column_stack([bits,X.mean(1)])))
    report('metadata',ridge(np.column_stack([bits.mean(1),t])))
    print('baselines sec',time.perf_counter()-start)
    y=torch.from_numpy(Y);mat=torch.Tensor(E)/15
    for seed in [11,22,33]:
        for label,rounds in [('local',0),('one',1),('three',3),('dense',1),('edges',1),('split',1)]:
            torch.manual_seed(seed)
            m=Split() if label=='split' else Thought(16,rounds,2)
            x=torch.from_numpy(X) if label!='edges' else torch.zeros_like(torch.from_numpy(X))
            e=mat if label!='dense' else ((1-torch.eye(16))/15).expand(len(X),16,16)
            opt=torch.optim.Adam(m.parameters(),lr=.009)
            gen=np.random.default_rng(seed)
            start=time.perf_counter()
            for step in range(400):
                ix=gen.choice(np.flatnonzero(tr),192,replace=False)
                pred=m(x[ix],e[ix])
                loss=(pred-y[ix]).square().mean()
                opt.zero_grad();loss.backward();opt.step()
            with torch.no_grad():
                print(seed,'params',sum(p.numel() for p in m.parameters()),'sec',round(time.perf_counter()-start,3),'val',round(float((m(x[va],e[va])-y[va]).square().mean()),6),end=' ')
                report(label,m(x[te],e[te]).numpy())
                if label=='one':
                    report('shuffled',m(x[te],e[te][gen.permutation(te.sum())]).numpy())
    boot=np.random.default_rng(2026).integers(len(set(gid)),size=(10000,len(set(gid))))
    m={k:np.mean(v,axis=0,dtype=float) for k,v in metrics.items()}
    for key,v in m.items():
        d=(v-m['one']).mean(1)
        print('summary',key,*np.round(v.mean(0),6),round(v.mean(),6),'minus one',round(d.mean(),6),'interval',np.quantile(d[boot].mean(1),[.025,.975]))
if __name__=='__main__':run()

