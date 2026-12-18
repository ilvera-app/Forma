"""Frozen inference and participant-permutation stress. Does not read evaluation targets."""
from learn import *
import simple

def cohorts():
    result={}
    for mode in MODES:
        ids=[pack(mode,s,88,24,8) for s in SEEDS if mode!='scrambled' or s==239]
        for name in ids:result[name]=[name]
        if len(ids)>1:result['all-'+mode]=ids
    for part in (1,2,4):
        names=[pack('joint',s,88,24,part)for s in SEEDS[:3]]
        for k in names:result[k]=[k]
        result['curve-'+str(part)]=names
    result['curve-8']=[pack('joint',s,88,24,8)for s in SEEDS[:3]]
    return result

def invert(b):
    pos=torch.arange(len(b['cmask']))[:,None]
    col=torch.arange(b['cmask'].shape[1])[None]
    size=b['cmask'].sum(1,keepdim=True)
    order=torch.where(col<size,size-1-col,col)
    out=dict(b)
    for k in ('tables','names','lengths','headers','edge','cmask'):out[k]=b[k][pos,order]
    out['adj']=b['adj'][pos[:,:,None],order[:,:,None],order[:,None,:]]
    return out,order

def mean(models,b):
    if len(models)==1:return tuple(v.double() for v in models[0](b))
    return tuple(torch.stack(v).double().mean(0) for v in zip(*(m(b)for m in models),strict=True))

def extract(values,tree,mask):
    roles,flags,e=best(values,tree)
    _,z=counts(values[0],values[1])
    q,ops=marginals(values,tree)
    joint=(e-z).exp()
    assert torch.allclose(logprob(values,roles,flags.double(),tree),e-z,rtol=1.e-6,atol=1.e-6)
    assert (joint>=0.).all()and(joint<=1.+1.e-10).all()
    assert (roles&~mask).sum()==0 and roles.any(1).all()
    return roles,flags,joint,ops

@torch.inference_mode()
def run(source,names,stress):
    setup=time.perf_counter()
    nets,trees=zip(*(sensor(k)for k in names))
    assert all(trees[0]==t for t in trees)
    start=time.perf_counter()
    cpu=time.process_time()
    timing=[];measure=[]
    drift=0.
    records=[None]*source.n
    for ids in source.batches():
        t=time.perf_counter()
        b=source.batch(ids)
        v=mean(nets,b)
        table,ops,conf,probs=extract(v,trees[0],b['cmask'])
        timing.append((time.perf_counter()-t,len(ids)))
        if stress:
            now=time.perf_counter()
            other,flip=invert(b)
            z=mean(nets,other)
            copy,signed,pr,pm=extract(z,trees[0],other['cmask'])
            moved=copy.gather(1,flip)
            drift=max(drift,float((pr-conf).abs().max()),float((pm-probs).abs().max()))
            measure.append(time.perf_counter()-now)
        for i,j in enumerate(ids):
            r=simple.proposed(torch.where(table[i])[0].tolist(),ops[i].tolist(),float(probs[i,-1]))
            r.update(p=float(conf[i]),marginals=probs[i].tolist())
            if stress:r.update(reordered=simple.proposed(torch.where(moved[i])[0].tolist(),signed[i].tolist(),float(pm[i,-1])))
            records[j]=r
    assert all(records)
    return records,dict(setup=start-setup,elapsed=time.perf_counter()-start,cpu=time.process_time()-cpu,
                        batches=sum(x for x,n in timing),reorder=sum(measure),peak_mib=psutil.Process().memory_info().peak_wset/2**20,
                        batch_amortized_ms=np.percentile([1000*x/n for x,n in timing],[50,95]).tolist(),worst_p_drift=drift)

def digest(split,tag,config,stage):
    meta=dict(dataset=sha(D/'population.json'),features=sha(path(split)/'manifest.json'),protocol=sha(D/'protocol.md'),
              source=sha(D/'forecast.py'),control=sha(D/'simple.py'),config=config,tag=tag,split=split,stage=stage,
              models={k:sha(D/(k+'.json')) for k in config},input=sha(RAW/(split+'-inputs.json')))
    return meta

def directory(split,stage):return RAW/('decisions-'+stage+'-'+split)
def saved(split,stage,key):return directory(split,stage)/(key+'.json')
def generate(split,stage,configs):
    if split=='test':
        from score import ensure_inputs
        ensure_inputs()
    root=directory(split,stage);root.mkdir(exist_ok=True)
    data=SetData(split)
    baseline=['lexical','nearest','linear']
    if not all(saved(split,stage,x).exists()for x in baseline):
        started=time.perf_counter()
        p=simple.run(split)
        cost=time.perf_counter()-started
        for key in baseline:
            tgt=saved(split,stage,key)
            if not tgt.exists():
                put(tgt,dict(info=digest(split,key,[],stage),time=dict(all_baselines=cost),records=p[key]))
        print('controls',len(p[key]),round(cost,3),flush=True)
    signatures={}
    for key,cfg in {**dict.fromkeys(baseline,[]),**configs}.items():
        tgt=saved(split,stage,key)
        meta=digest(split,key,cfg,stage)
        if not tgt.exists():
            records,t=run(data,cfg,(key.startswith('all-')or stage=='trial'))
            put(tgt,dict(info=meta,time=t,records=records))
            print(key,len(records),round(t['elapsed'],2),round(t['worst_p_drift'],7),flush=True)
        record=load(tgt)
        assert meta==record['info'] and len(record['records'])==data.n
        signatures[key]=sha(tgt)
    return signatures
def check(split,stage,configs,signatures):
    items={**dict.fromkeys(['lexical','nearest','linear'],[]),**configs}
    assert set(items)==set(signatures)
    for key,cfg in items.items():
        tgt=saved(split,stage,key)
        assert signatures[key]==sha(tgt)
        assert digest(split,key,cfg,stage)==load(tgt)['info']
if __name__=='__main__':
    assert __debug__ and sys.argv[1:] in (['trial'],['all'])
    stage=sys.argv[1]
    configs=cohorts()if stage=='all'else {k:[k]for k in [pack(m,239,88,24,8)for m in MODES] if (D/(k+'.json')).exists()}
    out=generate('dev',stage,configs)
    check('dev',stage,configs,out)
    put(D/('dev-'+stage+'.json'),dict(predictions=out,models=configs))
