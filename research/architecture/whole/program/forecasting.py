"""A common inference-only path for controls, new readers and bounded learning candidates."""
from rounds import reader,Signals
from learn import Reader,C,Data,torch,tensors,decode,asprogram,partition,manifest,time,RAW,D,load,put,sha,np,psutil
from records import unlabelled,signature,naive
from exact import top
from inquiry import Book
from impact import Interventions
from witness import Unsupported,parse,Physical,near
import math,sys,hashlib,json
from collections import Counter
import pupil

def models(ids):
    entries=[]
    for name in ids:
        if name.startswith('rounds-'):
            net=reader(name)
        elif name.startswith('student-'):
            _,seed,arm=name.split('-')
            net=pupil.student(int(seed),arm)
        else:
            report=load(D/(name+'.json'))
            state=C/name/'best.pt'
            assert report['inputs']==manifest()and report['selected_hash']==sha(state)
            body=torch.load(state,weights_only=True,map_location='cpu')
            assert body['inputs']==report['inputs']and body['id']==name
            net=Reader(name.split('-')[0]);net.load_state_dict(body['model'])
        entries.append(net.eval())
    return entries

def scores(group,b,first=False):
    chunks=[]
    for net in group:
        y=net(b)
        if isinstance(net,Reader):chunks.append(y)
        else:chunks.append(y[0 if first else 1])
    if len(chunks)==1:return chunks[0]
    return tuple(torch.stack(v).double().mean(0) for v in zip(*chunks))

def features(d,models):
    modes={n.mode for n in models if not isinstance(n,Reader)}
    if not modes:return d
    if len(modes)!=1:raise ValueError('incompatible ablation inputs')
    return Signals(d,next(iter(modes)))

def permutation(b):
    pos=torch.arange(len(b['cmask']))[:,None]
    order=torch.arange(b['cmask'].shape[1])[None]
    n=b['cmask'].sum(1,keepdim=True)
    flipped=torch.where(order<n,n-order-1,order)
    out=dict(b)
    for k in ('c','cmask','hid','hmask','edge','field','ccontext'):
        if k in b:out[k]=b[k][pos,flipped]
    ptr=b['ptr'].clone()
    pointer=torch.where(b['vmask'],n-1-ptr[:,:,0],n)
    vt=pointer.argsort(dim=1,stable=True)
    ptr[:,:,0]=torch.where(b['vmask'],pointer,0)
    out['ptr']=ptr[pos,vt]
    for k in ('v','vmask','literal'):
        if k in b:out[k]=b[k][pos,vt]
    if 'cases'in b:
        out['cases']=b['cases'].gather(2,vt[:,None].expand(-1,b['cases'].shape[1],-1))
    return out,flipped,vt

def revert(encoded,flip,vt):
    x=encoded.clone()
    i=torch.arange(len(x))
    x[:,0]=6*flip[i,x[:,0]//6]+x[:,0]%6
    cols=x[:,2:].clone();j=cols.clamp(min=0)
    x[:,2:]=torch.where(cols<0,-1,vt[i[:,None],j//3]*3+j%3)
    return x

def code(target,terms):return [target,len(terms),*terms,*([-1]*(4-len(terms)))]
def extract(scores,b,i,c,v):
    findings=top(scores,b['ptr'],c,v,i)
    return [(e,code(target,terms))for e,target,terms in findings]

@torch.inference_mode()
def propose(d,ids,alternatives=False,first=False,subset=None,batch_size=128):
    setup=time.perf_counter()
    nets=models(ids)
    source=features(d,nets)
    chosen=np.arange(d.n)if subset is None else np.asarray(subset)
    size=8 if alternatives else 1
    proposals=np.full((d.n,size,6),-1,dtype='i')
    moved=np.full((d.n,6),-1,dtype='i')
    logw=np.full((d.n,size),-np.inf,dtype='d')
    begin=time.perf_counter()
    cpu=time.process_time()
    times=[];extra=[];drift=[];tie=0
    for part in d.batches(chosen,size=batch_size):
        t=time.perf_counter()
        b=tensors(source.batch(part))
        s=scores(nets,b,first)
        y,raw=decode(s,b)
        z=partition(tuple(x.double()for x in s),b)
        proposals[part,0]=y.numpy()
        logw[part,0]=(raw.double()-z).numpy()
        times.append((time.perf_counter()-t,len(part)))
        if alternatives:
            t=time.perf_counter()
            other,a,v=permutation(b)
            u=scores(nets,other,first)
            best_y,_=decode(u,other)
            moved[part]=revert(best_y,a,v).numpy()
            rows=torch.arange(len(part))[:,None]
            change=[(s[0][rows,a]-u[0]).abs().max(),(s[1][rows,v]-u[1]).abs().max(),(s[2]-u[2]).abs().max()]
            drift.append(max(map(float,change)))
            for i,j in enumerate(part):
                count=d.widths['c'][j];values=d.widths['v'][j]
                f=extract(s,b,i,count,values)
                other_f=extract(u,other,i,count,values)
                if f[0][1][:2]!=y[i,:2].tolist() or sorted(f[0][1][2:])!=sorted(y[i,2:].tolist()):
                    assert abs(f[0][0]-float(raw[i]))<1.e-3
                    tie+=1
                for rank,(q,k) in enumerate(f):
                    proposals[j,rank]=k
                    logw[j,rank]=q-float(z[i])
                cal=other_f[0][1]
                target=6*int(a[i,cal[0]//6])+cal[0]%6
                ops=[int(v[i,q//3])*3+q%3 for q in cal[2:]if q>=0]
                moved[j]=code(target,ops)
            extra.append(time.perf_counter()-t)
    assert np.all(proposals[chosen,0,0]>=0)and np.max(logw[chosen])<1.e-3
    if alternatives:assert np.max(np.exp(logw[chosen]).sum(1))<1.+1.e-4
    perf=dict(setup_s=begin-setup,wall_s=time.perf_counter()-begin,cpu_s=time.process_time()-cpu,
              batched_s=sum(t for t,n in times),other_s=sum(extra),examples=len(chosen),
              peak_mib=psutil.Process().memory_info().peak_wset/2**20,top_ties=tie,score_drift=max(drift,default=0.),
              per_observation_in_batch_ms=np.quantile([1000.*t/n for t,n in times],[.5,.95]).tolist())
    return dict(code=proposals,logp=logw,moved=moved),perf

def proposals(d,pred,j):
    return [asprogram(d,j,row)for row in pred['code'][j] if row[0]>=0]
def inquire(table,entries,logp,j):
    return Book(table['types'],entries,np.exp(logp[:len(entries)]).tolist(),5411+int(j))

def precompute(d,pred,subset=None):
    questions,tables=unlabelled(d.split)
    ix=range(d.n) if subset is None else subset
    lock={}
    valid=Counter()
    now=time.perf_counter()
    for j in ix:
        record=questions[j]
        table=tables[record['table']]
        items=proposals(d,pred,j)
        try:
            book=inquire(table,items,pred['logp'][j],j)
            decision=book.digest()
            valid['books']+=1
        except Unsupported:decision=None
        effects,views=[],[]
        try:world=Interventions(table)
        except Unsupported:world=None
        for plan in items:
            try:
                if world is None:raise Unsupported('unmeasured')
                outcomes=world.answer(plan)
                impact=world.predict(plan)
                name=hashlib.sha256(json.dumps(outcomes,ensure_ascii=True,allow_nan=False).encode()).hexdigest()
            except Unsupported:name=impact=None
            views.append(name)
            effects.append(impact)
        lock[str(j)]=dict(id=record['id'],book=decision,effects=effects,outputs=views)
        valid['rows']+=int(world is not None)
        valid['measurements']+=int(effects[0]is not None)
    print('precomputed',dict(valid),round(time.perf_counter()-now,2),flush=True)
    return lock

def save_forecast(path,pred):
    if path.exists():
        with np.load(path,allow_pickle=False)as data:
            assert set(data.files)==set(pred)
            for k,v in pred.items():assert np.array_equal(data[k],v)
    else:
        tmp=path.with_suffix('.partial')
        with tmp.open('wb')as f:np.savez(f,**pred)
        tmp.replace(path)
    return sha(path)
def restore(path):
    with np.load(path,allow_pickle=False)as d:return {k:d[k] for k in d.files}
def development(tag,ids,number=None):
    d=Data('dev')
    idx=np.arange(d.n)if number is None else np.random.default_rng(2166).permutation(d.n)[:number]
    path=RAW/(tag+'-dev.npz')
    meta=RAW/(tag+'-dev-meta.json')
    if not meta.exists():
        x,t=propose(d,ids,True,subset=idx)
        key=save_forecast(path,x)
        put(meta,dict(names=ids,forecasts=key,timing=t,selection=idx.tolist(),source=sha(D/'forecasting.py')))
        print(tag,t,flush=True)
    status=load(meta)
    assert status['names']==ids and status['source']==sha(D/'forecasting.py')and status['forecasts']==sha(path)
    fp=precompute(d,restore(path),idx)
    put(RAW/(tag+'-dev-probes.json'),fp)
if __name__=='__main__':
    assert __debug__
    development(sys.argv[1],sys.argv[3:],int(sys.argv[2]) or None)
