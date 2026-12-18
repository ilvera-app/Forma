"""Surprise and quality from fixed inputs. Only the evaluator reads later human grades."""
from story_text import *
from scipy.linalg import solve
from scipy.spatial.distance import cdist
AXES=('Relevance','Coherence','Empathy','Surprise','Engagement','Complexity')
GOOD=[0,1,4]
def guard():
    return {f:sha(ROOT/f)for f in ('creativity.md','story_text.py','chapter_views.py','novelty_score.py','story-sensor.json',
                     'prose_sensor.py','../resampling.py')}
def setup(hold=False):
    prompts,items=public_corpus()
    meta=load(ROOT/'story-sensor.json')
    assert meta['inputs']==source()and meta['file']==sha(F/'observations.npz')
    labels=defaultdict(list)
    names={}
    workers=Counter()
    allow=set(prompts[64:] if hold else prompts[:64])
    for row in stream():
        s=row['Story']
        if s in names:assert names[s]==row['Model']
        names[s]=row['Model']
        if row['Prompt']not in allow:continue
        labels[s].append([float(row[k])for k in AXES])
        workers[row['Worker ID']]+=1
    assert len(labels)==len(allow)*11 and all(len(r)==3 for r in labels.values())
    assert len(names)==1056
    origins=np.array([names[s]for s in items]).reshape(96,11)
    assert all(len(set(g))==11 for g in origins)
    y=np.array([labels[s]for s in items if s in labels])
    assert y.shape==(len(allow)*11,3,6) and 1<=y.min()<=y.max()<=5
    with np.load(F/'observations.npz')as z:visible=z['surface'].copy();terms=z['views'].copy()
    return prompts,items,visible,terms,origins,y.reshape(len(allow),11,3,6),sorted(workers.values(),reverse=True)
def unit(t):return t/np.linalg.norm(t,axis=-1,keepdims=True).clip(min=1.e-10)
def normalize(x,n):
    fit=x[:n]
    z=((x-fit.mean(0))/fit.std(0).clip(min=1.e-5)).clip(-4,4)
    return z/np.sqrt((z[:n]**2).sum()/n).clip(min=1.e-6)
def center(x,b):
    return x-np.repeat(x.reshape(len(x)//b,b,-1).mean(1),b,axis=0)
def make_features(visual,states,keep,wrong=False):
    w=keep.shape[1]
    obs=states[96:][keep.ravel()]
    tasks=states[:96,0]
    if wrong:tasks=np.r_[tasks[:64],np.roll(tasks[64:],1,axis=0)]
    candidate=np.repeat(tasks,w,axis=0)
    # Compare independently observed parts of a response to the given prompt.
    matches=(obs*candidate[:,None]).sum(3)
    movement=(obs[:,1]*obs[:,2]).sum(2)
    expressive=np.c_[visual[96:][keep.ravel()],movement]
    train=64*w
    coarse=normalize(expressive,train)
    surface=normalize(expressive[:,:27],train)
    topics=normalize(obs[:,0].reshape(len(obs),-1),train)
    edges=normalize(obs[:,1:].reshape(len(obs),-1),train)
    agreement=np.c_[matches.reshape(len(obs),-1),matches[:,2]-matches[:,1]]
    goals=normalize(agreement,train)
    overlap=normalize((obs[:,0]*candidate).reshape(len(obs),-1),train)
    together=np.c_[coarse*.6,topics*.48,edges*.32,goals*.45,overlap*.29]
    # The controls can read visible length and distance within each set.
    diff=center(unit(topics),w)
    return together,surface,np.square(diff).sum(1),expressive[:,0]
def estimates(x,y):
    n=len(y)
    gram=x@x[:n].T
    dist=cdist(x,x[:n],'sqeuclidean')
    k=.68*gram+.32*np.exp(-.6*dist)
    coef=solve(k[:n]+1.5*np.eye(n),y,assume_a='pos')
    return k[n:]@coef
def matrix(data,allow_human,reverse):
    prompts,items,surf,sem,names,responses,_=data
    keep=np.arange(len(items)).reshape(96,11)
    if not allow_human:keep=keep[names!='Human'].reshape(96,10)
    if reverse:keep=keep[:,::-1]
    w=keep.shape[1]
    z=names.ravel()[keep]
    grades=responses.mean(2).reshape(-1,6)[keep[:64].ravel()]
    target=center(grades,w)
    y_sigma=target[:,GOOD].mean(1).std()
    x,style,far,long=make_features(surf,sem,keep)
    wrong,*_=make_features(surf,sem,keep,True)
    h=64*w
    assert np.allclose(x[:h],wrong[:h])
    def copy(u):return np.repeat(u[h:,None],6,1)
    producers={k:target[z[:64].ravel()==k].mean(0) for k in set(z[:64].ravel())}
    popularity=np.array([producers[k]for k in z[64:].ravel()])
    rng=np.random.default_rng(907417)
    shuffled=rng.random(len(items))[keep.ravel()]
    forecasts=dict(combined=estimates(x,target),wrong=estimates(wrong,target),style=estimates(style,target),
                 distance=copy(far),long=copy(long),random=copy(shuffled),producer=popularity)
    pred={k:v.reshape(32,w,6)for k,v in forecasts.items()}
    return keep[64:],pred,y_sigma

def pick(recommendations,sd):
    picks=[]
    for row in recommendations:
        qual=row[:,GOOD].mean(1)
        surprising=row[:,3]
        order=np.argsort(-qual,kind='stable')
        top,second=order[:2]
        pool=order[1:]
        valid=pool[qual[pool]>=qual[second]-.50*sd]
        assert second in valid
        choice=valid[surprising[valid].argmax()]
        bold=pool[surprising[pool].argmax()]
        picks.append([top,second,choice,bold])
    return np.array(picks)
def overlap(prompts,items):
    words=lambda s:re.findall(r'\w+',s.casefold())
    def chunks(s):
        w=words(s);n=min(len(w),16)
        return set(tuple(w[j:j+n])for j in range(len(w)-n+1))if n else set()
    seen=set()
    for s in items[:704]:seen.update(chunks(s))
    return dict(common_prompts=len(set(prompts[:64])&set(prompts[64:])),
         normalized_duplicates=len({tuple(words(s))for s in items[:704]}&{tuple(words(s))for s in items[704:]}),
         items_with_16_word_overlap=sum(bool(chunks(s)&seen)for s in items[704:]))
def forecast():
    put(ROOT/'story-prediction-lock.json',guard())
    data=setup()
    review=overlap(*data[:2])
    report={}
    for full in (True,False):
        ids,pred,sigma=matrix(data,full,False)
        reverse,q,alt=matrix(data,full,True)
        worst=max(abs(p-q[k][:,::-1]).max()for k,p in pred.items())
        assert np.array_equal(ids,reverse[:,::-1]) and worst<1.e-7 and np.isclose(sigma,alt)
        chosen=pick(pred['combined'],sigma)
        flipped=pick(q['combined'],alt)
        assert np.array_equal(chosen,ids.shape[1]-1-flipped)
        name='all' if full else 'machine'
        path=F/(name+'.npz')
        stored=dict(**pred,chosen=chosen,ids=ids)
        if path.exists():
            with np.load(path)as check:
                assert set(check.files)==set(stored)
                for k,v in stored.items():assert np.allclose(check[k],v)
        else:np.savez(path,**stored)
        report[name]=dict(source=sha(path),train_sd=float(sigma),reverse=float(worst),people_counts=data[-1])
    put(ROOT/'story-forecast.json',dict(metadata=report,overlap=review,lock=sha(ROOT/'story-prediction-lock.json')))
    print('sealed',review,flush=True)
if __name__=='__main__':
    assert __debug__
    forecast()
