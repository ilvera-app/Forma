"""Independent recount, contamination controls and a diagnostic history curve for stored estimates."""
from response_score import *
from itertools import combinations
import csv
def alignment():
    f=np.load(CACHE/'responses.npz')
    r=f['values'].astype(float)
    names=f['web'].tolist()
    a=np.bincount(r[:,1].astype(int),weights=r[:,2:].mean(1))/np.bincount(r[:,1].astype(int))
    data=[]
    for name in ('train_means_list.csv','test_list.csv'):
        with (CACHE/'calista/ratings'/name).open()as table:
            for row in csv.DictReader(table):
                j=names.index(row['image'][1:].replace('_resized/','/'))
                data.append((a[j],float(row['mean_score'])))
    actual,archive=np.array(data).T
    return dict(n=len(data),correlation=float(np.corrcoef(actual,archive)[0,1]),max_abs=float(abs(actual-archive).max()),
        rounded_means=int(np.sum(abs(actual-archive)<.00001)))
def audit():
    assert load(ROOT/'response-lock.json')==pin()
    record=load(ROOT/'response-forecasts.json')
    assert record['digest']==sha(CACHE/'response-forecasts.npz')
    results=load(ROOT/'response-results.json')
    x,y,(a,b,c),deep,thumb,side,group,info=setup()
    with np.load(CACHE/'response-forecasts.npz') as stored:
        d={key:stored[key] for key in stored.files}
    assert all(not np.intersect1d(u,v).size for u,v in combinations([a,b,c],2))
    t=0
    hit={k:0 for k in ['novel-personal','novel-shared','novel-exchanged','known-personal','known-shared','repeat']}
    total=0
    ties=0
    reversals=0
    example=[]
    for row,h in enumerate(c):
        valid=np.flatnonzero(y[h])
        for l,r in combinations(valid,2):
            if group[l]==group[r] or side[l]!=side[r]:continue
            if y[h,l]==y[h,r]:
                ties+=1
                continue
            if y[h,l]<y[h,r]:l,r=r,l
            total+=1
            points={}
            for k in hit:
                vals=x[h] if k=='repeat'else d[k][row]
                pts=1 if vals[l]>vals[r] else .5 if vals[l]==vals[r] else 0
                hit[k]+=pts
                points[k]=pts
            if points['novel-personal']!=points['novel-shared']:
                reversals+=1
                if len(example)<10:
                    test=np.flatnonzero((side!=side[l])&(y[h]>0))
                    assert l not in test and r not in test
                    example.append(dict(images=[int(l),int(r)],seen=len(test),preferred_value=int(y[h,l]),other_value=int(y[h,r]),
                            personal=points['novel-personal'],shared=points['novel-shared'],repeat=points['repeat']))
    assert total==results['pairs']['decisive'] and ties==results['pairs']['ties']
    assert reversals==results['report']['novel']['sets']['flip']['n']
    for k,count in hit.items():
        tag,key=k.split('-') if k!='repeat' else ('novel','repeat')
        assert abs(results['report'][tag]['estimate'][key]['mean']-count/total)<1.e-10
    check=alignment()
    print(check,hit,example[:2],flush=True)
    # Reconstruct each held forecast after physically blanking both labels of every query.
    rng=np.random.default_rng(10893)
    histories={q:np.zeros_like(d['novel-personal']) for q in (0,1,2,4,8,12,100)}
    error=[]
    for j in (0,1):
        train=np.flatnonzero(side!=j)
        test=np.flatnonzero(side==j)
        assert not set(group[train])&set(group[test])
        xx=x.copy()
        yy=y.copy()
        xx[:,test]=0
        yy[:,test]=0
        known=average(xx,yy)
        scores,k=base(known[a],train,deep,thumb,False)
        w=fit(known[b],scores['shared'],k,train,group)
        assert np.allclose(w,record['weights']['novel'+str(j)],atol=1.e-9)
        priorities=rng.random(known[c].shape)+(known[c]==0)*2
        order=priorities.argsort(1).argsort(1)
        for q,z in histories.items():
            support=known[c]*(order<q)
            for start in range(0,len(c),128):
                sl=slice(start,start+128)
                obs=support[sl]
                features=modifiers(obs,obs>0,scores['shared'],k)
                z[sl,test]=(features@w)[:,test]
        error.append(float(np.max(abs(d['novel-personal'][:,test]-histories[100][:,test]))))
    assert max(error)<1.e-5
    (i,l,r,n),_=observations(x[c],y[c],side,group)
    gold=np.sign(y[c][i,l]-y[c][i,r])
    points={str(q):(1+gold*np.sign(z[i,l]-z[i,r]))*.5 for q,z in histories.items()}
    curves=comparisons(dict(**points,gain=points['100']-points['0']),i)
    print(total,ties,error,{q:round(z['mean'],5)for q,z in curves.items()},flush=True)
    put(ROOT/'taste-audit.json',dict(source=sha(ROOT/'response-results.json'),recount=hit,examples=example,matching=check,
              masked_query_max_error=error,diagnostic_support_curve=curves,code=sha(ROOT/'recheck_people.py')))
if __name__=='__main__':
    assert __debug__
    audit()
