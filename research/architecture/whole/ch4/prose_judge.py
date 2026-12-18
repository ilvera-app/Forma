"""Separate retrospective scorer. Resample whole 100-task assignments together."""
from literary import *
from resampling import comparisons
def run():
    assert pins()==load(ROOT/'literary-lock.json')
    source=load(ROOT/'literary-forecast.json')
    assert source['lock']==sha(ROOT/'literary-lock.json')and sha(T/'predictions.npz')==source['archive']
    data=material()
    known,y=label_task(data)
    labels=[];kind=[];root_overlap=0;counts=[]
    for k,train,test,peers,feedback,query in splits(data,known):
        assert query.tolist()==source['sets'][k]['query']
        assert np.all(known[query][:,test])
        labels.append(y[query][:,test])
        kind.extend([data[i]['type']for i in query for j in test])
        counts.extend((y[feedback][:,test]!=0).sum(0).tolist())
        def roots(i):
            return {v.split('_')[0] for v in [data[i]['text1_id'],data[i]['text2_id']] if re.fullmatch('PG[0-9]+_[0-9]+',v)}
        existing=set.union(*(roots(i)for i in [*train,*feedback]))
        root_overlap+=sum(bool(roots(i)&existing) for i in query)
    truth=np.array(labels)
    assert truth.shape==(20,70,3)
    with np.load(T/'predictions.npz')as f:
        assert set(f.files)==set(source['models'])
        proposals={k:v.copy()for k,v in f.items()}
    active=truth!=0
    human=np.array(kind).reshape(truth.shape)=='human_vs_human'
    split=((truth.min(2)<0)&(truth.max(2)>0))[:,:,None]
    decisive=(truth!=0).all(2)[:,:,None]
    unanimous=~split&decisive
    results={}
    groups=np.broadcast_to(np.arange(20)[:,None,None],truth.shape)
    for name,q in [('all',active),('human',active&human),('cross',active&~human),('divided',active&split),
                   ('human_divided',active&human&split),('unanimous',active&unanimous)]:
        assert q.sum()>0
        hits={k:.5*(truth[q]*np.sign(np.round(v[q],10))+1)for k,v in proposals.items()}
        for b in BUDGET:hits['other'+str(b)]=.5*(hits.pop('other1_'+str(b))+hits.pop('other2_'+str(b)))
        diffs={'vs_'+k:hits['personal30']-hits[k]for k in ('shared','other30','generic30','particles30','producer','style')}
        results[name]=dict(decisive=int(q.sum()),scores=comparisons(dict(**hits,**diffs),groups[q]))
    s=results['all']['scores']
    out=dict(answers=truth.size,eligible=int(active.sum()),undecided=int((~active).sum()),divided=int(split.sum()),
            unanimous=int(unanimous.sum()),known_gutenberg_overlap_tasks=root_overlap,
            support_min_median_max=np.percentile(counts,[0,50,100]).tolist(),tested=results,
            primary_pass=all(s['vs_'+k]['lo']>0 for k in ('shared','generic30','other30')),
            name='personal30',scored=sha(ROOT/'literary-forecast.json'),permission=None,chapter=False)
    put(ROOT/'literary-results.json',out)
    print({k:v for k,v in out.items()if k!='tested'},flush=True)
    for k,d in results.items():
        print(k,d['decisive'],{i:round(v['mean'],4)for i,v in d['scores'].items()if i in ('left','length','style','producer','shared','generic30','personal30','other30','particles30')},flush=True)
if __name__=='__main__':
    assert __debug__
    run()
