"""Blockwise reader transfer. Estimate which stylistic differences actually split prior readers."""
from prose_sensor import *
from scipy.special import softmax
from scipy.linalg import solve
BUDGET=(0,1,5,15,30)
def label_task(data):
    assignments=[{}for _ in data]
    for r in rows('annotated_instances.csv'):
        if not r['instance_id'].isnumeric():continue
        i=int(r['instance_id'])
        assert r['displayed_text']==data[i]['text']
        key=hashbytes(('order-unrelated-to-score.'+r['user']).encode())
        assert key not in assignments[i]
        options=['Text A','Text B','I am not sure']
        flags=[1 if r['preference:::'+k] else 0 for k in options]
        assert sum(flags)==1
        assignments[i][key]=flags[0]-flags[1]
    roster=sorted({k for item in assignments for k in item})
    assert len(roster)==60 and all(len(item)==3 for item in assignments)
    y=np.zeros((len(data),60),dtype=np.int8)
    known=np.zeros_like(y,dtype=bool)
    for i,rec in enumerate(assignments):
        for who,v in rec.items():
            col=roster.index(who)
            y[i,col]=v
            known[i,col]=True
    assert (known.sum(0)==100).all()
    return known,y
def splits(data,mask):
    overlap=duplicate_sets(data)
    blocks=np.array([int(t['set_id'])for t in data])
    assert np.shape(blocks)==(2000,)
    order=lambda i:hashbytes(('few-reading-v1.'+str(i)).encode())
    for k in range(20):
        assignment=np.flatnonzero(blocks==k)
        test=np.flatnonzero(mask[assignment].any(0))
        assert len(test)==3 and mask[assignment][:,test].all()
        questions=sorted(assignment,key=order)
        context=set(questions[:30]);targets=questions[30:]
        skip=set.union(*(overlap[i]for i in targets))
        support=np.array([i for i in questions[:30]if i not in skip])
        train=np.array([i for i in np.flatnonzero(blocks!=k)if i not in skip])
        peers=np.flatnonzero(mask[train].any(0))
        assert len(peers)==57 and not mask[train][:,test].any()
        assert len(set(train)&(skip|set(targets)|context))==0
        assert len(set(support)&(skip|set(targets)))==0
        assert not set(test)&set(peers)
        yield k,train,test,peers,support,np.array(targets)
def public():
    pin=load(ROOT/'prose-sensors.json')
    assert pin['frozen']==freeze()and pin['digest']==sha(T/'public.npz')
    with np.load(T/'public.npz')as f:
        shape,content=f['visible'],f['pooled']
    return [shape,content[:,0],content[:,1]]
def convert(blocks,train):
    channels=[]
    for block in blocks:
        x=block.reshape(2000,2,-1)
        fit=x[train].reshape(-1,x.shape[-1])
        z=((x-fit.mean(0))/fit.std(0).clip(min=1.e-6)).clip(-5.,5.)
        diff=z[:,0]-z[:,1]
        scale=np.sqrt(np.mean(np.sum(diff[train]**2,1)))
        channels.append(diff/max(1.e-10,scale))
    return np.concatenate([a*np.sqrt(w) for a,w in zip(channels,(.4,.3,.3),strict=True)],1),channels[0]
def source_indicator(data):
    sources=sorted({t[k]for t in data for k in ('text1_source','text2_source')})
    return np.array([[int(t['text1_source']==s)-int(t['text2_source']==s)for s in sources]for t in data],dtype='d')
def ridge(x,y,reg):
    d=x.shape[1]
    return solve(x.T@x+reg*np.eye(d),x.T@y,assume_a='pos')
def shared(x,known,y,reg):
    certainty=known&(y!=0)
    use=certainty.sum(1)
    z=np.sqrt(use/3.)
    return ridge(x*z[:,None],y.sum(1)/use.clip(min=1)*z,reg)
def prior(x,known,y):
    # Every reader faced a different collection of tasks. Subtract the opinion
    # on exactly the same pair from their other two readers, then estimate spread.
    decisive=known&(y!=0)
    count=decisive.sum(1)
    delta=(y-y.sum(1,keepdims=True)/count[:,None].clip(min=1))*decisive
    # An opposing group contributes differences in its observed directions.
    influence=x.T@delta
    spread=np.sqrt(np.sum((x@influence)**2,0)/len(x))
    return influence/np.maximum(spread,.00001)*.45
def correct(locked,query,a,b,y):
    # Linear Gaussian conditional mean. Noise 4 in unit-norm base features.
    if len(y)==0:return query
    gain=solve(a@a.T+4*np.eye(len(y)),y-locked,assume_a='pos')
    return query+(b@a.T)@gain
def forecast(shape,roles,p,x,train,feedback,query,mask,fitting,history,seed):
    # No held labels or responses to the test tasks are parameters of this function.
    base=x@shared(x[train],mask,fitting,10.)
    appearance=shape@shared(shape[train],mask,fitting,10.)
    source=roles@shared(roles[train],mask,fitting,8.)
    factors=prior(x[train],mask,fitting)
    residual=x@factors
    # Scale the between-reader covariance to the average trace of the
    # generic kernel so the choice of direction is the intended difference.
    covariance=residual/max(1.e-10,float(np.mean((residual[train]**2).sum(1)))**.5)
    mixed=np.c_[x/np.sqrt(2.),covariance/np.sqrt(2.)]
    draw=np.random.default_rng(seed).permutation(factors.shape[1])[:50]
    interpreters=residual[:,draw]
    interpreters=interpreters-interpreters.mean(1,keepdims=True)
    predictors=base[:,None]+interpreters
    assert np.allclose(predictors.mean(1),base)
    main={}
    for j in range(3):
        targets={}
        for budget in BUDGET:
            obs=history[:budget,j]
            ids=feedback[:budget][obs!=0]
            vals=obs[obs!=0]
            result={}
            for name,basis in [('generic',x),('personal',mixed)]:
                result[name]=correct(base[ids],base[query],basis[ids],basis[query],vals)
                reverse=correct(base[ids],-base[query],basis[ids],-basis[query],vals)
                assert np.allclose(reverse,-result[name],atol=1.e-10)
            weights=softmax(-np.logaddexp(0,-1.35*predictors[ids]*vals[:,None]).sum(0))
            result['particles']=predictors[query]@weights
            if budget==0:
                assert all(np.allclose(score,base[query])for score in result.values())
            targets[budget]=result
        main[j]=targets
    pred={k:np.repeat(v[query,None],3,1)for k,v in dict(shared=base,style=appearance,
          producer=source,length=p).items()}
    pred['left']=np.ones((len(query),3))
    for b in BUDGET:
        for name in ('personal','generic','particles'):
            values=np.column_stack([main[j][b][name] for j in range(3)])
            pred[name+str(b)]=values
            if name=='personal':
                for offset in (1,2):pred['other'+str(offset)+'_'+str(b)]=np.roll(values,offset,axis=1)
    assert all(np.isfinite(v).all() for v in pred.values())
    return pred
def pins():
    return {f:sha(ROOT/f)for f in ('literary.md','prose_sensor.py','literary.py','prose_judge.py',
                            'prose-sensors.json','../resampling.py')}
def predict():
    put(ROOT/'literary-lock.json',pins())
    data=material()
    known,y=label_task(data)
    blocks=public()
    source=source_indicator(data)
    length=np.diff(-blocks[0][:,0].reshape(-1,2),axis=1).ravel()
    partial=[]
    for k,train,test,peers,feedback,query in splits(data,known):
        x,shape=convert(blocks,train)
        estimates=forecast(shape,source,length,x,train,feedback,query,known[train][:,peers],y[train][:,peers],
                 y[feedback][:,test],386011+k)
        partial.append((dict(k=k,query=query.tolist(),n=len(train),context=len(feedback)),estimates))
    targets=T/'predictions.npz'
    values={name:np.stack([p[name]for _,p in partial])for name in partial[0][1]}
    if targets.exists():
        with np.load(targets)as f:
            assert set(f.files)==set(values)
            for name,v in values.items():assert np.allclose(f[name],v,rtol=0,atol=1.e-10)
    else:np.savez(targets,**values)
    put(ROOT/'literary-forecast.json',dict(archive=sha(targets),sets=[info for info,_ in partial],
         models=list(values),lock=sha(ROOT/'literary-lock.json')))
    print('sealed',len(values),values['shared'].shape,flush=True)
if __name__=='__main__':
    assert __debug__
    predict()
