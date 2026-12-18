"""A three-answer preference channel. No future judgment is a candidate feature."""
from view_score import *
from scipy.special import expit,xlogy
import itertools,time,math
from collections import Counter
POLICIES=('random','doubt','disagreement','consequence')

def channel(z,noise,margin):
    p=expit((z-margin)/noise)
    m=expit((-z-margin)/noise)
    q=np.stack([m,1-m-p,p],-1).clip(min=1.e-10)
    return q/q.sum(-1,keepdims=True)
def pairs(indices,group,lang):
    left,right=np.triu_indices(len(indices),1)
    a=indices[left];b=indices[right]
    mask=(group[a]!=group[b])&(lang[a]==lang[b])
    return np.stack((a[mask],b[mask]),1)
def calibrate(x,users,side,held,grp,lang,panel,pi):
    gap=[];directions=[]
    for person in users:
        u=pairs(np.flatnonzero((side!=held)&(x[person]>0)),grp,lang)
        if len(u):
            a,b=u.T
            gap.append(panel[a]-panel[b])
            directions.extend(np.sign(x[person,a]-x[person,b])+1)
    delta=np.vstack(gap)
    true=np.array(directions)
    picks=np.random.default_rng(9072).permutation(len(delta))[:12000]
    delta=delta[picks]
    goal=true[picks]
    best=None
    for noise in (.3,.5,.75,1.,1.4,1.9,2.5):
        for margin in (.25,.5,.75,1.):
            p=channel(delta,noise,margin)
            probs=(pi@p)[np.arange(len(p)),goal]
            nll=-float(np.log(probs).mean())
            if best is None or nll<best[0]:best=nll,noise,margin
    return best

def entropy(p):return -xlogy(p,p).sum(-1)
def signals(p,w,d):
    # p[q,c,s] for question q, view c and reply s. d[t,c] is the signed target probability.
    likelihood=w@p
    entropy1=entropy(likelihood)
    per_view=xlogy(p,p/likelihood[:,None,:]).sum(2)
    information=per_view@w
    bottom=np.abs(d@w).mean()
    # Joint P(positive,answer) minus P(negative,answer). No division by a tiny probability.
    moves=(p.transpose(0,2,1)@(w[:,None]*d.T))
    gain=.5*(np.abs(moves).sum(1).mean(1)-bottom)
    return dict(doubt=entropy1,disagreement=information,consequence=gain),per_view,moves
def check():
    rng=np.random.default_rng(9873)
    p=channel(rng.normal(size=(7,5)),.7,.5)
    w=softmax(rng.normal(size=5))
    d=rng.uniform(-1,1,size=(11,5))
    scores,detail,moves=signals(p,w,d)
    worst=0.
    for j in range(len(p)):
        g=0.
        for reply in range(3):
            mass=w*p[j,:,reply]
            gain=np.maximum(0,d@(mass/mass.sum())).mean()-np.maximum(0,d@w).mean()
            g+=mass.sum()*gain
        worst=max(worst,abs(g-scores['consequence'][j]))
    equal=np.broadcast_to(np.array([.5,0.,.5]),(1,2,3))
    divided=np.array([[[1.,0.,0.],[0.,0.,1.]]])
    flat=np.full(2,.5)
    assert np.allclose((flat@equal),(flat@divided))
    assert np.isclose(entropy(flat@equal)-(entropy(equal)@flat),0)
    assert np.isclose(entropy(flat@divided)-(entropy(divided)@flat),np.log(2))
    assert worst<1.e-10 and (detail>=-1.e-10).all() and (scores['consequence']>=-1.e-10).all()
    return dict(worst=worst,same_average=True,information_nats=[0.,math.log(2)])

def rank(d,w):return np.sign(np.round(d@w,12)).astype(np.int8)
def episode(person,known,targets,panel,pi,temp,reply,run,policy,rng,log=False):
    a,b=targets.T
    z=channel(panel[a]-panel[b],*temp)
    d=z[:,:,2]-z[:,:,0]
    q,r=known.T
    available=channel(panel[q]-panel[r],*temp)
    w=pi.copy()
    result=[rank(d,w)]
    used=set()
    steps=skips=safe=exposed=0
    trace=[]
    for step in range(4):
        if not len(known):
            result.append(result[-1])
            continue
        scores,by_expert,moves=signals(available,w,d)
        if policy=='random':idx=int(rng.integers(len(known)))
        else:idx=int(np.argmax(scores[policy]))
        i,j=map(int,known[idx])
        assert i not in used and j not in used
        used.update((i,j))
        prob=available[idx]
        simulated=w[None,:]*prob.T
        simulated/=simulated.sum(1,keepdims=True)
        prospective=np.stack([rank(d,u)for u in simulated])
        final=step==3 or not ((known!=i)&(known!=j)).all(1).any()
        unchanged=(prospective==result[-1]).all(0)
        if final:
            safe+=int(unchanged.sum())
            exposed+=len(unchanged)
        skip=final and bool(unchanged.all())
        skips+=int(skip)
        if skip and run=='short':
            result.append(result[-1])
            break
        answer=reply(person,i,j)
        assert answer in (0,1,2)
        new=w*prob[:,answer]
        new/=new.sum()
        assert np.allclose(new,simulated[answer])
        if log:
            trace.append(dict(step=step,question=[i,j],outcome=answer,views=len(w),
                  mass=w.tolist(),new=new.tolist(),likelihood=prob[:,answer].tolist(),
                  information=by_expert[idx].tolist(),change_in_log_mass=np.log(new/w).tolist(),
                  signals={k:float(v[idx])for k,v in scores.items()},would_stop=skip))
        w=new
        steps+=1
        result.append(rank(d,w))
        assert np.array_equal(result[-1],prospective[answer])
        keep=((known!=i)&(known!=j)).all(1)
        known=known[keep]
        available=available[keep]
    while len(result)<5:result.append(result[-1])
    return np.stack(result),dict(steps=steps,skips=skips,retired=safe,targets=exposed),trace

def pins(name):
    files=['questions_for_people.md','questions_for_people.py','elicitation_score.py','perspectives.py','view_score.py',
        f'panels-{name}.json','../resampling.py']
    return {f:sha(ROOT/f)for f in files}
def forecast_questions(domain):
    checks=check()
    _,models=load_views(domain)
    x,y,(a,b,c),side,group,lang,_,report=data(domain)
    rng=np.random.default_rng(976314)
    pred={k:[] for k in POLICIES}
    evidence=[];quantities=[]
    costs={k:Counter()for k in POLICIES}
    metadata={}
    begin=time.perf_counter()
    for held in (0,1):
        panel=models[f'views50_{held}_panel']
        pi=models[f'views50_{held}_prior']
        nll,*temp=calibrate(x,b,side,held,group,lang,panel,pi)
        metadata[held]=dict(nll=nll,noise=temp[0],margin=temp[1])
        for number,person in enumerate(c):
            # Deliberately pass only availability masks on the target panel.
            targets=pairs(np.flatnonzero((side==held)&(y[person]>0)),group,lang)
            if not len(targets):continue
            known=pairs(np.flatnonzero((side!=held)&(x[person]>0)),group,lang)
            quantities.append(np.c_[np.full(len(targets),number),targets])
            def respond(who,i,j):
                assert who==person and side[i]!=held and side[j]!=held
                assert x[who,i]>0 and x[who,j]>0 and i!=j
                return int(np.sign(x[who,i]-x[who,j]))+1
            for policy in POLICIES:
                args=(person,known,targets,panel,pi,temp,respond)
                primary=policy=='consequence'
                result,tally,steps=episode(*args,'full',policy,rng,primary and len(evidence)<4)
                pred[policy].append(result)
                costs[policy].update(tally)
                if primary:
                    short,stats,_=episode(*args,'short',policy,rng)
                    assert stats['steps']==tally['steps']-tally['skips'] and np.array_equal(short,result)
                    if len(steps)>=3:evidence.append(dict(initial=pi.tolist(),steps=steps,panel=held))
        print(domain,held,costs['consequence'],round(time.perf_counter()-begin,1),flush=True)
    table={k:np.hstack(v)for k,v in pred.items()}
    table['rows']=np.vstack(quantities)
    dest=CACHE/f'active-{domain}.npz'
    assert len(evidence)==4
    if not dest.exists():np.savez(dest,**table)
    else:
        with np.load(dest)as earlier:
            for k,v in table.items():assert np.array_equal(earlier[k],v)
    trial=CACHE/f'active-traces-{domain}.json'
    put(trial,evidence)
    put(ROOT/f'active-{domain}.json',dict(status=checks,noise=metadata,counts=costs,digest=sha(dest),examples=sha(trial),
                    lock=sha(ROOT/f'active-lock-{domain}.json')))
if __name__=='__main__':
    assert __debug__
    for name in sys.argv[1:]:
        put(ROOT/f'active-lock-{name}.json',pins(name))
        forecast_questions(name)
