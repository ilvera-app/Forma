"""Rank a set of alternatives. A test choice is never a feature of that choice."""
from read_release import *
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import ExtraTreesRegressor
from scipy.spatial.distance import cdist
from scipy.linalg import solve
from functools import lru_cache
import itertools
TRACKS=['aesthetics','descriptions']
VISUAL=['palette','shapes','detail','spatial']

def records(part):return load(RAW/(part+'-cases.json'))
def training(part='fit'):
    if part!='fit':raise ValueError('only training ratings')
    return load(RAW/(part+'-grades.json'))
def pack(cases,track):
    # Input order is determined by the image content check values, independent of presentation and grade.
    group={}
    for i,r in enumerate(cases):
        if r['track']!=track:continue
        key=tuple(r['choices'])
        if key not in group:group[key]=dict(prompt=r['prompt'],ids=key,cluster=r['cluster'],entries={})
        z=group[key]
        assert z['cluster']==r['cluster'] and len(key)==len(set(key))==4
        bucket=z['entries'].setdefault(r['axis'],{})
        assert r['who'] not in bucket
        bucket[r['who']]=i
    return list(group.values())

def cube(groups,grades,axis,owners):
    ids=[];y=[];rows=[]
    for j,g in enumerate(groups):
        if axis not in g['entries']:continue
        lookup=g['entries'][axis]
        assert set(lookup)==set(owners)
        current=np.stack([grades[lookup[person]]for person in owners],axis=1)
        assert np.all(np.sort(current,axis=0)==np.arange(1,5)[:,None])
        ids.append(j)
        rows.extend(range(j*4,j*4+4))
        y.append(2.5-current)
    return np.array(ids),np.asarray(rows),np.vstack(y)

@lru_cache(maxsize=1)
def storage():
    paths=load(RAW/'assets.json')
    keys=load(D/'features.json')['data']
    w={}
    for k in VISUAL+['technical']:
        f=RAW/(k+'.npy')
        assert sha(f)==keys[k]['digest']
        w[k]=np.load(f,allow_pickle=False)
    return paths,w

def features(groups,which):
    paths,x=storage()
    pos=[paths[z]['index'] for g in groups for z in g['ids']]
    return np.stack(x[which][pos]).astype(float)

def center(x):
    y=x.reshape(-1,4,*x.shape[1:])
    return (y-y.mean(1,keepdims=True)).reshape(x.shape)
def scale(x,z):
    mu=x.mean(0)
    s=x.std(0).clip(min=1.e-6)
    return [((a-mu)/s).clip(-4.,4.) for a in (x,z)]

def representation(fit,query,pieces):
    a=[];b=[];dist=[];ref=[]
    for name in pieces:
        x,z=scale(features(fit,name),features(query,name))
        weight=(x.shape[1]*len(pieces))**-.5
        a.append(center(x)*weight);b.append(center(z)*weight)
        dist.append(z*weight)
        ref.append(x*weight)
    return np.hstack(a),np.hstack(b),np.hstack(ref),np.hstack(dist)

def similarity(fit,query):
    read=TfidfVectorizer(ngram_range=(1,2),min_df=2,sublinear_tf=True)
    a=read.fit_transform([g['prompt']for g in fit])
    b=read.transform([g['prompt']for g in query])
    return [(x@a.T).toarray().repeat(4,axis=0).repeat(4,axis=1) for x in (a,b)]

def kernels(a,b,similar):
    out=[]
    for x,m in zip((a,b),similar):
        linear=x@a.T
        rbf=np.exp(-.6*cdist(x,a,metric='sqeuclidean'))
        k=(.6*linear+.4*rbf)*(.75+.25*m)
        out.append(center(center(k).T).T)
    return tuple(out)
def ridge(pair,rows,y,reg=.65):
    a,b=pair
    k=a[np.ix_(rows,rows)]
    params=solve((k+k.T)*.5+reg*np.eye(len(k)),y,assume_a='pos')
    return b[:,rows]@params
def trees(a,b,rows,y):
    return center(ExtraTreesRegressor(n_estimators=144,min_samples_leaf=6,max_features=.12,
                      n_jobs=1,random_state=2905).fit(a[rows],y).predict(b))

def source(groups,all_names):
    parties=load(RAW/'popularity.json')
    return np.array([[parties[key]['source']==name for name in all_names]for g in groups for key in g['ids']],float)
def decode_source(fit,test,a,b):
    parties=load(RAW/'popularity.json')
    names=sorted({parties[s]['source']for g in fit for s in g['ids']})
    old=source(fit,names)
    assert np.all(old.sum(0)==len(fit))
    bot=solve(a@a.T+.5*np.eye(len(a)),old,assume_a='pos')
    predicted=(b@a.T@bot).argmax(1)
    return names,old,predicted
def filtered(x,z,onehot):
    means=onehot.T@x/onehot.sum(0)[:,None]
    basis,k,_=np.linalg.svd(means.T,full_matrices=False)
    u=basis[:,k>1.e-7]
    return [v-(v@u)@u.T for v in (x,z)]

def forecast_track(fit,test,grades,portion=8):
    assert set(r['cluster']for r in fit).isdisjoint(r['cluster']for r in test)
    if portion!=8:
        keys=sorted(set(r['cluster']for r in fit),key=lambda j:hashlib.sha256(('scale'+str(j)).encode()).hexdigest())
        selected=set(keys[:max(1,len(keys)*portion//8)])
        fit=[r for r in fit if r['cluster']in selected]
    owners=sorted({w for z in fit for p in z['entries'].values()for w in p})
    assert len(owners)==5
    axes=sorted(set().union(*(s['entries'].keys()for s in fit)))
    assert 'preference'in axes
    sim=similarity(fit,test)
    a,b,raw,target=representation(fit,test,VISUAL)
    basic=kernels(a,b,sim)
    c,e,*_=representation(fit,test,['technical'])
    tech=kernels(c,e,sim)
    conventional=-np.linalg.norm(target-np.median(raw,axis=0),axis=-1)[:,None]
    outputs={}
    populations={}
    truth={}
    for axis in axes:
        ids,rows,y=cube(fit,grades,axis,owners)
        p=y.mean(1,keepdims=True)
        predictions=ridge(basic,rows,p)
        populations[axis]=predictions
        truth[axis]=rows,y
        own=ridge(basic,rows,y-p,.65)
        outputs[axis]=dict(pooled=predictions,personal=predictions+own,swapped=predictions+np.roll(own,1,1),
                          small=predictions+.35*own,large=predictions+2.*own,convention=conventional)
        if axis=='preference'and portion==8:
            shuffled=p.reshape(-1,4)
            seq=np.random.default_rng(2167)
            shuffled_labels=np.array([seq.permutation(g)for g in shuffled]).reshape(-1,1)
            outputs[axis].update(technical=ridge(tech,rows,p),randomized=ridge(basic,rows,shuffled_labels),
                    independent=trees(a,b,rows,p.ravel())[:,None],constant=np.zeros_like(predictions))
    if portion==8:
        # Learn a common direction from responses available on every axis in the fitting split.
        complete=sorted(set.intersection(*(set(r.tolist())for r,y in truth.values())))
        mat=np.stack([y[np.searchsorted(r,complete)].mean(1) for r,y in truth.values()],1)
        _,_,vt=np.linalg.svd(mat,full_matrices=False)
        common=vt[0]*np.sign(vt[0,axes.index('preference')])
        common=common/max(abs(common.sum()),1.e-6)
        share=np.stack(list(populations.values()),axis=2)@common
        for axis,predictions in outputs.items():
            same=predictions['pooled']
            personal=predictions['personal']-same
            mixed=.5*(share+same)
            predictions.update(shared=share,joint=mixed,remember=mixed+.5*personal,
                              other=mixed+.5*np.roll(personal,1,1))
        names,known,decoded=decode_source(fit,test,a,b)
        hidden=kernels(*filtered(a,b,known),sim)
        sources=source(test,names)
        for axis,params in outputs.items():
            r,y=truth[axis]
            prior=known[r].T@y/known[r].sum(0)[:,None]
            pop=sources@prior
            params.update(popular=pop.mean(1,keepdims=True),individual_popular=pop,
                          source_removed=ridge(hidden,r,y.mean(1,keepdims=True)))
    results={}
    for idx,group in enumerate(test):
        for axis,by in group['entries'].items():
            for owner,case in by.items():
                col=owners.index(owner)
                cells=range(idx*4,idx*4+4)
                row={k:v[cells,col if v.shape[1]>1 else 0].tolist() for k,v in outputs[axis].items()}
                results[case]=row
    identified=None
    if portion==8:
        identified=[dict(image=s,prediction=names[int(decoded[4*i+j])])for i,g in enumerate(test)for j,s in enumerate(g['ids'])]
    return results,identified

def predict(part):
    before=records('fit')
    ratings=training()
    after=records(part)
    out={}
    probe={}
    for track in TRACKS:
        f=pack(before,track);t=pack(after,track)
        full,probe[track]=forecast_track(f,t,ratings)
        for n in (1,2,4):
            candidate,_=forecast_track(f,t,ratings,n)
            for i,v in candidate.items():full[i]['portion'+str(n)]=v['personal']
        assert not out.keys()&full.keys()
        out.update(full)
    assert sorted(out)==list(range(len(after)))
    return dict(predictions=[out[i] for i in range(len(after))],identifier=probe)
