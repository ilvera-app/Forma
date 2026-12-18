"""Independent grading of blinded inferences using the complete software input table."""
from collections import Counter
import itertools,random,time,sys
import numpy as np
from design import D,N,RAW,read,sha,save
from observer import verify,learn,restore,dump,SOURCES,GROUPS
from relation import forward,inverse

SIZE=1<<N
DOMAIN=tuple(range(SIZE))
ALL=(1<<SIZE)-1
POS=[sum(1<<x for x in DOMAIN if x&(1<<i))for i in range(N)]
ALL_BITS=SIZE-1
REGIMES=('full','masked','bad','masked_bad')

def native(values):
    rows=[tuple(values[str(x)])for x in DOMAIN]
    assert set(map(int,values))==set(DOMAIN)
    columns=[]
    for col in zip(*rows,strict=True):
        changed=any(col)
        cause=[i for i in range(N)if any(col[x]!=col[x^(1<<i)]for x in DOMAIN)]
        yes=sum((1<<x)for x,b in enumerate(col)if b)
        columns.append(dict(changed=changed,degree=len(cause),args=cause,traces=(ALL^yes,yes)))
    return rows,columns

def world(columns,obs,bad,include=None):
    # Evaluate all 1,024 possible native rows in parallel as integer sets.
    exact,one=ALL,0
    for i,(c,b)in enumerate(zip(columns,obs,strict=True)):
        if b is None or include is not None and not include[i]:continue
        filter=c['traces'][b]
        if bad:one=(one&filter)|(exact&~filter)
        exact&=filter
    states=exact|one
    if not states:return None
    forced=(sum((1<<k)for k,v in enumerate(POS) if not states&~v),
            sum((1<<k)for k,v in enumerate(POS) if not states&v))
    return forced,states

def evidence(row,x,regime):
    obs=list(row)
    if 'masked'in regime:
        for i in range(len(obs)):
            if (i+x)%3==0:obs[i]=None
    if 'bad'in regime:
        visible=[i for i,b in enumerate(obs) if b is not None]
        loc=random.Random(x*153697+9215).choice(visible)
        obs[loc]^=1
    return tuple(obs)

def direct(rows,columns,model,states):
    v=Counter()
    for x in states:
        v['samples']+=1
        output=forward(model,x)
        v['exact_vectors']+=int(output==rows[x])
        v['correct_on_known_vectors']+=int(all(a is None or a==b for a,b in zip(output,rows[x])))
        for c,b,a in zip(columns,rows[x],output):
            v['cells']+=1
            if c['changed']:v['active_cells']+=1
            if b:v['positive_cells']+=1
            if a is None:
                v['withheld']+=1
                continue
            if a==b:
                v['correct']+=1
                if c['changed']:v['active_correct']+=1
                if b:v['positive_recovered']+=1
            else:
                v['wrong']+=1
                v['in_class_wrong']+=int(c['degree']<=2)
    return v

def dependencies(rows,columns,model):
    m=Counter()
    for i,(c,f)in enumerate(zip(columns,model,strict=True)):
        m['channels']+=1
        m['degree_'+str(c['degree'])]+=1
        if c['changed']:m['active']+=1
        if 0<c['degree']<=2:m['active_local']+=1
        if f is None:
            m['unknown']+=1
            if c['degree']>2:m['unmodeled_high_order']+=1
        else:
            m['fitted']+=1
            if all(f(x)==rows[x][i]for x in DOMAIN):
                assert tuple(c['args'])==f.args
                m['exact_functions']+=1
                if c['changed']:m['active_local_recovered']+=1
            else:
                m['plausible_wrong']+=1
                m['in_class_wrong']+=int(c['degree']<=2)
    return m

def judge_forces(rows,columns,model,states,regime,details):
    use=tuple(f is not None for f in model)
    bad=int('bad'in regime)
    counts=Counter()
    records=[]
    times=[]
    for x in states:
        obs=evidence(rows[x],x,regime)
        gold,possible=world(columns,obs,bad)
        partial,within=world(columns,obs,bad,use)
        assert possible&(1<<x) and within&(1<<x)
        start=time.perf_counter_ns()
        forced=inverse(N,model,obs,bad)
        times.append((time.perf_counter_ns()-start)/1000)
        counts['queries']+=1
        counts['bits']+=N
        counts['distinct_states']+=int(possible.bit_count()==1)
        counts['conflicts']+=int(forced is None)
        counts['identical_to_usable']+=int(forced==partial)
        if details:records.append((x,forced,gold,possible.bit_count()))
        if forced is None:forced=(0,0)
        assert not forced[0]&forced[1]
        for j,key in enumerate(('true','false')):
            relevant=gold[j]
            decided=forced[j]
            truth=x if not j else ALL_BITS^x
            counts['forced_'+key]+=decided.bit_count()
            counts['identifiable_'+key]+=relevant.bit_count()
            counts['verified_'+key]+=(decided&relevant).bit_count()
            counts['identifiable']+=relevant.bit_count()
            counts['usable']+=partial[j].bit_count()
            counts['verified']+=(decided&relevant).bit_count()
            counts['unjustified']+=(decided&~relevant).bit_count()
            counts['outright_wrong']+=(decided&~truth).bit_count()
            counts['missed']+=(relevant&~decided).bit_count()
    counts['ambiguous']=counts['bits']-counts['identifiable']
    counts['unresolved']=counts['bits']-counts['forced_true']-counts['forced_false']
    return counts,np.percentile(times,[50,95]).tolist(),records

def nearest(rows,columns,train,states):
    prototypes=(0,*train)
    stats=Counter()
    for x in states:
        a=min(prototypes,key=lambda q:(q^x).bit_count())
        b=min(prototypes,key=lambda q:sum(u!=v for u,v in zip(rows[x],rows[q])))
        stats['cases']+=1
        stats['cells']+=len(columns)
        stats['forward_correct']+=sum(u==v for u,v in zip(rows[x],rows[a]))
        stats['vectors']+=int(rows[x]==rows[a])
        stats['identities']+=int(x==b)
        stats['guessed']+=N
        stats['wrong']+=(b^x).bit_count()
        (yes,no),_=world(columns,rows[x],0)
        stats['unjustified']+=N-(yes|no).bit_count()
        stats['missed']+=((b^x)&(yes|no)).bit_count()
    return stats

def audit():
    start=time.perf_counter()
    spec,trained=verify()
    plan=spec['query']
    primary=plan['separated']
    overall=Counter()
    groups={}
    costs={}
    all_controls={}
    alerts=[]
    counts=Counter()
    for source in SOURCES:
        cases=RAW/(source+'-held.json')
        table=read(cases)
        costs[source]={stage:read(RAW/(source+'-'+stage+'-cost.json'))for stage in ('study','held')}
        assert sha(cases)==costs[source]['held']['public']
        for view in GROUPS:
            tag=source+'-'+view
            values=table[view]
            rows,columns=native(values)
            g={}
            controls={}
            previous=None
            for name,queries in plan.items():
                sample={str(x):values[str(x)]for x in queries}
                states=sorted(set(range(1,SIZE))-set(queries))
                common=sorted(set(states)-set(primary))
                for fault,stage in [(False,'clean'),(True,'fault')]:
                    model=learn(sample,queries,fault)
                    restore_fit=name=='separated'
                    if restore_fit:
                        assert dump(model)==trained[tag][stage]
                        model=restore(trained[tag][stage])
                    m=dependencies(rows,columns,model)
                    out=direct(rows,columns,model,states)
                    predicted=dict(maps=m,effects=out)
                    if restore_fit:
                        if stage=='clean':
                            previous=model
                            g['nearest']=nearest(rows,columns,queries,states)
                        else:g['same_fitted_after_fault']=model==previous
                        detail={}
                        for regime in REGIMES:
                            c,q,rec=judge_forces(rows,columns,model,states,regime,True)
                            detail[regime]=dict(counts=c,invert_microseconds_p50_p95=q)
                            overall.update(c)
                            if (c['verified']*10<c['identifiable']*9 or c['unjustified']or c['outright_wrong'] or c['conflicts']):
                                alerts.append([tag,stage,regime])
                            save(RAW/f'{tag}-{stage}-{regime}.json',rec)
                        if (m['active_local_recovered']*10<m['active_local']*9 or m['plausible_wrong'] or out['wrong']):
                            alerts.append([tag,stage,'maps'])
                        counts.update(m)
                        g[stage]=dict(**predicted,inverse=detail)
                    else:
                        mine=restore(trained[tag][stage])
                        pred=direct(rows,columns,model,common)
                        other=direct(rows,columns,mine,common)
                        c,_,_=judge_forces(rows,columns,model,common,'full',False)
                        d,_,_=judge_forces(rows,columns,mine,common,'full',False)
                        controls[name+'-'+stage]=dict(**predicted,paired_forward=[pred,other],paired_inverse=[c,d])
            groups[tag]=g
            all_controls[tag]=controls
            print(tag,dict(g['clean']['maps']),g['same_fitted_after_fault'],alerts,round(time.perf_counter()-start,2),flush=True)
    save(D/'comparisons.json',all_controls)
    results=dict(versions=costs,groups=groups,alerts=alerts,pooled=overall,relationships=counts,
                 separation=spec['distance'],compared=sha(D/'comparisons.json'),locked=sha(D/'lock.json'),
                 models=sha(D/'models.json'),learning=read(D/'milestone.json'),seconds=round(time.perf_counter()-start,4),
                 status='hold'if alerts else 'finite requirements met',authority=0)
    save(D/'outcomes.json',results)
    print(results['status'],overall,flush=True)
if __name__=='__main__':
    assert __debug__
    audit()
