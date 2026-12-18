"""Fixed-length student updates plus a matched compute continuation on entropy choices."""
from influence import *
from learn import labeled,validate,matches,decode,atomic
from pupil import student,report
from lesson import parent,ROOT
ARMS=('influence','trace','long')
def flags(seed):
    schedule=get_schedule(seed)
    return dict(raw=source(seed),schedule=sha(file(seed)),script=sha(D/'pupils_geometry.py'),
                procedure=sha(D/'pupil.py'),teacher=sha(review(seed)),entropy=sha(report(seed,'entropy')))
def step_file(seed,arm):return D/f'geometry-fit-{seed}-{arm}.json'
def output_file(seed,arm):return CACHE/f'student-{seed}-{arm}.pt'
def restore_student(seed,arm):
    rec=load(step_file(seed,arm))
    path=output_file(seed,arm)
    assert rec['pins']==flags(seed)and rec['weights']==sha(path)
    state=torch.load(path,map_location='cpu',weights_only=True)
    assert state['seed']==seed and state['arm']==arm and state['pins']==rec['pins']
    net=Reader();net.load_state_dict(state['model'])
    return net.eval()
def revise(d,y,dev,g,seed,arm,check=False):
    pin=flags(seed)
    plan=get_schedule(seed)
    if arm not in ARMS and arm!='entropy':raise ValueError(arm)
    path=step_file(seed,arm)
    if path.exists()and not check:
        if arm=='entropy':assert load(path)['pins']==pin and load(path)['bitwise']
        else:restore_student(seed,arm)
        return
    if arm!='entropy':
        replica=load(step_file(seed,'entropy'))
        assert replica['pins']==pin and replica['bitwise']
    idx=np.array(plan['ids']['long'if arm=='entropy'else arm])
    assert len(idx)==4096 and d.split=='train'
    target=0.
    if arm=='long':
        target=plan['cpu']+load(step_file(seed,'influence'))['cpu_seconds']-load(ROOT/f'{seed}.json')['cpu']
    model=parent(seed)
    model.train()
    torch.manual_seed(seed+599)
    optimizer=torch.optim.AdamW(model.parameters(),lr=.00125,weight_decay=.012)
    spent=0.;start=time.perf_counter();cpu=time.process_time()
    seen=hits=eligible=0
    worst=0.;tally=0.;steps=0
    fixed=load(path)['steps'] if check else None
    for epoch in range(120):
        optimizer.param_groups[0]['lr']=[.00125,.001,.00075,.0005,.00025][min(epoch,4)]
        for batch in d.batches(idx,seed+epoch*571,64):
            if (fixed is not None and steps>=fixed)or(fixed is None and steps>=320 and time.process_time()-cpu>=target):break
            b=tensors(d.batch(batch))
            gold=torch.from_numpy(y[batch])
            valid=gold[:,0]>=0
            s=model(b)
            with torch.no_grad():
                yp,_=decode(s,b)
                hits+=int(matches(yp,gold).sum())
                gold[~valid]=yp[~valid]
            cost=(losses(s,b,gold)*valid).mean()
            assert torch.isfinite(cost)
            optimizer.zero_grad(set_to_none=True)
            cost.backward()
            scale=torch.nn.utils.clip_grad_norm_(model.parameters(),3.,error_if_nonfinite=True)
            optimizer.step()
            steps+=1
            worst=max(worst,float(scale))
            tally+=float(cost.detach())*len(batch)
            seen+=len(batch);eligible+=int(valid.sum())
        if (fixed is not None and steps>=fixed)or (fixed is None and steps>=320 and time.process_time()-cpu>=target):break
    seconds=time.perf_counter()-start;spent=time.process_time()-cpu
    assert (steps==320 if arm!='long' else 320<=steps<=7680)and seen==steps*64
    result=validate(model.eval(),dev,g)
    if arm=='entropy' or check:
        ref=student(seed,'entropy')if arm=='entropy'else restore_student(seed,arm)
        other=load(report(seed,'entropy')if arm=='entropy'else path)
        assert all(torch.equal(model.state_dict()[k],v)for k,v in ref.state_dict().items())
        assert result==other['dev']and steps==other['steps']
        print('bitwise replay',seed,arm,steps,flush=True)
        if check:return
        digest=other['weights']
    else:
        state=dict(seed=seed,arm=arm,pins=pin,model=model.state_dict())
        destination=output_file(seed,arm)
        if not destination.exists():atomic(destination,state)
        stored=torch.load(destination,weights_only=True,map_location='cpu')
        assert stored['pins']==pin and all(torch.equal(stored['model'][k],v)for k,v in state['model'].items())
        digest=sha(destination)
    rec=dict(seed=seed,arm=arm,pins=pin,steps=steps,eligible=eligible,training_exact=hits,rows=seen,
             training_loss=tally/seen,peak_gradient=worst,cpu_target=target,cpu_seconds=spent,fit_wall=seconds,
             matched=spent>=target,peak_mib=psutil.Process().memory_info().peak_wset/2**20,dev=result,
             weights=digest,promoted=False)
    if arm=='entropy':rec.update(bitwise=True)
    put(path,rec)
    print(seed,arm,steps,result['exact'],result['multi_exact'],round(seconds,2),round(spent,2),round(target,2),flush=True)

if __name__=='__main__':
    assert __debug__ and sys.argv[1:]
    args=sys.argv[1:]
    check='--replay'in args
    if check:args.remove('--replay')
    # Acquire each seed's labels only after its schedule is sealed.
    for seed in args:assert flags(int(seed))
    training=Data('train');y=labeled(training)
    validation=Data('dev');g=labeled(validation)
    for number in args:
        for name in ('entropy',*ARMS):
            revise(training,y,validation,g,int(number),name,check)
