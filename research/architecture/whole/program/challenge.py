"""Certify a candidate against any reply function *inside the grammar*, or withhold."""
from forecasting import Data,unlabelled,proposals,restore,D,RAW,put,load,sha,sys,np,time,signature
from certificate import design,witness_hash,assess
from witness import Unsupported,parse,certificate,Physical,value
from collections import Counter

def make(d,pred):
    public,tables=unlabelled(d.split)
    seals=[]
    for i,rec in enumerate(public):
        t=tables[rec['table']]['types']
        examples=design(t,proposals(d,pred,i))
        seals.append(witness_hash(examples))
    return seals

def grade(d,pred,lst):
    if d.split=='test':
        from sealed import check_all
        check_all()
    from records import grades
    y=grades(d.split)
    public,tables=unlabelled(d.split)
    records=[]
    totals=Counter()
    costs=[]
    with Physical()as physical:
        for i,rec in enumerate(public):
            assert rec['id']==y[i]['id']
            t=tables[rec['table']]['types']
            options=proposals(d,pred,i)
            study=design(t,options)
            assert witness_hash(study)==lst[i]
            totals['cases']+=1
            g=y[i]['target']
            try:q=parse(t,g)
            except Unsupported:
                totals['out_of_domain']+=1
                records.append(None)
                continue
            totals['in_contract']+=1
            cache={}
            def reply(rows,slot):
                if rows not in cache:
                    observed=physical.replace(t,rows).run(q)
                    if observed!=value(rows,q):raise Unsupported('implementations disagree')
                    cache[rows]=observed
                return cache[rows]
            single=assess(study,reply)
            # One simulated bad answer, at the first discrepancy or first response if all would agree.
            forged={}
            if study[0] is not None:
                for rows,expected in study[0]:
                    try:real=reply(rows,0)
                    except Unsupported:continue
                    if real!=expected:
                        forged[rows]=expected
                        break
                if not forged:forged[()]=('changed reply',)
            def adversary(rows,slot):
                if slot==0 and rows in forged:return forged[rows]
                return reply(rows,slot)
            defended=assess(study,adversary,True)
            clean=single['selected'];robust=defended['selected']
            assert clean==robust and single['initial']['verified']==defended['initial']['verified']
            for name,run in [('clean',single),('bad',defended)]:
                idx=run['selected']
                assert run['authority']is None
                totals[name+'_inputs']+=run['cells']
                totals[name+'_calls']+=run['reads']
                totals[name+'_first_calls']+=run['initial']['cost']
                totals[name+'_first_accepted']+=int(run['initial']['verified'])
                totals[name+'_unseen']+=int(run['unavailable']>0)
                if idx is not None:
                    totals[name+'_accepted']+=1
                    equivalent=certificate(t,options[idx],q)is None
                    totals[name+'_wrong_behavior']+=int(not equivalent)
                    totals[name+'_right_structure']+=int(signature(options[idx])==signature(g))
                    assert equivalent,(i,idx)
                else:totals[name+'_withheld']+=1
            baseline=signature(options[0])==signature(g)
            totals['exact_unassisted']+=int(baseline)
            have=any(signature(p)==signature(g)for p in options)
            totals['missing_exact']+=int(not have)
            totals['withheld_outside']+=int(not have and clean is None)
            totals['original_rejected']+=int(not single['initial']['verified'])
            totals['subsequently_recovered']+=int(clean is not None and clean>0)
            totals['exact_recovered']+=int(clean is not None and not baseline and signature(options[clean])==signature(g))
            totals['certified_becomes_wrong']+=int(clean is not None and baseline and signature(options[clean])!=signature(g))
            costs.append([single['reads'],single['cells'],defended['reads'],defended['cells']])
            records.append(dict(clean=single,bad=defended))
            if (i+1)%2000==0:print('reviewed',i+1,flush=True)
    stats=dict(totals=totals,resources=np.quantile(costs,[.5,.95,1.],axis=0).tolist(),
               decision='conditional behavior only',live_permissions=0,by_source='published reference simulation')
    return stats,records

def dev(tag):
    data=Data('dev')
    meta=load(RAW/(tag+'-dev-meta.json'));f=RAW/(tag+'-dev.npz')
    assert sha(f)==meta['forecasts'] and len(meta['selection'])==data.n
    x=restore(f)
    hashes=make(data,x)
    seal=RAW/(tag+'-universal.json')
    put(seal,hashes)
    r,records=grade(data,x,hashes)
    output=dict(grade=r,source=sha(D/'challenge.py'),program=sha(D/'certificate.py'),checks=sha(D/'certificate-check.json'),
         detector=sha(D/'witness.py'),predictions=sha(f),all_experiments=sha(seal))
    put(D/('universal-'+tag+'.json'),output)
    put(RAW/('judgments-'+tag+'.json'),records)
    print(r,flush=True)
if __name__=='__main__':
    assert __debug__
    dev(sys.argv[1])
