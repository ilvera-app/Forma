"""Strict pair judgments and uncertainty clustered by brief across tracks."""
from estimators import *
PRIMARY='remember'
against={'common':['popular','convention'],'personal':['joint','pooled','other','swapped'],
         'all':['popular','individual_popular','technical','convention','pooled','joint','independent','other','source_removed']}
A,B=np.triu_indices(4,1)
def sign(x):
    return np.where(abs(x)<1.e-8,0,np.sign(x))
def observe(forecasts,grades):
    methods=list(forecasts[0])
    guess=np.array([[r[k]for k in methods]for r in forecasts],float)
    assert np.isfinite(guess).all()
    rank=np.asarray(grades)
    diff=rank[:,B]-rank[:,A]
    assert np.all(diff!=0)
    pred=sign(guess[:,:,A]-guess[:,:,B])
    assert np.array_equal(-pred,sign(guess[:,:,B]-guess[:,:,A]))
    truth=np.sign(diff)
    result=(1+truth[:,None]*pred)/2.
    return methods,result,pred,truth
def stats(select,cases,forecasts,grades,detail=False):
    items=[cases[i]for i in select]
    names,points,guesses,answers=observe([forecasts[i]for i in select],[grades[i]for i in select])
    group,ix=np.unique([r['cluster'] for r in items],return_inverse=True)
    values=points.mean(2)
    u=np.stack([values[ix==j].mean(0) for j in range(len(group))])
    data=dict(groups=len(group),sessions=len(items),votes=6*len(items),scores={k:dict(pairs=float(v),equally=float(q),
              forecast_ties=int((guesses[:,j]==0).sum())) for j,(k,v,q) in enumerate(zip(names,values.mean(0),u.mean(0)))})
    if not detail:return data
    m=names.index(PRIMARY)
    n=len(u)
    means=u[np.random.default_rng(12873).integers(n,size=(10000,n))].mean(1)
    data['uncertainty']=np.quantile(means[:,m],[.025,.975]).tolist()
    data['effects']={}
    for tag,li in against.items():
        cols=[names.index(k)for k in li]
        runner=cols[int(u[:,cols].mean(0).argmax())]
        diff=means[:,m]-means[:,cols].max(1)
        data['effects'][tag]=dict(strong=names[runner],advantage=float(u[:,m].mean()-u[:,runner].mean()),
             paired=np.quantile(diff,[.025,.975]).tolist(),individual={k:np.quantile(means[:,m]-means[:,names.index(k)],[.025,.975]).tolist()for k in li})
    for opt in ('popular','individual_popular','convention','joint'):
        y=guesses[:,names.index(opt)]
        choice=guesses[:,m]
        disagree=choice*y<0
        data['versus_'+opt]=dict(disagree=int(disagree.sum()),correct=int(((choice==answers)&disagree).sum()))
    unique={}
    for j,item in enumerate(items):
        key=tuple(item['choices'])
        if key not in unique:unique[key]=[]
        unique[key].append(j)
    ceiling=0
    dissent=0
    for ids in unique.values():
        assert len(ids)==5
        collective=(answers[ids]>0).sum(0)
        dissent+=int(((collective>0)&(collective<5)).sum())
        ceiling+=int(np.maximum(collective,5-collective).sum())
    data['anonymous']=dict(pair_sets=len(unique)*6,divided=dissent,maximum_agreement=ceiling/data['votes'])
    people=[]
    for person in sorted({x['who']for x in items}):
        rows=np.array([i for i,x in enumerate(items)if x['who']==person])
        a=values[rows].mean(0)
        people.append({k:float(a[names.index(k)])for k in (PRIMARY,'joint','other','pooled','popular')})
    data['individuals']=people
    data['better_for']=sum(r[PRIMARY]>max(r['joint'],r['other'])for r in people)
    return data

def assess(part):
    cases=records(part)
    labels=load(RAW/(part+'-grades.json'))
    forecasts=load(RAW/(part+'-forecasts.json'))
    outputs=forecasts['predictions']
    assert len(cases)==len(labels)==len(outputs)
    results={}
    for axis in sorted({r['axis'] for r in cases}):
        for track in [None]+TRACKS:
            ids=[j for j,x in enumerate(cases) if x['axis']==axis and (not track or x['track']==track)]
            if not ids:continue
            summary=stats(ids,cases,outputs,labels,axis=='preference')
            results[(track or 'both')+'/'+axis]=summary
    source=load(RAW/'popularity.json')
    guesses=sum(forecasts['identifier'].values(),[])
    accuracy=np.mean([v['prediction']==source[v['image']]['source'] for v in guesses])
    main=results['both/preference']
    print(part,main['votes'],main['groups'],{k:round(z['pairs'],4)for k,z in main['scores'].items()},flush=True)
    print('identified',len(guesses),round(accuracy,4),'better for',main['better_for'],'upper',main['anonymous'],flush=True)
    size=main['groups']>=6 and main['votes']>=60
    effect=main['effects']['common']
    tgt=main['scores'][PRIMARY]
    target=size and min(tgt['equally'],tgt['pairs'])>=.7 and effect['advantage']>=.1 and effect['paired'][0]>0
    advantage=all(main['effects'][q]['paired'][0]>0 for q in ('personal','all'))
    personal=advantage and main['better_for']>len(main['individuals'])/2
    for track in TRACKS:
        s=results[track+'/preference']['scores']
        personal=personal and s[PRIMARY]['equally']>max(s[k]['equally']for k in ('joint','other'))
    print('primary decision',target,personal,flush=True)
    return dict(results=results,identified=dict(inputs=len(guesses),accuracy=float(accuracy)),method=PRIMARY,
                visual_target=bool(target),personal_advantage=bool(personal),promote=False)

def reverse_test(part):
    source0=records('fit')
    after=records(part)
    grades=training()
    flipped=[{**entry,'choices':list(reversed(entry['choices']))}for entry in after]
    held=load(RAW/(part+'-forecasts.json'))['predictions']
    errors=0;worst=0.
    for track in TRACKS:
        got,_=forecast_track(pack(source0,track),pack(flipped,track),grades)
        for j,r in got.items():
            ref=held[j]
            for k in r:
                diff=np.max(abs(np.asarray(r[k])[::-1]-ref[k]))
                worst=max(float(diff),worst)
                errors+=int(diff>1.e-7)
    assert errors==0
    return dict(max_difference=worst,jobs=len(after),errors=errors)
def pins():
    paths=['assessment.py','estimators.py','features.py','grouping.py','read_release.py','protocol.md','estimators.md',
           'decision.md','source.json','features.json','families.json','partition.json','development.json',
           'raw/popularity.json','raw/assets.json','raw/images.json','raw/dev-forecasts.json']
    paths+=['raw/'+x+'-'+k+'.json'for x in ('fit','dev','test')for k in ('cases','grades')]
    paths+=['raw/'+k+'.npy' for k in VISUAL+['technical','visibility']]
    return {f:sha(D/f) for f in paths}
if __name__=='__main__':
    assert __debug__
    stage=sys.argv[1]
    if stage=='dev':
        p=RAW/'dev-forecasts.json'
        if not p.exists():put(p,predict('dev'))
        out=assess('dev')
        out['reversed']=reverse_test('dev')
        put(D/'development.json',out)
    elif stage=='freeze':
        assert not (RAW/'test-forecasts.json').exists()
        with (D/'lock.json').open('x')as f:json.dump(pins(),f,indent=2)
    elif stage=='predict':
        assert pins()==load(D/'lock.json')
        put(RAW/'test-forecasts.json',predict('test'))
        rev=reverse_test('test')
        put(D/'forecast.json',dict(locked=sha(D/'lock.json'),forecast=sha(RAW/'test-forecasts.json'),reversed=rev))
    elif stage=='grade':
        assert pins()==load(D/'lock.json')
        forecast=load(D/'forecast.json')
        assert forecast['locked']==sha(D/'lock.json')and forecast['forecast']==sha(RAW/'test-forecasts.json')
        put(D/'results.json',assess('test'))
    else:raise ValueError(stage)
