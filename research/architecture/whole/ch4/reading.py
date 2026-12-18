"""Prediction only. Retrieve exposed wording, never labels. Calibration examples are excluded from fitting."""
from adapt import *
from collections import defaultdict
def questionset(p,limit):
    pool=[i for i,v in enumerate(p) if 1-v<=limit]
    return pool
def winner(p):
    assert len(p)==4 and min(p)>=0 and abs(sum(p)-1)<1.e-5
    k=int(np.argmax(p))
    return k if p[k]>=.80 else 0
def quantile(rows,alpha=.05):
    # Each group contributes its worst calibration score.
    grouped={}
    for key,s in rows:
        key=tuple(key)
        grouped[key]=max(s,grouped.get(key,0.0))
    n=len(grouped)
    k=math.ceil((n+1)*(1-alpha))
    return dict(n=n,rank=k,alpha=alpha,threshold=sorted(grouped.values())[k-1] if k<=n else 1.)
def question(p,limit):
    ix=questionset(p,limit)
    direct=winner(p)
    selected=direct if ix==[direct] else 0
    return dict(distribution=p,choices=ix,direct=direct,selective=selected)
def edge(j,k,d):
    return str(j)+('!' if d==2 else '')+ACTIONS[k-1]
def event_record(op,sign,effects,n,w,limit):
    # Source positions are token offsets into the original request before aliasing.
    details=[]
    direct=set()
    for i,k in enumerate(op[:w].argmax(1).tolist()):
        if not k:continue
        targets=sign[:n,i].argmax(1).tolist()
        details.append(dict(src=i,operation=ACTIONS[k-1],signs=targets))
        for j,d in enumerate(targets):
            if d:direct.add(edge(j,k,d))
    support={}
    sure=set()
    possible=set()
    empty=False
    for j in range(n):
        for k,t in enumerate(effects[j].tolist(),1):
            for d,p in enumerate(t,1):
                key=edge(j,k,d)
                can=1-p<=limit
                can_drop=p<=limit
                if can:possible.add(key)
                if can and not can_drop:sure.add(key)
                if not(can or can_drop):empty=True
                if can or p>=.01 or key in direct:support[key]=p
    conflicts=[x for x in sorted(direct) if '!' in x and x.replace('!','') in direct]
    closed=not empty and not conflicts and sure==possible==direct
    return dict(direct=sorted(direct),evidence=details,lower=sorted(sure),upper=sorted(possible),
                empty=empty,conflicts=conflicts,review=not closed,scores=support,permission=None)
def public(kind):
    loc=CACHE/('public-'+kind+'.json')
    assert load(ROOT/('index-'+kind+'.json'))['digest']==sha(loc)
    sources=load(loc)
    if kind=='acts':
        data=[]
        for names,f,text in sources:
            ts=words(text)
            seq,m=signed_words(names,f,ts)
            data.append((seq,len(names),f,m,[]))
        return data
    return [(words(text),None,None,None) for text in sources]

@torch.inference_mode()
def batchread(kind,records,models,tag):
    seq=[r[0] for r in records]
    ids,table=cache(tag,seq)
    if kind=='acts':t,d,sets,feats,count=tables(kind,records)
    ranked=torch.argsort(table['valid'][ids].sum(1))
    out=[None]*len(records)
    for ix in ranked.split(48):
        args=input_batch(ids[ix],table)
        if kind=='ask':
            ps=torch.stack([net(*args)[0].softmax(1) for net in models]).double().mean(0)
            for i,p in zip(ix.tolist(),ps.tolist()):out[i]=p
        else:
            forecasts=[net(*args,feats[ix]) for net in models]
            op=torch.stack([a.softmax(-1) for a,b in forecasts]).mean(0)
            sign=torch.stack([b.softmax(-1) for a,b in forecasts]).mean(0)
            who=(torch.arange(3)[None,:]<count[ix,None])
            valid=feats[ix,0,:op.shape[1],2]>0
            edges=torch.stack([signed_probs(a,b,who,valid) for a,b in forecasts]).mean(0)
            for j,i in enumerate(ix.tolist()):
                out[i]=(op[j],sign[j],edges[j],int(count[i]),len(seq[i]))
    if kind=='acts':return out,sets
    return out,None
def execute(kind,mode,seeds,tag='adapt',supplied=None):
    if supplied is not None:learn=supplied
    else:learn,_=material(kind)
    is_train=train_split(learn).tolist()
    fit={tuple(x[0]) for x,ok in zip(learn,is_train) if ok}
    if kind=='ask':fit.update(tuple(x[1]) for x,ok in zip(learn,is_train) if ok)
    reserve=[x for x,ok in zip(learn,is_train) if not ok]
    assert not fit.intersection(tuple(x[0]) for x in reserve)
    evaluation=public(kind)
    overlap=[i for i,x in enumerate(evaluation) if tuple(x[0]) in fit]
    verify()
    w=load_file(str(SENSOR/'model.safetensors'))
    states=[restore(kind,mode,s,w,tag) for s in seeds]
    del w
    for s in seeds:assert load(ROOT/(checkpoint(tag,kind,mode,s).stem+'.json'))['corpus']==batchkey(learn)
    calib,sets=batchread(kind,reserve,states,'hold-'+kind)
    if kind=='ask':
        scores=[(r[0],1-p[r[3]]) for r,p in zip(reserve,calib)]
    else:
        scores=[(r[0],float((p[2]-y).abs().max())) for r,p,y in zip(reserve,calib,sets)]
    q=quantile(scores)
    limit=q['threshold']
    result,_=batchread(kind,evaluation,states,'trial-'+kind)
    rows=[question(p,limit) if kind=='ask' else event_record(*p,limit) for p in result]
    label=tag+'-'+kind+'-'+mode+'-'+'-'.join(map(str,seeds))
    save(label,kind,rows,dict(quantile=q,overlap=overlap,weights=[sha(checkpoint(tag,kind,mode,s))for s in seeds]))
def save(label,kind,rows,metadata):
    path=CACHE/('predictions-'+label+'.json')
    put(path,rows)
    pin=dict(metadata=metadata,kind=kind,count=len(rows),label=label,predictions=sha(path),input=sha(CACHE/('public-'+kind+'.json')),
             code={key:sha(ROOT/key)for key in ('reading.py','audit_language.py','panels.py')})
    put(ROOT/('forecast-'+label+'.json'),pin)
    print(label,len(rows),'threshold',metadata.get('quantile'),'overlap',len(metadata.get('overlap',[])),flush=True)
if __name__=='__main__':
    assert __debug__
    execute(sys.argv[1],sys.argv[2],list(map(int,sys.argv[3:])))
