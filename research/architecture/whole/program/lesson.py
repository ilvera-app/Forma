"""What should the teacher ask about? The selection path has no target reader call."""
from learn import Reader,Data,torch,np,SEEDS,C,D,RAW,put,sha,load,tensors,partition,manifest,time
from records import unlabelled
from pathlib import Path
import math,sys,psutil
from collections import Counter
ROOT=RAW/'lessons'
ROOT.mkdir(exist_ok=True)
POLICIES=('mentor','chance','mixed','entropy','repeat','old','clock')

def key(seed):return 'shared-'+str(seed)+'-12-1-144'
def parent(seed):
    name=key(seed);report=load(D/(name+'.json'))
    f=C/name/'best.pt'
    assert report['inputs']==manifest()and report['selected_hash']==sha(f)
    body=torch.load(f,map_location='cpu',weights_only=True)
    assert body['inputs']==report['inputs']and body['id']==name
    m=Reader()
    m.load_state_dict(body['model'])
    return m.eval()

def utility(scores,b):
    # Marginal probabilities are partial derivatives of log partition.
    a,v,n=s=tuple(x.detach().double().requires_grad_()for x in scores)
    z=partition(s,b)
    p,q,r=torch.autograd.grad(z.sum(),s)
    exposure=p.sum(2)-p[:,:,3]
    field=b['ptr'][:,:,0].long()
    exposure=exposure.scatter_add(1,field,q.sum(2))
    assert exposure.min()>=-1.e-9 and exposure.max()<=1.+1.e-9
    score=(2.*exposure*(1-exposure)).sum(1)
    entropy=z.detach()-(a.detach()*p).sum((1,2))-(v.detach()*q).sum((1,2))-(n.detach()*r).sum(1)
    assert float(entropy.min())>-1.e-5
    return score,entropy

def groups(d):
    assert d.split=='train'
    source,_=unlabelled('train')
    order=np.random.default_rng(69288).permutation(d.n)
    prefix=order[:d.n//8]
    training={source[j]['table'] for j in prefix}
    unseen=np.array([i for i in order if source[i]['table']not in training])
    assert len(unseen)==34170 and len(training)==5931
    chosen=np.random.default_rng(13579).permutation(unseen)[:30720]
    sizes=d.widths
    features=sizes['c'][chosen]*sizes['q'][chosen]+4*sizes['v'][chosen]+4*sizes['q'][chosen]
    block=chosen[np.argsort(features,kind='stable')].reshape(-1,10)
    assert block.shape==(3072,10)
    return prefix,block
def base_pins(seed):
    return dict(code=sha(D/'lesson.py'),protocol=sha(D/'practice.md'),model=sha(C/key(seed)/'best.pt'),source=manifest())
def build(d,seed):
    path=ROOT/(str(seed)+'.json')
    if path.exists():
        p=load(path)
        assert base_pins(seed)==p['pins']
        return
    net=parent(seed)
    old,block=groups(d)
    ids=block.ravel()
    expected=np.zeros(d.n)
    uncertainty=np.zeros(d.n)
    cpu=time.process_time();t=time.perf_counter()
    for part in d.batches(ids,size=144):
        b=tensors(d.batch(part))
        with torch.no_grad():s=net(b)
        x,y=utility(s,b)
        expected[part]=x.numpy()
        uncertainty[part]=y.numpy()
    cost=time.process_time()-cpu
    seconds=time.perf_counter()-t
    assert np.isfinite(expected).all() and np.isfinite(uncertainty).all()
    rng=np.random.default_rng(seed*311)
    g=np.arange(len(block))
    shuffled=np.array([rng.permutation(z)for z in expected[block]])
    chosen=dict(mentor=block[g,expected[block].argmax(1)],entropy=block[g,uncertainty[block].argmax(1)],
                mixed=block[g,shuffled.argmax(1)],chance=block[g,rng.integers(10,size=len(g))])
    earlier=rng.permutation(old)
    labels={}
    size={}
    for k,i in chosen.items():
        assert len(set(i))==3072 and not set(i)&set(old)
        size[k]=dict(mean_disagreement=float(expected[i].mean()),entropy=float(uncertainty[i].mean()),
             shared_with_mentor=len(set(i)&set(chosen['mentor'])),length=int(d.widths['q'][i].sum()),
             complexity=int(d.widths['edge'][i].sum()+4*d.widths['v'][i].sum()+4*d.widths['q'][i].sum()))
        labels[k]=np.r_[i,earlier[:1024]]
    labels['old']=earlier[:4096]
    labels['repeat']=np.r_[chosen['mentor'],rng.permutation(chosen['mentor'])[:1024]]
    labels['clock']=labels['chance']
    assert set(labels)==set(POLICIES) and all(len(v)==4096 for v in labels.values())
    plan=dict(pins=base_pins(seed),seed=seed,ids={k:v.tolist()for k,v in labels.items()},distribution=size,
           seconds=seconds,cpu=cost,peak_mib=psutil.Process().memory_info().peak_wset/2**20)
    put(path,plan)
    report={k:v for k,v in plan.items()if k!='ids'}
    put(D/('lesson-'+str(seed)+'.json'),dict(selection=sha(path),**report))
    print(seed,round(seconds,2),round(cost,2),{k:v['shared_with_mentor']for k,v in size.items()},flush=True)
def verify():
    from exact import options
    from relation import observed,legal
    worst=0.;n=0
    torch.manual_seed(45671)
    rng=np.random.default_rng(10921)
    for it in range(106):
        width=rng.integers(1,6)
        num=rng.integers(2,size=width).astype(bool)
        ptr=rng.integers(0,width,(1,5,3))
        bank=[np.flatnonzero(ptr[0,:,0]==i)for i in range(width)]
        b=dict(c=torch.tensor(num)[None,:,None],ptr=torch.tensor(ptr),
               cmask=torch.ones((1,width),dtype=torch.bool),vmask=torch.ones((1,5),dtype=torch.bool))
        scores=legal((torch.randn(1,width,6,dtype=torch.double),torch.randn(1,5,3,dtype=torch.double),
                     torch.randn(1,5,dtype=torch.double)),b)
        x,h=utility(scores,b)
        y=torch.tensor(list(options(num,bank)))
        n+=len(y)
        s=observed(tuple(a.expand(len(y),*a.shape[1:]) for a in scores),y)
        w=s.softmax(0).numpy()
        reachable=np.zeros((len(y),width))
        for i,row in enumerate(y.tolist()):
            if row[0]%6!=3:reachable[i,row[0]//6]=1.
            for k in row[2:]:
                if k>=0:reachable[i,ptr[0,k//3,0]]=1.
        prob=w@reachable
        worst=max(worst,abs(float(x)-sum(2*prob*(1-prob))),abs(float(h)+w@np.log(w)))
    print('independent agreement',n,worst)
    assert worst<1.e-9
    put(D/'lesson-check.json',dict(programs=n,maximum=worst,implementation=sha(D/'lesson.py')))
if __name__=='__main__':
    assert __debug__
    if sys.argv[1]=='verify':verify()
    else:
        d=Data('train')
        for s in sys.argv[1:]:build(d,int(s))
