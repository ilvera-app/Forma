"""A stricter source-level recheck of all literary choices after the initial test."""
from literary import *
from resampling import comparisons
def documents(t):
    out=set()
    for j in ('1','2'):
        stem='text'+j
        domain=t[stem+'_source'].removeprefix('llm_')
        name=t[stem+'_id'].removeprefix('llm_')
        assert domain in ('gutenberg','sterman','writingprompt','poetry','tell-me-a-story')
        if domain in ('gutenberg','sterman','writingprompt'):
            name=re.sub('_[0-9]+$','',name)
        out.add((domain,name))
    return out
def clean(block,rows,keys):
    held=set.union(*(keys[i]for i in block))
    use=np.array([i for i in rows if keys[i].isdisjoint(held)],dtype=int)
    assert all(not(keys[i]&held)for i in use)
    return use
def setup():
    assert pins()==load(ROOT/'literary-lock.json')
    data=material()
    known,y=label_task(data)
    blocks=public()
    source=source_indicator(data)
    length=np.diff(-blocks[0][:,0].reshape(-1,2),axis=1).ravel()
    keys=[documents(t)for t in data]
    assert all(keys)
    for k,train,test,peers,feedback,query in splits(data,known):
        fit=clean(query,train,keys)
        context=clean(query,feedback,keys)
        x,shape=convert(blocks,fit)
        yield k,fit,test,peers,context,query,known,y,shape,source,length,x
def run():
    config=dict(design=sha(ROOT/'literary-purge.md'),algorithm=sha(Path(__file__)),
        previous=sha(ROOT/'literary-results.json'),forecast=sha(ROOT/'literary-forecast.json'))
    put(ROOT/'purge-writing-lock.json',config)
    out=[];audit=[];worst=0.
    for k,fit,test,peers,context,query,known,y,shape,source,length,x in setup():
        yield_est=lambda direction:forecast(direction*shape,direction*source,direction*length,direction*x,fit,context,
                query,known[fit][:,peers],direction*y[fit][:,peers],direction*y[context][:,test],386011+k)
        f=yield_est(1)
        other=yield_est(-1)
        for key in f:
            if key=='left':continue
            worst=max(worst,float(np.max(abs(f[key]+other[key]))))
        out.append(f)
        audit.append(dict(k=k,fit=len(fit),questions=len(context),test=len(query)))
    assert worst<1.e-9
    path=T/'strict.npz'
    values={name:np.stack([p[name]for p in out]) for name in out[0]}
    if path.exists():
        with np.load(path)as z:
            assert set(z.files)==set(values)
            for k,v in values.items():assert np.allclose(z[k],v)
    else:np.savez(path,**values)
    put(ROOT/'purge-writing-forecast.json',dict(inputs=sha(ROOT/'purge-writing-lock.json'),digests=sha(path),folds=audit,reverse_error=worst))
def grade():
    assert sha(Path(__file__))==load(ROOT/'purge-writing-lock.json')['algorithm']
    path=T/'strict.npz'
    assert sha(path)==load(ROOT/'purge-writing-forecast.json')['digests']
    with np.load(path)as z:predictions={k:v.copy()for k,v in z.items()}
    y=np.stack([labels[testcases][:,people] for _,_,people,_,_,testcases,_,labels,*_ in setup()])
    separated=((y.min(2)<0)&(y.max(2)>0))[:,:,None]
    groups=np.broadcast_to(np.arange(20)[:,None,None],y.shape)
    out={}
    for tag,q in [('all',y!=0),('divided',(y!=0)&separated)]:
        hit={k:.5*(1+np.sign(v[q].round(10))*y[q])for k,v in predictions.items() if k in ('personal30','shared','generic30','other1_30','other2_30','particles30')}
        hit['switched']=.5*(hit.pop('other1_30')+hit.pop('other2_30'))
        analysis={**hit,**{'vs_'+k:hit['personal30']-v for k,v in hit.items()if k!='personal30'}}
        out[tag]=comparisons(analysis,groups[q])
        print(tag,{k:round(v['mean'],5)for k,v in out[tag].items()},flush=True)
    put(ROOT/'purge-writing-results.json',dict(scores=out,source=sha(ROOT/'purge-writing-forecast.json'),exposed=True,permission=None))
if __name__=='__main__':
    assert __debug__
    for cmd in sys.argv[1:]:{'predict':run,'grade':grade}[cmd]()
