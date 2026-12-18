"""Independent effect forecasts for the second development schedule. Preserve old comparison data."""
import pupils_geometry as updated
import assessment,transfer
from forecasting import *
from lesson import SEEDS

ARMS=updated.ARMS
def configs():
    return {f'{method}.{seed}':dict(ids=[f'geometry-{seed}-{method}'])for method in ARMS for seed in SEEDS}

def provenance():
    return {f:sha(D/f) for f in ('geometry.py','geometry-check.json','differentiation.json','practice-geometry.md',
           'pupils_geometry.py','influence.py','evaluate_geometry.py','transfer.py','assessment.py')}

@torch.inference_mode()
def generate(split):
    if split=='test':
        from sealed import check_features
        check_features()
    d=Data(split)
    options=configs();dest=transfer.fdir(split)
    origin=provenance()
    measurements=transfer.Shared(split)
    signatures={}
    for key,cfg in options.items():
        name,n=key.split('.')
        seed=int(n)
        path=dest/(key+'.json')
        state=updated.step_file(seed,name)
        if not path.exists():
            st=time.perf_counter()
            model=updated.restore_student(seed,name)
            start=time.perf_counter();cpu=time.process_time()
            out=np.full((d.n,1,6),-1,dtype='i')
            prob=np.zeros((d.n,1),dtype='d')
            for index in d.batches():
                b=tensors(d.batch(index))
                s=model(b)
                y,z=decode(s,b)
                out[index,0]=y.numpy()
                prob[index,0]=(z.double()-partition(tuple(v.double()for v in s),b)).numpy()
            assert np.all(out[:,:,0]>=0)and np.max(prob)<=.0001
            timing=dict(setup_s=start-st,cpu_s=time.process_time()-cpu,wall_s=time.perf_counter()-start)
            h=save_forecast(dest/(key+'.npz'),dict(code=out,logp=prob))
            v=[asprogram(d,j,row)for j,row in enumerate(out[:,0,:])]
            begin=time.perf_counter()
            impacts=measurements.compute(v)
            cost=time.perf_counter()-begin
            put(path,dict(key=key,split=split,config=cfg,inputs=transfer.core(),predicted=h,effects=impacts,timing=timing,
                   transfer_s=cost,extension=origin,weights=sha(state)))
            print(key,round(timing['wall_s'],2),flush=True)
        meta=transfer.verify_meta(split,key,cfg)
        assert meta['extension']==origin and meta['weights']==sha(state)
        signatures[key]=sha(path)
    return signatures
def review(values,context):
    by_arm={name:np.stack([values[f'{name}.{seed}']for seed in SEEDS])for name in (*transfer.ARMS,*ARMS)}
    means={k:v.mean(0)for k,v in by_arm.items()}
    differences={k:means['influence']-v for k,v in means.items()if k!='influence'}
    intervals={k:assessment.delta(differences,differences,context,k)for k in ('all','familiar','unfamiliar','novel','many','distinct')}
    sensitivity=assessment.delta(differences,differences,context,'novel','schema')
    dist={arm:{key:dict(n=int(mask.sum()),score=v[:,mask].mean(1).tolist(),mean=v[:,mask].mean((0,1)).tolist())
          for key,mask in context['subsets'].items()}for arm,v in by_arm.items()}
    checks={}
    seeds={}
    for k in differences:
        v=(by_arm['influence']-by_arm[k]).mean(1)
        seeds[k]=dict(difference=v.tolist(),both=int((v>0).all(1).sum()))
        if k not in ('repeat','parent'):
            for j in assessment.DIMS:
                checks[k+'-'+j+'-all']=intervals['all'][k][j]['lo']>0.
                for s in ('unfamiliar','novel'):
                    checks[k+'-'+j+'-'+s]=intervals[s][k][j]['mean']>0.
            checks[k+'-majority']=seeds[k]['both']>len(SEEDS)//2
    checks['majority-parent']=seeds['parent']['both']>len(SEEDS)//2
    for j in assessment.DIMS:checks['retention-'+j]=intervals['familiar']['parent'][j]['mean']>=0.
    costs={}
    for name in ARMS:
        positions=[]
        for seed in SEEDS:
            log=load(updated.step_file(seed,name))
            if name=='long':
                selection=load(D/f'lesson-{seed}.json')['cpu']
                checks[f'clock-{seed}']=log['matched']
            else:selection=load(updated.review(seed))['cpu']
            positions.append(dict(seed=seed,selection=selection,fit=log['cpu_seconds'],total=selection+log['cpu_seconds'],
                         matched=log['matched'],steps=log['steps'],timing=log['fit_wall']))
        costs[name]=positions
    return dict(axes=assessment.DIMS,seeds=SEEDS,results=dist,intervals=intervals,novel_by_schema=sensitivity,seed_checks=seeds,
            checks=checks,costs=costs,passed_local=all(checks.values()),
            disposition='eligible for independent review'if all(checks.values())else 'retain predecessor',applied=False)
def dev():
    split='dev'
    index=generate(split)
    signatures=load(D/'dev-practice-forecasts.json')
    transfer.verify_predictions(split,transfer.practice(),signatures)
    transfer.verify_predictions(split,configs(),index)
    d=Data(split)
    context=assessment.truth(d)
    f=transfer.fdir(split)/'assessments.npz'
    assert sha(f)==load(D/'practice-dev.json')['models']['signature']
    matrix=restore(f)
    reports={}
    for key,cfg in configs().items():
        matrix[key],reports[key]=assessment.assess_one(d,cfg,key,context)
    sig=save_forecast(transfer.fdir(split)/'geometry-assessments.npz',matrix)
    result=review(matrix,context)
    put(D/'practice-geometry-dev.json',dict(earlier=signatures,new=index,models=reports,scores=sig,results=result,method=provenance()))
    for name in ('entropy','mentor',*ARMS):print(name,result['results'][name]['all']['mean'])
    print(result['disposition'],flush=True)
if __name__=='__main__':
    assert __debug__ and sys.argv[1:]==['dev']
    dev()
