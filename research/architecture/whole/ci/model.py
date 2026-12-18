"""Frozen shared effect forecast and matched controls. Only fit projects enter optimization."""
import os
for k in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[k]='2'
from views import D,RAW,DATA,VIEWS,START,WIDTH,load,put,sha
from evaluation import practice,cuts
import numpy as np
from scipy.special import expit,logit
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
import json,time,sys,pickle,math,psutil
from collections import Counter
import torch
from torch import nn
import torch.nn.functional as F
torch.set_num_threads(2)
torch.set_num_interop_threads(1)
torch.use_deterministic_algorithms(True)

def blocks(name):
    path=VIEWS/name
    v=load(path/'view.json')
    assert v['project']==name and v['source']==sha(DATA/name/'source.json')
    for b in v['blocks']:
        f=path/(str(b['start'])+'.npy')
        assert b['digest']==sha(f)
        x=np.load(f,mmap_mode='r',allow_pickle=False)
        assert len(x)==b['rows'] and x.shape[1]==len(v['fields'])
        yield v['fields'],b,x

def extract(name,indices):
    out=[]
    base=0
    for keys,b,a in blocks(name):
        start,end=np.searchsorted(indices,[base,base+len(a)])
        out.append(a[indices[start:end]-base])
        base+=len(a)
    results=np.concatenate(out)
    assert len(results)==len(indices)
    return keys,results

def sample(fraction=1,seed=21851):
    data=[]
    for project in load(D/'bundles.json')['fit']:
        jobs,o,r,y=practice(project)
        if not len(jobs):continue
        rng=np.random.default_rng(seed)
        chosen=set(rng.permutation(len(jobs))[:max(1,int(len(jobs)*fraction))])
        negs=[];pos=[];weights=[]
        for i,(l,u) in enumerate(zip(o,o[1:])):
            if i not in chosen:continue
            bad=np.flatnonzero(y[l:u])+l
            good=np.flatnonzero(y[l:u]==0)+l
            size=min(len(good),32)
            if size:
                negs.extend(rng.choice(good,size,replace=False))
                weights.extend([len(good)/size/(u-l)]*size)
            for k in bad:
                negs.append(k)
                weights.append(1./(u-l))
            if len(bad) and len(good):
                n=min(128,12*len(bad))
                pos.extend(zip(rng.choice(bad,n),rng.choice(good,n),strict=True))
        ix=np.array(negs,int)
        w=np.array(weights)
        order=ix.argsort()
        # Duplicates removed before extracting views. Training pairs point to the exact same vectors.
        a,b,g=cuts(jobs,o,r,y)
        valid=np.array([i in chosen and i+1 in chosen for i in g],bool)
        inv=np.stack([a[valid],b[valid]],axis=1)
        pair=np.array(pos,dtype=int).reshape(-1,2)
        union=np.unique(np.concatenate([ix,inv.ravel(),pair.ravel()]))
        keys,x=extract(project,union)
        data.append((x,y[union].astype('f'),np.searchsorted(union,ix[order]),w[order]/w.sum(),
                     np.searchsorted(union,pair),np.searchsorted(union,inv)))
    starts=np.cumsum([0]+[len(x[0]) for x in data])
    def concatenate(k,shift=False):return np.concatenate([d[k]+(starts[i] if shift else 0) for i,d in enumerate(data)])
    x,y,index,w=concatenate(0),concatenate(1),concatenate(2,True),concatenate(3)
    pairs,inverse=concatenate(4,True),concatenate(5,True)
    assert all((y[p[:,0]]==1).all() and (y[p[:,1]]==0).all() for p in (pairs,inverse))
    return dict(x=x,y=y,index=index,w=w/(w.mean()),pairs=pairs,inverse=inverse,keys=keys)

def observe(x,keys):
    col=lambda name:x[:,keys.index(name)]
    base=np.clip(col('base_rate'),.0002,.7)
    prior=(col('all_f')+5*base)/(col('all_n')+5)
    recent=(col('decay120_f')+3*prior)/(col('decay120_n')+3.)
    offset=np.clip(recent,1.e-6,1-1.e-6)
    return offset

def features(x,keys):
    # Same transform on every project. No raw class name, duration, current test order or outcome.
    masks=np.array([k.endswith(('_jac','_share','_support','_broken','_count','_rate','_shrunk',
                '_mean_freq','_unfamiliar','_sim_f','_post','_shift','_volume','_n','_f','_hits','_seen','_peak'))
                or k in ('conditional','fractional','solo','since_last','since_bad') for k in keys])
    a=x.copy()
    scale=np.where(np.array([k.endswith(('_share','_rate','_post','_shrunk','_shift','_broken')) for k in keys]),100.,1.)
    z=a[:,masks]*scale[masks]
    a[:,masks]=(np.sign(z)*np.log1p(np.abs(z))).astype('f')
    return a

def controls(x,keys):
    col=lambda k:x[:,keys.index(k)]
    p=observe(x,keys)
    rate=col('all_rate')
    return dict(random=np.full(len(x),.5,dtype='f'),historical=rate,most_recent=col('last_fail'),
                recency=col('decay10_rate'),smoothed=p,
                change_count=col('path_raw_count'),conditional=col('conditional'),
                proximity=col('path_sim_rate'),spelling=col('core_hits')+.2*col('word_jac')+.1*col('context_jac'),
                context=col('context_jac'),size=col('path_volume'))

class Energy(nn.Module):
    """Two summands let a status prior differ from a change-specific correction."""
    def __init__(self,width,bound,history_only=False):
        super().__init__()
        self.bound=bound
        self.history_only=history_only
        self.base=nn.Sequential(nn.Linear(bound,24),nn.SiLU(),nn.Dropout(.10),nn.Linear(24,1))
        self.quality=nn.Sequential(nn.Linear(width-bound,36),nn.SiLU(),nn.Dropout(.15),nn.Linear(36,16),nn.SiLU())
        self.gate=nn.Linear(bound,16)
        self.delta=nn.Linear(16,1)
    def forward(self,x,offset):
        before=x[:,:self.bound]
        status=self.base(before).flatten()
        if self.history_only:return status+offset
        latent=self.quality(x[:,self.bound:])*(.5+self.gate(before).sigmoid())
        return status+self.delta(latent).flatten()+offset

def train_net(sample,z,seed,mode,epochs=12):
    torch.manual_seed(seed)
    x=torch.from_numpy(z)
    offset=torch.from_numpy(logit(observe(sample['x'],sample['keys'])).astype('f'))
    y=torch.from_numpy(sample['y'])
    selected=torch.from_numpy(sample['index'])
    w=torch.from_numpy(sample['w'].astype('f'))
    matching=torch.from_numpy(sample['pairs'])
    model=Energy(z.shape[1],sample['keys'].index('roster_count'),mode=='history')
    if mode=='shuffled':
        y=y.clone()
        y[selected]=y[selected[torch.randperm(len(selected))]]
        matching=matching.clone()
        flip=torch.rand(len(matching))<.5
        matching[flip]=matching[flip].flip(1)
    opt=torch.optim.AdamW(model.parameters(),lr=.002,weight_decay=.015)
    trace=[]
    for epoch in range(epochs):
        if epoch==epochs-3:opt.param_groups[0]['lr']=.0006
        batches=torch.randperm(len(selected)).split(1024)
        scores=[]
        for take in batches:
            i=selected[take]
            def energy(a):return model(x[a],offset[a])
            bce=(F.binary_cross_entropy_with_logits(energy(i),y[i],reduction='none')*w[take]).mean()
            pair=matching[torch.randint(len(matching),(192,))]
            dif=energy(pair.flatten()).reshape(-1,2)
            rank=F.softplus(dif[:,1]-dif[:,0]).mean()
            loss=bce+(0 if mode=='no_rank' else .08)*rank
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),2)
            opt.step()
            scores.append([float(bce.detach()),float(rank.detach())])
        trace.append(np.mean(scores,axis=0).tolist())
    return model.eval(),trace

def fit(data,seeds,all_controls=True,epochs=12):
    x=data['x']; y=data['y']; idx=data['index']; w=data['w']
    keys=data['keys']
    transformed=features(x,keys)
    scaler=StandardScaler().fit(transformed[idx],sample_weight=w)
    z=np.clip(scaler.transform(transformed),-5,5)
    networks={}
    traces={}
    for mode in ('shared','history','shuffled','no_rank') if all_controls else ('shared',):
        networks[mode]=[]
        traces[mode]=[]
        for s in seeds:
            net,trace=train_net(data,z,s,mode,epochs=epochs)
            networks[mode].append(net)
            traces[mode].append(trace)
    trees={}
    linear={}
    if all_controls:
        for name,width in [('tree',len(keys)),('time_tree',keys.index('roster_count'))]:
            model=HistGradientBoostingClassifier(learning_rate=.07,max_iter=85,max_leaf_nodes=9,
                         min_samples_leaf=40,l2_regularization=1.5,random_state=29055,early_stopping=False)
            model.fit(x[idx,:width],y[idx],sample_weight=w)
            trees[name]=model
        for name in ('pairs','inverse'):
            a,b=data[name].T
            delta=z[a]-z[b]
            # Share the same rows, no intercept, alternating orientation independent of task labels.
            both=np.vstack([delta,-delta])
            labels=np.repeat([1,0],len(delta))
            linear[name]=LogisticRegression(C=.025,fit_intercept=False,max_iter=300,tol=1.e-6).fit(both,labels)
    return dict(networks=networks,trees=trees,linear=linear,scaler=scaler,keys=keys),traces

@torch.inference_mode()
def predict(model,x,keys):
    assert keys==model['keys']
    out=controls(x,keys)
    a=features(x,keys)
    z=np.clip(model['scaler'].transform(a),-5,5)
    offset=torch.from_numpy(logit(observe(x,keys)).astype('f'))
    for mode,nets in model['networks'].items():
        predictions=[net(torch.from_numpy(z),offset).sigmoid().numpy() for net in nets]
        out[mode]=np.mean(predictions,axis=0)
        if mode=='shared':
            for j,p in enumerate(predictions):out[f'seed{j}']=p
    for name,obj in model['linear'].items():
        out[name]=obj.decision_function(z).astype('f')
    for name,est in model['trees'].items():
        out[name]=est.predict_proba(x[:,:est.n_features_in_])[:,1].astype('f')
    for name,val in out.items():assert val.shape==(len(z),) and np.isfinite(val).all(),name
    return out

def forecast(model,project):
    out=defaultdict(list)
    for keys,b,x in blocks(project):
        for start in range(0,len(x),8192):
            for name,value in predict(model,x[start:start+8192],keys).items():out[name].append(value)
    return {k:np.concatenate(seq) for k,seq in out.items()}

from collections import defaultdict
PROBABILITIES={'historical','most_recent','recency','smoothed','tree','time_tree','shared','no_rank','history','shuffled'}
SEEDS=[151,293,406,685,809]
