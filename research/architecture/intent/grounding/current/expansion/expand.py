"""Frozen file-review policies. No scoring labels are imported into this module."""
from graph import *
from sklearn.ensemble import ExtraTreesClassifier
from threadpoolctl import threadpool_limits

def learn(exclude,py):
    X=[];Y=[];W=[];source={}
    for repo in sorted(py-{exclude}):
        f=out/(repo.replace('/','__')+'.train.npz')
        if not f.exists():continue
        with np.load(f) as t:
            x,y=t['features'],t['labels']
            assert len(set(t['commits'].tolist()))==len(t['lengths'])
            source[repo]=len(t['lengths'])
            for labels in np.split(y,np.cumsum(t['lengths'])[:-1]):
                W.append(np.where(labels,.5/labels.sum(),.5/(~labels).sum()))
            X.append(x);Y.append(y)
    model=ExtraTreesClassifier(n_estimators=96,max_depth=16,min_samples_leaf=2,max_features='sqrt',
                              random_state=4417,n_jobs=2)
    model.fit(np.vstack(X),np.concatenate(Y),sample_weight=np.concatenate(W))
    return model,source

def choose(base,ordered,budget,keep=False):
    first=5 if keep else 2
    slots=2 if budget==5 else 4
    answer=list(base[:first])
    for j in ordered:
        if int(j) not in answer:answer.append(int(j))
        if len(answer)==first+slots:break
    for j in base:
        if len(answer)>=budget:break
        if j not in answer:answer.append(j)
    assert len(set(answer))==len(answer)==budget and answer[:first]==base[:first]
    return answer

def run():
    assert __debug__
    for line in (ROOT/'frozen.txt').read_text(encoding='utf-8-sig').splitlines():
        name,sha=line.split()
        assert digest((ROOT/name).read_bytes())==sha.lower()
    py={r[0] for r in requests()}
    records=rows()
    t=time.perf_counter()
    results=[]
    for excluded in [None]+sorted(py):
        model,training=learn(excluded,py)
        subset=[row for row in records if (row['project']==excluded if excluded else row['project'] not in py)]
        for row in subset:
            started=time.perf_counter()
            key=row['id']
            base=row['ranks']['passage']
            assert len(set(base))==10
            assert row['project'] not in training
            with np.load(out/(key+'.npz')) as z:
                assert z['commit'].item()==row['commit'] and z['anchor'].item()==base[0]
                x,co=z['features'],z['prior']
            s=model.predict_proba(x)[:,1]
            n=len(x)
            # Secondary priority for ties is original rank, then index.
            tie=np.arange(n)+10
            tie[base]=np.arange(10)
            def rank(v,positive=False):
                order=np.lexsort((tie,-v))
                return order[v[order]>0] if positive else order
            # Rotate every relation score, preserving the candidate set.
            rotated=np.roll(s,max(1,n//2))
            options={'folder':rank(x[:,9],True),'identifier':rank(x[:,0],True),
                'coedit':rank(co[:,2],True),'learned':rank(s),'rotated':rank(rotated)}
            answers={}
            for budget in (5,10):
                selected={'baseline':base[:budget]}
                for k,order in options.items():selected[k]=choose(base,order,budget)
                if budget==10:selected['conservative']=choose(base,options['learned'],budget,True)
                answers[str(budget)]=selected
            results.append(dict(id=key,repo=row['project'],commit=row['commit'],seed=base[0],
                candidates=n,answers=answers,training=training,permission=None,active=False,
                ms=1000*(time.perf_counter()-started)))
        print(excluded or 'transfer',len(subset),'training events',sum(training.values()),flush=True)
    assert len(results)==len(set(r['id'] for r in results))==800
    f=ROOT/'proposals.json'
    f.write_text(json.dumps(results))
    info=dict(sha=digest(f.read_bytes()),seconds=time.perf_counter()-t,
              peak_mib=psutil.Process().memory_info().peak_wset/2**20)
    (ROOT/'lock.json').write_text(json.dumps(info,indent=2))
    print(info)
if __name__=='__main__':
    with threadpool_limits(limits=2):run()
