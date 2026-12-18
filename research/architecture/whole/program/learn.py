"""Training/dev only. Atomic resume checkpoints record optimization and random state."""
from relation import *
import psutil,random,argparse
from pathlib import Path
C=RAW/'weights'
C.mkdir(exist_ok=True)
SEEDS=[1127,1981,3013,4099,5575]
def trace_id(files):
    return {f:sha(D/f) for f in files}
def manifest():
    return trace_id(['learn.py','relation.py','records.py','ground.py','partition.json',
                     'raw/train-spans/manifest.json','raw/dev-spans/manifest.json','raw/vocab.json'])

def metrics(p,g):
    correct=matches(p,g)
    active=g[:,1]>=2
    return dict(n=len(g),exact=int(correct.sum()),multi=int(active.sum()),multi_exact=int((correct&active).sum()),
            core=int((p[:,0]//6==g[:,0]//6).sum()),op=int((p[:,0]%6==g[:,0]%6).sum()),
            restrictions=int((p[:,2:].sort(1).values==g[:,2:].sort(1).values).all(1).sum()),
            size=int((p[:,1]==g[:,1]).sum()))

def random_program(batch,rng):
    # Random legal targets break input-output learning while preserving availability.
    y=np.full((batch['c'].shape[0],6),-1,dtype=np.int64)
    for i,(cm,vm,ptr,values)in enumerate(zip(batch['cmask'],batch['vmask'],batch['ptr'],batch['c'])):
        choice=rng.integers(cm.sum())
        y[i,0]=choice*6+(rng.integers(6) if values[choice,0] else rng.choice([0,3]))
        offered={}
        for j in rng.permutation(vm.sum()):
            col=ptr[j,0]
            if col!=choice:offered[col]=j
        n=rng.integers(min(len(offered),4)+1)
        y[i,1]=n
        for k,col in enumerate(list(offered)[:n]):y[i,2+k]=offered[col]*3+(rng.integers(3) if values[col,0] else 0)
    return torch.from_numpy(y)

@torch.inference_mode()
def validate(net,d,y,sub=None):
    net.eval()
    ids=np.arange(d.n) if sub is None else sub
    out=[]
    truth=[]
    margin=[]
    nll=total=0.
    for i in d.batches(ids):
        b=tensors(d.batch(i))
        target=torch.from_numpy(y[i])
        scores=net(b)
        yp,maxscore=decode(scores,b)
        post=partition(scores,b)
        available=target[:,0]>=0
        if available.any():
            masked=target.clone()
            masked[~available]=yp[~available]
            nll+=float((post-observed(scores,masked))[available].sum())
            total+=int(available.sum())
        margin.extend(torch.exp((maxscore-post).clamp(max=0)).tolist())
        out.append(yp);truth.append(target)
    result=metrics(torch.cat(out),torch.cat(truth))
    result.update(nll=nll/total,probability=float(np.mean(margin)),eligible=int(total))
    return result

def tiny(d,y):
    # Optimize a small, deliberately diverse slice to rule out an impossible target or broken gradient.
    torch.manual_seed(1326)
    y0=y[:,1]
    ids=np.concatenate([np.flatnonzero((y0==i)&(y[:,0]>=0))[:12]for i in range(K+1)])
    pack=tensors(d.batch(ids))
    g=torch.from_numpy(y[ids])
    model=Reader()
    model.eval()
    opt=torch.optim.AdamW(model.parameters(),lr=.004)
    for i in range(220):
        s=model(pack)
        cost=losses(s,pack,g).mean()
        assert torch.isfinite(cost)
        opt.zero_grad()
        cost.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(),3.,error_if_nonfinite=True)
        opt.step()
        if i%10==0 or i==219:
            prediction,_=decode(s,pack)
            ok=int(matches(prediction,g).sum())
            if ok==len(ids) and float(cost.detach())<.01:break
    print('fit check',len(ids),ok,i+1,float(cost.detach()),flush=True)
    require=ok==len(ids)
    assert require
    put(D/'fit-check.json',dict(sample=len(ids),exact=ok,iterations=i+1,cost=float(cost.detach())))

def atomic(path,x):
    part=path.with_suffix('.partial')
    torch.save(x,part)
    part.replace(path)

def fit(d,y,dev,gold,mode,seed=1127,epochs=12,fraction=8,size=144):
    info=manifest()
    ident=f'{mode}-{seed}-{epochs}-{fraction}-{size}'
    folder=C/ident
    folder.mkdir(exist_ok=True)
    check=folder/'checkpoint.pt'
    n=len(y)
    order=np.random.default_rng(69288).permutation(n)
    ids=order[:n*fraction//8]
    ids=ids[y[ids,0]>=0]
    torch.manual_seed(seed)
    mode0=mode if mode in ('shallow','weak') else 'shared'
    net=Reader(mode0)
    opt=torch.optim.AdamW(net.parameters(),lr=.002,weight_decay=.012)
    histories=[]
    if check.exists():
        saved=torch.load(check,weights_only=True,map_location='cpu')
        assert saved['inputs']==info and saved['id']==ident
        net.load_state_dict(saved['model'])
        opt.load_state_dict(saved['optimizer'])
        histories=saved['history']
        torch.set_rng_state(saved['rng'])
        print('resume',ident,len(histories),flush=True)
    step=time.perf_counter()
    for epoch in range(len(histories),epochs):
        net.train()
        rng=np.random.default_rng(seed+epoch*991)
        opt.param_groups[0]['lr']=.00035+.00265*math.cos(.5*math.pi*epoch/max(1,epochs-1))**2
        seen=hits=0;accum=0.
        for j,i in enumerate(d.batches(ids,seed+epoch*571,size)):
            f=d.batch(i)
            b=tensors(f)
            target=torch.from_numpy(y[i]) if mode!='random' else random_program(f,rng)
            scores=net(b)
            per=losses(scores,b,target,independent=mode=='independent')
            loss=per.mean()
            assert float(loss.detach())<500 and torch.isfinite(loss),(epoch,i[:4],float(loss.detach()))
            with torch.no_grad():
                yp,_=decode(scores,b)
                hits+=int(matches(yp,target).sum())
                seen+=len(i)
                accum+=float(per.detach().sum())
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),3.,error_if_nonfinite=True)
            opt.step()
            if epoch==0 and j in (20,100):print(ident,'minibatch',j,round(accum/seen,3),round(time.perf_counter()-step,1),flush=True)
        evals=validate(net,dev,gold)
        elapsed=round(time.perf_counter()-step,3)
        report=dict(epoch=epoch+1,rows=seen,hits=hits,loss=accum/seen,dev=evals,seconds=elapsed,
                     peak_mib=round(psutil.Process().memory_info().peak_wset/2**20,2))
        histories.append(report)
        print(ident,epoch+1,'train',round(hits/seen,3),'dev',evals['exact'],evals['multi_exact'],
              round(evals['nll'],3),elapsed,flush=True)
        if evals['exact']==max(z['dev']['exact'] for z in histories):
            atomic(folder/'best.pt',dict(id=ident,inputs=info,epoch=epoch+1,model=net.state_dict()))
        atomic(check,dict(id=ident,inputs=info,history=histories,rng=torch.get_rng_state(),
                          model=net.state_dict(),optimizer=opt.state_dict()))
        step=time.perf_counter()
    put(D/(ident+'.json'),dict(name=ident,epochs=histories,parameters=sum(p.numel()for p in net.parameters()),
          inputs=info,selected_hash=sha(folder/'best.pt')))
    return ident
if __name__=='__main__':
    assert __debug__
    args=argparse.ArgumentParser()
    args.add_argument('modes',nargs='+',choices=['shared','independent','random','weak','shallow','tiny'])
    args.add_argument('--seeds',type=int,nargs='+',default=[1127])
    args.add_argument('--epochs',type=int,default=12)
    args.add_argument('--parts',type=int,nargs='+',default=[8])
    args.add_argument('--size',type=int,default=144)
    a=args.parse_args()
    train=Data('train');y=labeled(train)
    dev=Data('dev');g=labeled(dev)
    for name in a.modes:
        if name=='tiny':tiny(train,y);continue
        for fraction in a.parts:
            for seed in a.seeds:fit(train,y,dev,g,name,seed,a.epochs,fraction,a.size)
