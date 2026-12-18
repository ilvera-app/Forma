"""Acquisition from neural observations alone. No access to published program targets."""
from geometry import *
import lesson,psutil
from records import unlabelled
CACHE=RAW/'geometry'
CACHE.mkdir(exist_ok=True)
def source(seed):
    a=load(D/'geometry-check.json')
    assert a['source']==sha(D/'geometry.py')and a['proposal']==sha(D/'practice-geometry.md')
    return dict(predecessor=lesson.base_pins(seed),check=sha(D/'geometry-check.json'),selector=sha(D/'influence.py'),
               previous=sha(lesson.ROOT/(str(seed)+'.json')),protocol=sha(D/'practice-geometry.md'))
def file(seed):return CACHE/f'schedule-{seed}.json'
def review(seed):return D/f'influence-{seed}.json'
def get_schedule(seed):
    x=load(review(seed))
    assert x['pins']==source(seed)and x['plan']==sha(file(seed))
    v=load(file(seed))
    assert v['pins']==x['pins']
    return v
def setup(d):
    assert d.split=='train'
    prefix,block=lesson.groups(d)
    prompts,_=unlabelled('train')
    names={prompts[i]['table'] for i in prefix}
    remain={i for i,p in enumerate(prompts) if p['table']not in names}
    reserve=np.array(sorted(remain-set(block.ravel())))
    assert len(reserve)==3450
    return prefix,block,reserve
@torch.inference_mode()
def plan(d,prefix,block,reserve,seed):
    if review(seed).exists():
        get_schedule(seed)
        print('checked',seed,flush=True)
        return
    net=lesson.parent(seed)
    held=np.concatenate([prefix,block.ravel(),reserve])
    assert len(set(held))==41214
    before=load(lesson.ROOT/f'{seed}.json')
    assert before['pins']==lesson.base_pins(seed)
    design=directions()
    cpu=time.process_time();start=time.perf_counter()
    moments=np.zeros((d.n,WIDTH,WIDTH),dtype=float)
    worst=0.
    with watch(net)as output:
        for index,ids in enumerate(d.batches(held,size=112)):
            b=tensors(d.batch(ids))
            s=net(b)
            f=embedding(output,design)
            z,mean,m=coefficients(s,f,b)
            test=partition(tuple(v.double()for v in s),b)
            worst=max(worst,float((z-test).abs().max()))
            assert torch.isfinite(m).all() and worst<1.e-7
            moments[ids]=m.numpy()
            if index%80==0:print(seed,index,round(time.perf_counter()-start,2),worst,flush=True)
    lo=float(np.linalg.eigvalsh(moments[held])[:,0].min())
    assert lo>=-1.e-7
    trace=np.trace(moments,axis1=-1,axis2=-2)
    order=np.random.default_rng(94557).permutation(len(block))
    which,statistics=choose(moments[prefix],moments[block],moments[reserve],order)
    i=np.arange(len(block))
    selected={'influence':block[i,which],'trace':block[i,trace[block].argmax(1)]}
    extra_cpu=time.process_time()-cpu
    seconds=time.perf_counter()-start
    replay=before['ids']['entropy'][-1024:]
    assert set(replay)<=set(prefix) and len(set(replay))==1024
    ids={k:j.tolist()+replay for k,j in selected.items()}
    for k,j in selected.items():
        assert len(set(j))==3072 and np.all((block==j[:,None]).sum(1)==1)
        assert not set(j)&set(prefix)and not set(j)&set(reserve)
    ids['long']=before['ids']['entropy']
    pins=source(seed)
    overlaps={}
    summary={}
    for k,j in selected.items():
        overlaps[k]={m:len(set(v[:3072])&set(j)) for m,v in {**before['ids'],**ids}.items()}
    for k,j in {**before['ids'],**ids}.items():
        sample=np.array(j[:3072])
        summary[k]=dict(trace=float(trace[sample].mean()),tokens=int(d.widths['q'][sample].sum()),
             complexity=int(d.widths['edge'][sample].sum()+4*d.widths['v'][sample].sum()+4*d.widths['q'][sample].sum()))
    assert file(seed).exists()is False
    put(file(seed),dict(seed=seed,pins=pins,ids=ids,cpu=extra_cpu,seconds=seconds))
    rec=dict(pins=pins,seed=seed,plan=sha(file(seed)),cpu=extra_cpu,seconds=seconds,
             checked=len(held),worst_error=worst,smallest_eigenvalue=lo,estimate=statistics,
             overlap=overlaps,distribution=summary,peak_mib=psutil.Process().memory_info().peak_wset/2**20)
    put(review(seed),rec)
    print('chosen',seed,round(seconds,2),round(extra_cpu,2),statistics,overlaps['influence'],flush=True)
if __name__=='__main__':
    assert __debug__ and sys.argv[1:]
    d=Data('train');args=setup(d)
    for k in sys.argv[1:]:plan(d,*args,int(k))
