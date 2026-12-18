"""Supervised training on database-separated human questions. No final evaluation."""
from participant import *
import argparse,psutil
SAVE=RAW/'weights'
SAVE.mkdir(exist_ok=True)
def pins():
    m={k:sha(D/k) for k in ('learn.py','participant.py','labels.py','storehouse.py','algebra.py','algebra-check.json',
            'protocol.md','algebra.md','population.json','references.json','sensing.py')}
    for k in ('dev','fit'):m[k]=sha(path(k)/'manifest.json')
    assert load(D/'algebra-check.json')['code']==m['algebra.py']
    return m
def pack(mode,seed,size,epochs,part):return f'{mode}-{seed}-{size}-{epochs}-{part}'
def atomic(x,file):
    tmp=file.with_suffix('.partial')
    torch.save(x,tmp)
    tmp.replace(file)
def sensor(name):
    summary=load(D/(name+'.json'))
    assert summary['method']==pins()
    f=SAVE/name/'picked.pt'
    assert sha(f)==summary['model']
    ckpt=torch.load(f,map_location='cpu',weights_only=True)
    assert ckpt['method']==summary['method'] and ckpt['name']==name
    m=Participant(summary['mode'])
    m.load_state_dict(ckpt['weights'])
    return m.eval(),ckpt['order']
def train_one(net,opt,order,source,target,indices):
    b=source.batch(indices)
    y,z=target.batch(indices,b['cmask'].shape[1])
    scores=net(b)
    loss=-logprob(scores,y,z,order).mean()
    assert torch.isfinite(loss) and float(loss.detach())<900
    opt.zero_grad(set_to_none=True)
    loss.backward()
    grad=torch.nn.utils.clip_grad_norm_(net.parameters(),3.,error_if_nonfinite=True)
    opt.step()
    with torch.no_grad():
        a,v,t=best(scores,order)
        exact=int(((a==y).all(1)&(v==z).all(1)).sum())
    return float(loss.detach()),exact,float(grad)
def tiny(ds,answers):
    torch.manual_seed(710)
    chosen=np.r_[np.flatnonzero(answers.ops[:,-1])[:12],np.flatnonzero(answers.ok&(answers.ops[:,-1]==0))[:24]]
    order=tree(answers.ops[answers.ok].astype(int))
    net=Participant('joint').eval()
    opt=torch.optim.AdamW(net.parameters(),lr=.004)
    for k in range(330):
        value,exact,grad=train_one(net,opt,order,ds,answers,chosen)
        if exact==len(chosen)and value<.015:break
    print('tiny',k+1,exact,value,flush=True)
    assert exact==len(chosen)
    put(D/'tiny-fit.json',dict(steps=k+1,exact=exact,n=len(chosen),training_loss=value))
@torch.inference_mode()
def evaluate(net,order,ds,truth):
    assert ds.split=='dev' and truth.ok.all()
    net.eval()
    counts=Counter()
    for ix in ds.batches():
        b=ds.batch(ix)
        y,z=truth.batch(ix,b['cmask'].shape[1])
        out=net(b)
        sets,flags,energy=best(out,order)
        valid=(sets==y).all(1)
        correct=(flags==z).all(1)
        ll=logprob(out,y,z,order)
        counts.update(dict(n=len(ix),exact=int((valid&correct).sum()),roles=int(correct.sum()),participants=int(valid.sum()),
            missed=int(((flags[:,-1]==0)&(z[:,-1]==1)).sum()),extra=int(((flags[:,-1]==1)&(z[:,-1]==0)).sum()),
            excluded=int(z[:,-1].sum()),total_nll=-float(ll.sum())))
    return dict(counts)
def train(mode,seed,ds,truth,dev,held,size,epochs,part):
    name=pack(mode,seed,size,epochs,part)
    folder=SAVE/name;folder.mkdir(exist_ok=True)
    anchor=folder/'last.pt'
    current=pins()
    labels=truth if mode!='scrambled'else Answers(ds,shuffled=True)
    ix=np.random.default_rng(128621).permutation(ds.n)[:ds.n*part//8]
    ix=ix[labels.ok[ix]]
    order=tree(labels.ops[ix].astype(int))
    history=[]
    torch.manual_seed(seed)
    net=Participant(mode)
    opt=torch.optim.AdamW(net.parameters(),lr=.0022,weight_decay=.012)
    if anchor.exists():
        r=torch.load(anchor,map_location='cpu',weights_only=True)
        assert current==r['method'] and name==r['name'] and order==r['order']
        history=r['history'];net.load_state_dict(r['weights']);opt.load_state_dict(r['optimizer'])
        torch.set_rng_state(r['rng'])
    for epoch in range(len(history),epochs):
        start=time.perf_counter();cpu=time.process_time()
        opt.param_groups[0]['lr']=.0003+.0019*math.cos(.5*math.pi*epoch/max(1,epochs-1))**2
        seen=hits=0;worst=0.;loss=0.
        net.train()
        for ids in ds.batches(ix,size,seed+epoch*3271):
            ll,h,grad=train_one(net,opt,order,ds,labels,ids)
            hits+=h;seen+=len(ids);worst=max(worst,grad);loss+=len(ids)*ll
        judges=evaluate(net,order,dev,held)
        sec=round(time.perf_counter()-start,3)
        history.append(dict(n=seen,hits=hits,loss=loss/seen,peak_gradient=worst,dev=judges,
                   seconds=sec,cpu=round(time.process_time()-cpu,3),peak_mib=round(psutil.Process().memory_info().peak_wset/2**20,2)))
        body=dict(name=name,method=current,order=order,epoch=epoch+1,weights=net.state_dict())
        merit=lambda r:(r['dev']['exact'],-r['dev']['total_nll'])
        if merit(history[-1])==max(map(merit,history)):atomic(body,folder/'picked.pt')
        atomic(dict(**body,optimizer=opt.state_dict(),rng=torch.get_rng_state(),history=history),anchor)
        if epoch<2 or (epoch+1)%4==0 or epoch+1==epochs:
            print(name,epoch+1,round(hits/seen,4),judges['exact'],judges['participants'],judges['roles'],
                  judges['missed'],judges['extra'],sec,flush=True)
    put(D/(name+'.json'),dict(name=name,mode=mode,seed=seed,parameters=sum(p.numel()for p in net.parameters()),
         method=current,order=order,epochs=history,model=sha(folder/'picked.pt')))

if __name__=='__main__':
    assert __debug__
    cli=argparse.ArgumentParser()
    cli.add_argument('modes',nargs='+',choices=MODES)
    cli.add_argument('--seeds',type=int,nargs='+',default=[SEEDS[0]])
    cli.add_argument('--tiny',action='store_true')
    cli.add_argument('--epochs',type=int,default=24)
    cli.add_argument('--size',type=int,default=88)
    cli.add_argument('--parts',nargs='+',type=int,default=[8])
    a=cli.parse_args()
    fit=SetData('fit');dev=SetData('dev')
    y=Answers(fit);g=Answers(dev)
    if a.tiny:tiny(fit,y)
    for mode in a.modes:
        for fraction in a.parts:
            for seed in a.seeds:train(mode,seed,fit,y,dev,g,a.size,a.epochs,fraction)
