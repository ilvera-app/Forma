"""Hierarchical utility on images with a supplied project direction. All alternatives stay in one set."""
from supply import *
sys.path.insert(0,str(ROOT.parent/'preference'))
import estimators as old
import numpy as np
from scipy.linalg import solve
from scipy.spatial.distance import cdist
D0=ROOT.parent/'preference/raw'
def pins():
    paths=['designer.md','designer.py','alignment.py','alignment.json','visual-design.json','../preference/estimators.py','../preference/assessment.py','../resampling.py']
    return {f:sha(ROOT/f) for f in paths}|{f:sha(D0/f) for f in ['fit-cases.json','fit-grades.json','test-cases.json','test-forecasts.json','popularity.json']}
def read_sensors():
    assert sha(CACHE/'alignment.npz')==load(ROOT/'alignment.json')['arrays']
    assert sha(CACHE/'visual-design.npz')==load(ROOT/'visual-design.json')['cache']
    link=np.load(CACHE/'alignment.npz')
    dino=np.load(CACHE/'visual-design.npz')
    prompts={k:v.astype(float)for k,v in zip(link['prompts'],link['text'])}
    d={k:(h,v.astype(float))for k,h,v in zip(dino['ids'],dino['hashes'],dino['signals'])}
    assert all(d[k][0]==h for k,h in zip(link['ids'],link['hashes']))
    vis={k:(d[k][1],v.astype(float)) for k,v in zip(link['ids'],link['visual'])}
    return vis,prompts

def unit(v):
    return v/np.linalg.norm(v,axis=-1,keepdims=True).clip(min=1.e-10)
def directions(train,query,sensors,alter):
    vis,prompts=sensors
    items=[x for g in train+query for x in g['ids']]
    em=np.array([vis[x][0]for x in items])
    cl=np.array([vis[x][1] for x in items])
    source=np.array([prompts[g['prompt']]for g in train])
    after=np.array([prompts[g['prompt']]for g in query])
    if alter:after=np.roll(after,1,axis=0)
    tx=np.vstack([source,after]).repeat(4,axis=0)
    v=unit(cl)
    common=unit(tx.mean(1))
    align=np.sum(v[:,None]*tx,axis=2)
    topics=unit(v*common)
    near=np.stack([m@np.mean(m,0) for m in unit(cl).reshape(-1,4,cl.shape[1])]).reshape(-1,1)
    near_d=np.stack([m@np.mean(m,0)for m in unit(em[:,0]).reshape(-1,4,em.shape[-1])]).reshape(-1,1)
    n=len(source)*4
    def std(z):
        centered=old.center(z)
        a=centered[:n]
        return centered/(np.mean(a*a)*a.shape[1])**.5
    geom=old.representation(train,query,old.VISUAL)
    boards=[std(h) for h in em.transpose(1,0,2)]
    style=np.hstack([.31*h for h in boards]+[std(v)*.52,std(np.vstack(geom[:2]))*.35,std(np.hstack([near,near_d]))*.18])
    delta=np.hstack([std(align)*.4,std(topics)*.42])
    return dict(visual=style,alignment=delta,full=np.hstack([style,delta])),common,n
def predictor(inputs,prompts,n,rows,labels):
    ref=inputs[:n]
    gram=inputs@ref.T
    distance=cdist(inputs,ref,'sqeuclidean')
    response=(.75*gram+.25*np.exp(-.6*distance))*(.8+.2*(prompts@prompts[:n].T))
    k=old.center(old.center(response).T).T
    a=k[np.ix_(rows,rows)]
    c=k[n:,rows]
    value=labels.mean(1,keepdims=True)
    common=c@solve(a+.8*np.eye(len(a)),value,assume_a='pos')
    deviation=c@solve(a+2.*np.eye(len(a)),labels-value,assume_a='pos')
    return common,deviation
def direction_fit(items,outcome,sensors,train,query):
    result=[{}for _ in items]
    for track in old.TRACKS:
        ref=old.pack(train,track)
        q=old.pack(query,track)
        assert not {x['cluster']for x in ref}&{x['cluster']for x in q}
        owners=sorted({w for z in ref for p in z['entries'].values()for w in p})
        assert len(owners)==5
        inputs,common,n=directions(ref,q,sensors,False)
        other,changed,m=directions(ref,q,sensors,True)
        assert m==n
        src=load(D0/'popularity.json')
        sources=sorted({src[im]['source']for g in ref for im in g['ids']})
        onehot=np.array([[src[im]['source']==s for s in sources]for g in ref for im in g['ids']],float)
        a,b=old.filtered(inputs['full'][:n],inputs['full'][n:],onehot)
        masked=np.vstack((a,b))
        for axis in sorted({k for r in q for k in r['entries']}):
            _,rows,truth=old.cube(ref,outcome,axis,owners)
            f,delta=predictor(inputs['full'],common,n,rows,truth)
            models={'personal':f+delta,'population':np.broadcast_to(f,delta.shape),'exchanged':f+np.roll(delta,1,1)}
            for name,signal,t in [('wrong_brief',other['full'],changed),('appearance',inputs['visual'],np.ones((len(common),1))),
                   ('links',inputs['alignment'],common),('debias',masked,common)]:
                u,v=predictor(signal,t,n,rows,truth)
                models[name]=u+v
            for i,g in enumerate(q):
                if axis not in g['entries']:continue
                for j,p in enumerate(owners):
                    target=g['entries'][axis][p]
                    assert items[target]['axis']==axis and items[target]['who']==p
                    result[target]={k:v[i*4:i*4+4,j].tolist() for k,v in models.items()}
    assert all(result)
    return result
def predict():
    people=old.records('test')
    train=old.records('fit')
    grades=old.training()
    states=read_sensors()
    result=direction_fit(people,grades,states,train,people)
    inverse=[dict(x,choices=x['choices'][::-1]) for x in people]
    mirrored=direction_fit(inverse,grades,states,train,inverse)
    drift=max(float(np.max(abs(np.array(a[k])-np.array(b[k][::-1]))))for a,b in zip(result,mirrored)for k in a)
    assert drift<.00001
    other=load(D0/'test-forecasts.json')['predictions']
    assert len(people)==len(other)
    for r,x,z in zip(people,result,other):
        controls=['remember','popular','convention','individual_popular']
        if r['axis']=='preference':controls+=['technical','independent']
        for k in controls:x[k]=z[k]
    dest=CACHE/'designer-forecasts.json'
    put(dest,result)
    put(ROOT/'design-committed.json',dict(drift=drift,rows=len(result),forecasts=sha(dest),method=sha(ROOT/'designer-lock.json')))
    print('forecasts',len(result),'drift',drift,flush=True)
def score():
    from assessment import observe
    from resampling import comparisons
    commit=load(ROOT/'design-committed.json')
    assert commit['method']==sha(ROOT/'designer-lock.json') and commit['forecasts']==sha(CACHE/'designer-forecasts.json')
    rows=old.records('test')
    output=load(CACHE/'designer-forecasts.json')
    labels=load(D0/'test-grades.json')
    primary={}
    for axis in sorted({r['axis'] for r in rows}):
        eligible=[j for j,r in enumerate(rows) if r['axis']==axis]
        names,result,guess,truth=observe([output[j]for j in eligible],[labels[j]for j in eligible])
        persons=[rows[j]['who'] for j in eligible]
        groups=[rows[j]['cluster']for j in eligible]
        tracks=[rows[j]['track']for j in eligible]
        score={k:result[:,j].mean(1)for j,k in enumerate(names)}
        p=score['personal']
        gains={'vs_'+k:p-score[k] for k in ('population','popular','exchanged','appearance','links','wrong_brief','convention','remember','independent','individual_popular') if k in score}
        metrics=comparisons(dict(**score,**gains),groups)
        people=[]
        for subject in sorted(set(persons)):
            sel=np.asarray(persons)==subject
            people.append({k:float(v[sel].mean())for k,v in score.items()})
        segments={t:{k:float(v[np.array(tracks)==t].mean())for k,v in score.items()}for t in set(tracks)}
        improved=sum(d['personal']>max(d['exchanged'],d['population']) for d in people)
        moves=(guess[:,names.index('personal')]!=guess[:,names.index('wrong_brief')])
        target=p.mean()>=.7 and min(gains['vs_popular'].mean(),gains['vs_convention'].mean())>=.10
        holds=all(metrics['vs_'+k]['lo']>0 for k in ('population','exchanged','independent','individual_popular') if k in score)
        holds=holds and all(t['personal']>max(t['population'],t['exchanged']) for t in segments.values())
        primary[axis]=dict(estimate=metrics,tracks=segments,people=people,improved=improved,
                  changed_by_prompt=int(moves.sum()),numbers=bool(target),personal_signal=bool(holds and improved>len(people)/2))
        if axis=='preference':
            print(len(people),improved,{k:round(v['mean'],4)for k,v in metrics.items()},flush=True)
    put(ROOT/'designer-results.json',dict(source=sha(ROOT/'design-committed.json'),cases=len(rows),scores=primary,exposed=True,permission=None))
if __name__=='__main__':
    assert __debug__
    for cmd in sys.argv[1:]:
        if cmd=='freeze':put(ROOT/'designer-lock.json',pins())
        elif cmd=='forecast':
            assert load(ROOT/'designer-lock.json')==pins()
            predict()
        elif cmd=='score':
            assert load(ROOT/'designer-lock.json')==pins()
            score()
        else:raise ValueError(cmd)
