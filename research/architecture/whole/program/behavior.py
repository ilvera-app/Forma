"""Post-forecast grade keeping raw, behavioral, codebook and assisted decisions distinct."""
from forecasting import *
from records import grades,value_key
from witness import certificate
from inquiry import simulated
from impact import compare as impact_comparison
from collections import defaultdict

def possible(d,j,g):
    s,a,conditions=signature(g)
    tests=[k for k,o,v in conditions]
    if len(conditions)>4 or s in tests or len(set(tests))!=len(tests):return 'fields'
    attrs=d.rows('c',j)
    if a not in (0,3)and not attrs[s,0]:return 'output'
    options={(int(x[0]),value_key(v)) for x,v in zip(d.rows('ptr',j),d.bank[j],strict=True)}
    for k,o,v in conditions:
        if (k,v)not in options:return 'literal'
        if o!=0 and not attrs[k,0]:return 'predicate'
    return 'present'

def grade_one(d,pred,j,query,table,ref,probe,physical,full_check=False):
    target=ref['target']
    actual=signature(target)
    options=proposals(d,pred,j)
    p=options[0]
    signatures=[signature(x)for x in options]
    f=signatures[0]
    assert query['id']==ref['id']==probe['id']
    mv=signature(asprogram(d,j,pred['moved'][j]))
    w=np.exp(pred['logp'][j,:len(options)])
    mask=tuple(ref['prior'])
    assert not mask[0]
    r=dict(index=int(j),table=query['table'],exact=f==actual,projection=f[0]==actual[0],reduction=f[1]==actual[1],
        restrictions=f[2]==actual[2],number=len(actual[2]),availability=possible(d,j,target),p=float(w[0]),
        held_mass=float(w.sum()),seen=mask,rank=(signatures.index(actual)+1 if actual in signatures else 0),
        permuted=mv==actual,changed=mv!=f,behavior=False,equivalent=False,impact=False,native_execution=False,
        supported=False,unsupported=[],automatic_permission=False)
    t=table['types']
    try:canonical=parse(t,target)
    except Unsupported as e:
        r['unsupported'].append('label '+str(e))
        return r
    try:
        witness=certificate(t,p,canonical,physical)
        r['equivalent']=witness is None
        r['certificate']='equal'if witness is None else str(len(witness))
    except Unsupported as e:r['unsupported'].append('witness '+str(e))
    try:
        world=Interventions(table)
        after=world.answer(canonical);before=world.answer(p)
        src=world.predict(p);truth=world.predict(canonical)
        assert probe['effects'][0]==src
        by=impact_comparison(src,truth,len(t))
        r['impact']=by['exact'];r['sensitivity']=by
        r['behavior']=near(before,after)
        r['strict_behavior']=before==after
        physical.replace(t,world.rows)
        original=physical.run(p)
        intended=physical.run(canonical)
        r['native_execution']=near(original,intended)
        r['engine_difference']=not (near(original,before)and near(intended,after))
        r['supported']=not r['engine_difference']
        if full_check:
            assert world.detached(canonical,physical)==truth
            assert world.detached(p,physical)==src
            r['mutation_checks']=2*len(t)
        if r['equivalent']:assert r['behavior']and r['impact']
    except Unsupported as e:
        r['unsupported'].append('execution '+str(e))
        world=None
    try:
        book=inquire(table,options,pred['logp'][j],j)
        assert book.digest()==probe['book']
        positive=0
        eflags=[]
        for i,k in enumerate(book.plans):
            eq=certificate(t,k,canonical) is None
            if eq:positive+=1
            eflags.append(eq)
        r['contains_equivalent']=bool(positive)
        r['code']=dict(length=len(book.inspections),repeats=book.replicas,classes=len(book.anonymous),
            stimuli=len(book.x),covered=positive,one=book.memo[book.full,1][0],two=book.memo[book.full,2][0])
        assists=simulated(book,canonical)
        if world is not None:
            current=world.answer(canonical)
            matches=[k for k,v in enumerate(options)if near(world.answer(v),current)]
            assists['given_result']=(matches[0]if matches else -1,len(matches),1)
        r['assisted']={}
        for name,(i,available,cost)in assists.items():
            same=i>=0 and signatures[i]==actual
            equivalent=i>=0 and eflags[i]
            if positive and name in ('one_bad','redundant'):assert equivalent
            r['assisted'][name]=dict(found=same,behavior_class=equivalent,reads=cost,answered=i>=0,
                    rank=i+1,remaining=available,mistaken_singleton=available==1 and not same)
    except Unsupported as e:
        r['unsupported'].append('book '+str(e))
    return r

def normalized(rows):
    if not rows:return dict(n=0)
    simple=['exact','projection','reduction','restrictions','permuted','changed','impact','native_execution',
            'supported','behavior','strict_behavior','equivalent','contains_equivalent','engine_difference','automatic_permission']
    out={k:sum(bool(r.get(k,False)) for r in rows) for k in simple}
    out.update(n=len(rows),top2=sum(0<r['rank']<=2 for r in rows),top8=sum(r['rank']>0 for r in rows),
               incidental=sum(r['behavior']and not r['equivalent']for r in rows),
               same_answer_wrong_role=sum(r['behavior']and not r['exact'] for r in rows),
               role_unidentified=sum(r['equivalent']and not r['exact']for r in rows))
    return out

def summary(rows):
    n=len(rows)
    out=normalized(rows)
    assert n
    subsets={'many':lambda r:r['number']>=2,'unseen':lambda r:not r['seen'][3],
             'distinct':lambda r:not any(r['seen']),
             'cold_many':lambda r:r['number']>=2 and not any(r['seen']),
             'seen_schema':lambda r:r['seen'][3],'seen_prompt':lambda r:r['seen'][-1],
             'repeated_rows':lambda r:r['seen'][1]}
    subsets.update({str(j):lambda r,k=j:r['number']==k for j in range(5)})
    by={k:normalized([r for r in rows if cond(r)])for k,cond in subsets.items()}
    risk={}
    for prob in [.5,.8,.9,.95,.98,.99,.995,.999,.9999]:
        decided=[r for r in rows if r['p']>=prob]
        risk[str(prob)]=dict(decided=len(decided),errors=sum(not r['exact']for r in decided),
                counterexamples=sum(not r['equivalent']for r in decided),withheld=n-len(decided))
    coverage=dict(answers=sum(1 for r in rows if 'assisted'in r),mean_mass=np.mean([r['held_mass']for r in rows]),
               mean_best=np.mean([r['p']for r in rows]),brier=np.mean([(r['p']-r['exact'])**2 for r in rows]))
    histogram=[]
    for i in range(10):
        group=[r for r in rows if min(9,int(r['p']*10))==i]
        if group:histogram.append(dict(bucket=i,n=len(group),reliability=sum(r['exact']for r in group)/len(group),
                     confidence=sum(r['p']for r in group)/len(group)))
    codes=[r['code']for r in rows if 'code'in r]
    stats={k:float(np.mean([v[k]for v in codes])) for k in ('length','repeats','classes','stimuli','covered','one','two')}if codes else {}
    supports=[r['sensitivity']for r in rows if 'sensitivity'in r]
    secondary={k:sum(x[k]for x in supports)for k in ('missed','extra','positive','negative')}
    eligible=[x['ranking']for x in supports if x['ranking']is not None]
    secondary.update(eligible=len(eligible),choice=sum(eligible)/max(1,len(eligible)),n=len(supports))
    assisted={}
    for method in ['one','two','greedy','random','given_result','redundant','one_bad']:
        pairs=[(r,r['assisted'][method])for r in rows if method in r.get('assisted',{})]
        assisted[method]=dict(graded=len(pairs),exact=sum(v['found']for r,v in pairs),behavior=sum(v['behavior_class']for r,v in pairs),
                offered=sum(v['answered']for r,v in pairs),questions=sum(v['reads']for r,v in pairs),
                unknown_correctly_refused=sum(not r['contains_equivalent']and not v['answered']for r,v in pairs),
                wrongly_forced=sum(v['answered']and not v['behavior_class'] for r,v in pairs),
                unsafe_unique=sum(v['mistaken_singleton'] for r,v in pairs),
                harmed=sum(r['exact']and not v['found']for r,v in pairs))
    return dict(raw=out,subsets=by,mass=coverage,calibration=histogram,thresholds=risk,secondary=secondary,
                certificates=Counter(r.get('certificate','none')for r in rows),offer=Counter(r['availability']for r in rows),
                physical_mutations=sum(r.get('mutation_checks',0)for r in rows),
                unavailable=Counter(v for r in rows for v in r['unsupported']),questions=stats,assisted=assisted)
def evaluate(d,pred,probes,ix):
    if d.split=='test':
        from sealed import check_all
        check_all()
    labels=grades(d.split)
    public,tables=unlabelled(d.split)
    results=[]
    start=time.perf_counter()
    with Physical()as physical:
        for i,j in enumerate(ix):
            q=public[j]
            table=tables[q['table']]
            record=grade_one(d,pred,j,q,table,labels[j],probes[str(j)],physical,int(j)%67==0)
            results.append(record)
            if (i+1)%2000==0:print('checked',i+1,round(time.perf_counter()-start,1),flush=True)
    stats=summary(results)
    return stats,results
def dev(tag):
    meta=load(RAW/(tag+'-dev-meta.json'));f=RAW/(tag+'-dev.npz')
    probes=load(RAW/(tag+'-dev-probes.json'))
    assert meta['forecasts']==sha(f) and meta['source']==sha(D/'forecasting.py')
    r,data=evaluate(Data('dev'),restore(f),probes,meta['selection'])
    print(r['raw'],r['offer'],r['questions'],flush=True)
    print(r['assisted'],flush=True)
    put(D/('behavior-'+tag+'.json'),r)
    put(RAW/('behavior-'+tag+'.json'),data)
if __name__=='__main__':dev(sys.argv[1])
