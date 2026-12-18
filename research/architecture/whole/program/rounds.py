"""Matched, logged training of the two-round reader. Evaluation accepts development only."""
from rehearsal import *
from learn import C,manifest,metrics,atomic,SEEDS,trace_id
import psutil,argparse
def extra(mode):
    p=manifest()
    p.update(trace_id(['rounds.py','rehearsal.py','exposure.py','text_channel.py','witness.py','rehearsal-check.json']))
    for split in ('train','dev'):
        if knows_rows(mode):p[split+'-patterns']=sha(location(split)/'built.json')
        if knows_text(mode):p[split+'-text']=sha(channel(split)/'built.json')
    return p

def name_for(mode,seed,epochs,size,part):return f'rounds-{mode}-{seed}-{epochs}-{part}-{size}'
def reader(key):
    report=load(D/(key+'.json'))
    mode=report['mode']
    assert report['inputs']==extra(mode) and report['selected_hash']==sha(C/key/'best.pt')
    checkpoint=torch.load(C/key/'best.pt',map_location='cpu',weights_only=True)
    assert checkpoint['id']==key and checkpoint['inputs']==report['inputs']
    net=Deliberate(mode)
    net.load_state_dict(checkpoint['model'])
    return net.eval()

@torch.inference_mode()
def judge(net,v,truth):
    assert v.d.split=='dev'
    net.eval()
    totals=0.;aux=0.
    ys=[];yh=[];p=[];xp=[]
    for ids in v.d.batches():
        b=tensors(v.batch(ids))
        y=torch.from_numpy(truth[ids])
        first,last=net(b)
        yp,score=decode(last,b)
        approx,_=decode(first,b)
        z=partition(last,b)
        assert (y[:,0]>=0).all()
        totals+=float((z-observed(last,y)).sum())
        aux+=float(losses(first,b,y,independent=True).sum())
        ys.append(y);yh.append(yp);xp.append(approx)
        p.append((score-z).clamp(max=0.).exp())
    g=torch.cat(ys)
    result=metrics(torch.cat(yh),g)
    result.update(nll=totals/len(g),aux=aux/len(g),first=metrics(torch.cat(xp),g),probability=float(torch.cat(p).mean()))
    return result

def subset(d,y,part):
    ids=np.random.default_rng(69288).permutation(d.n)[:d.n*part//8]
    return ids[y[ids,0]>=0]
def version(net):return sum(t.numel() for t in net.parameters())
def practice(net,opt,v,labels,ids):
    b=tensors(v.batch(ids))
    y=torch.from_numpy(labels[ids])
    first,last=net(b)
    loss=expense(first,last,b,y).mean()
    assert torch.isfinite(loss) and float(loss.detach())<500
    opt.zero_grad(set_to_none=True)
    loss.backward()
    norm=torch.nn.utils.clip_grad_norm_(net.parameters(),3.,error_if_nonfinite=True)
    opt.step()
    with torch.no_grad():
        yp,_=decode(last,b)
        return int(matches(yp,y).sum()),float(loss.detach()),float(norm)

def tiny(v,y,mode):
    ids=np.concatenate([np.flatnonzero((y[:,1]==n)&(y[:,0]>=0))[:12] for n in range(K+1)])
    torch.manual_seed(6191)
    net=Deliberate(mode).eval()
    opt=torch.optim.AdamW(net.parameters(),lr=.004)
    for i in range(260):
        count,cost,norm=practice(net,opt,v,y,ids)
        if i%50==0:print('overfit',i,count,cost,flush=True)
        if count==len(ids)and cost<.015:break
    print('tiny',mode,len(ids),i,count,cost,flush=True)
    assert count==len(ids)
    put(D/('rounds-tiny-'+mode+'.json'),dict(steps=i+1,count=count,cost=cost,norm=norm,mode=mode))
def run(v,y,dev,g,mode,seed,epochs,size,part):
    key=name_for(mode,seed,epochs,size,part)
    pins=extra(mode)
    dest=C/key;dest.mkdir(exist_ok=True)
    check=dest/'checkpoint.pt'
    ids=subset(v.d,y,part)
    torch.manual_seed(seed)
    net=Deliberate(mode)
    opt=torch.optim.AdamW(net.parameters(),lr=.002,weight_decay=.012)
    history=[]
    if check.exists():
        state=torch.load(check,weights_only=True,map_location='cpu')
        assert state['inputs']==pins and state['key']==key
        history=state['history']
        net.load_state_dict(state['model']);opt.load_state_dict(state['optimizer'])
        torch.set_rng_state(state['rng'])
        print('resume',key,len(history),flush=True)
    for epoch in range(len(history),epochs):
        net.train()
        opt.param_groups[0]['lr']=.0003+.0021*math.cos(.5*math.pi*epoch/max(1,epochs-1))**2
        seen=hits=0;worst=0.;loss=0.
        t=time.perf_counter();cpu=time.process_time()
        for i,batch in enumerate(v.d.batches(ids,seed+571*epoch,size)):
            yes,cost,scale=practice(net,opt,v,y,batch)
            hits+=yes;seen+=len(batch);loss+=cost*len(batch)
            worst=max(worst,scale)
            if epoch==0 and i in (0,20,100):print(key,i,round(loss/seen,4),round(time.perf_counter()-t,2),flush=True)
        end=time.perf_counter()
        score=judge(net,dev,g)
        sec=round(time.perf_counter()-t,3)
        peak=round(psutil.Process().memory_info().peak_wset/2**20,2)
        print(key,epoch+1,round(hits/seen,4),'dev',score['exact'],score['multi_exact'],round(score['nll'],4),
              'first',score['first']['exact'],'s',sec,'peak',peak,flush=True)
        history.append(dict(epoch=epoch+1,rows=seen,hits=hits,loss=loss/seen,worst_preclip=worst,dev=score,seconds=sec,
                          fitting_seconds=round(end-t,3),cpu_seconds=round(time.process_time()-cpu,3),peak_mib=peak))
        if score['exact']==max(z['dev']['exact']for z in history):
            atomic(dest/'best.pt',dict(id=key,inputs=pins,epoch=epoch+1,model=net.state_dict()))
        atomic(check,dict(key=key,inputs=pins,history=history,model=net.state_dict(),optimizer=opt.state_dict(),rng=torch.get_rng_state()))
    put(D/(key+'.json'),dict(name=key,mode=mode,epochs=history,inputs=pins,parameters=version(net),selected_hash=sha(dest/'best.pt')))
if __name__=='__main__':
    assert __debug__
    a=argparse.ArgumentParser()
    a.add_argument('modes',nargs='+',choices=MODES)
    a.add_argument('--seeds',nargs='+',type=int,default=[1127])
    a.add_argument('--epochs',type=int,default=12)
    a.add_argument('--size',type=int,default=144)
    a.add_argument('--portions',type=int,nargs='+',default=[8])
    a.add_argument('--tiny',action='store_true')
    arg=a.parse_args()
    train=Data('train');g=labeled(train);dev=Data('dev');truth=labeled(dev)
    for mode in arg.modes:
        v=Signals(train,mode);x=Signals(dev,mode)
        if arg.tiny:tiny(v,g,mode)
        for part in arg.portions:
            for seed in arg.seeds:run(v,g,x,truth,mode,seed,arg.epochs,arg.size,part)
        del v,x
