"""Apply one registered lesson, compare equal practice and leave the parent in place."""
from lesson import *
from learn import labeled,validate,atomic,losses,decode,matches
from pathlib import Path
import math
def pins(seed):
    needed=load(D/('lesson-'+str(seed)+'.json'))
    checked=load(D/'lesson-check.json')
    assert checked['implementation']==sha(D/'lesson.py')
    assert needed['pins']==base_pins(seed)
    assert sha(ROOT/(str(seed)+'.json'))==needed['selection']
    return dict(sources=needed['pins'],plan=needed['selection'],student=sha(D/'pupil.py'),check=sha(D/'lesson-check.json'))
def file(seed,policy):return ROOT/(str(seed)+'-'+policy+'.pt')
def report(seed,policy):return D/('pupil-'+str(seed)+'-'+policy+'.json')
def student(seed,policy):
    if policy=='parent':return parent(seed)
    checkpoint=report(seed,policy)
    rec=load(checkpoint)
    assert rec['pins']==pins(seed) and sha(file(seed,policy))==rec['weights']
    obj=torch.load(file(seed,policy),weights_only=True,map_location='cpu')
    assert obj['seed']==seed and obj['policy']==policy and obj['pins']==rec['pins']
    net=Reader();net.load_state_dict(obj['model'])
    return net.eval()
def fit(train,y,dev,g,seed,policy,reproduce=False):
    locked=pins(seed)
    plan=load(ROOT/(str(seed)+'.json'))
    dest=report(seed,policy)
    if dest.exists()and not reproduce:
        student(seed,policy)
        print('checked completed',seed,policy,flush=True)
        return
    ids=np.asarray(plan['ids'][policy])
    assert len(ids)==4096 and train.split=='train'
    net=parent(seed)
    net.train()
    torch.manual_seed(seed+599)
    opt=torch.optim.AdamW(net.parameters(),lr=.00125,weight_decay=.012)
    seconds=0.;start=time.perf_counter();cpu=time.process_time()
    seen=hits=eligible=0
    worst=0.;tally=0.;steps=0
    schedule=[]
    target=0.
    if policy=='clock':
        target=plan['cpu']+load(report(seed,'mentor'))['cpu_seconds']
    fixed=load(dest)['steps'] if reproduce else None
    # Extra continuation costs no extra labels. Stop at the next minibatch or five times the baseline cap.
    for epoch in range(25):
        if epoch>=5 and (not target or steps>=1600):break
        opt.param_groups[0]['lr']=[.00125,.001,.00075,.0005,.00025][min(epoch,4)]
        for batch in train.batches(ids,seed+epoch*571,64):
            if (fixed is not None and steps>=fixed)or(fixed is None and steps>=320 and time.process_time()-cpu>=target):break
            b=tensors(train.batch(batch))
            gold=torch.from_numpy(y[batch])
            valid=gold[:,0]>=0
            s=net(b)
            with torch.no_grad():
                yp,_=decode(s,b)
                hits+=int(matches(yp,gold).sum())
                gold[~valid]=yp[~valid]
            cost=(losses(s,b,gold)*valid).mean()
            assert torch.isfinite(cost)
            opt.zero_grad(set_to_none=True)
            cost.backward()
            scale=torch.nn.utils.clip_grad_norm_(net.parameters(),3.,error_if_nonfinite=True)
            opt.step()
            steps+=1
            worst=max(worst,float(scale))
            tally+=float(cost.detach())*len(batch)
            seen+=len(batch);eligible+=int(valid.sum())
        schedule.append(dict(epoch=epoch+1,steps=steps,rows=seen,learning_rate=opt.param_groups[0]['lr']))
        if (fixed is not None and steps>=fixed)or (fixed is None and steps>=320 and time.process_time()-cpu>=target):break
    seconds=time.perf_counter()-start;spent=time.process_time()-cpu
    assert (steps==320 if policy!='clock' else 320<=steps<=1600) and seen==steps*64
    result=validate(net.eval(),dev,g)
    if reproduce:
        ref=student(seed,policy)
        assert all(torch.equal(net.state_dict()[k],v)for k,v in ref.state_dict().items())
        assert result==load(dest)['dev']
        print('bitwise replay',seed,policy,steps,flush=True)
        return
    path=file(seed,policy)
    state=dict(seed=seed,policy=policy,pins=locked,model=net.state_dict())
    if not path.exists():atomic(path,state)
    saved=torch.load(path,weights_only=True,map_location='cpu')
    assert all(torch.equal(net.state_dict()[k],v) for k,v in saved['model'].items()) and saved['pins']==locked
    record=dict(seed=seed,policy=policy,pins=locked,steps=steps,rows=seen,eligible=eligible,training_exact=hits,
            loss=tally/seen,peak_gradient=worst,schedule=schedule,cpu_target=target,cpu_seconds=spent,fit_wall=seconds,
            peak_mib=psutil.Process().memory_info().peak_wset/2**20,dev=result,weights=sha(path),promoted=False)
    put(dest,record)
    print(seed,policy,steps,round(spent,2),round(seconds,2),result['exact'],result['multi_exact'],round(result['nll'],4),flush=True)
def main():
    args=sys.argv[1:]
    replay='--replay'in args
    if replay:args.remove('--replay')
    for s in args:
        seed=int(s)
        assert pins(seed)
        train=Data('train');y=labeled(train)
        dev=Data('dev');g=labeled(dev)
        for policy in POLICIES:
            fit(train,y,dev,g,seed,policy,reproduce=replay)
        del train,dev,y,g
if __name__=='__main__':
    assert __debug__
    main()
