"""Post-evaluation diagnostics only. No refit or alteration of any primary result."""
from final import *
from evaluation import grade,combined,compare,check,targets
from views import WIDTH,START,GAP,block,link_matrices,reserve
from collections import Counter

def truncated(p):
    jobs,tests,o,r,y=reserve(p)
    start=START
    end=min(start+WIDTH,len(jobs))
    result=dict(without_future=0.,reversed=0.,blocked=False)
    used=np.unique(r[:o[end]])
    labels=[tests[i]for i in used]
    cols=np.searchsorted(used,r[:o[end]]).astype('i')
    prefix=y[:o[start-GAP]].copy()
    old=np.load(VIEWS/p/(str(start)+'.npy'),allow_pickle=False)
    for option,names,keys in [('without_future',labels,cols),('reversed',labels[::-1],len(labels)-1-cols)]:
        links=link_matrices(jobs[:end],names)
        current,k,h=block(start,end,jobs[:end],o[:end+1],keys,prefix,links,len(names))
        result[option]=float(np.max(np.abs(current-old)))
        assert np.allclose(old,current,atol=2.e-6,rtol=1.e-6)
    try:block(start,end,jobs[:end],o[:end+1],keys,y[:o[end]],links,len(names))
    except ValueError:result['blocked']=True
    assert result['blocked']
    return result

def diagnostics(p,base):
    # The roster might shrink because execution stopped. Mask it at inference for the old tree.
    rows=[]
    for keys,b,x in model.blocks(p):
        for i in range(0,len(x),8192):
            t=x[i:i+8192].copy()
            t[:,keys.index('roster_count')]=100
            rows.append(base['trees']['tree'].predict_proba(t)[:,1].astype('f'))
    with np.load(OUT/(p+'.npz'),allow_pickle=False)as f:
        scores={k:f[k]for k in ('two','drop_job','drop_history','smoothed','equal_mix','original_tree','original_inverse',
                               'original_shuffled','original_time_tree','spelling','size','random')}
    scores['fixed_roster']=np.concatenate(rows)
    full,facts=grade(p,scores,{'two','original_tree','fixed_roster','smoothed','original_time_tree'},True)
    prior=load(D/'results.json')['per_project'][p]
    for k in ('two','original_tree','smoothed','equal_mix'):
        for m,v in full['methods'][k].items():assert np.isclose(v,prior['methods'][k][m],rtol=1.e-10,atol=1.e-12)
    jobs,o,roster,y=targets(p)
    def same(i):
        return np.array_equal(roster[o[i]:o[i+1]],roster[o[i+1]:o[i+2]])
    strict=[j for j,k in enumerate(facts['pairs'])if same(k)]
    table=np.asarray(facts['investigation'])
    same_arms=dict(zip(facts['methods'],table[strict].mean(0).tolist())) if strict else {}
    names=facts['methods']
    shift=abs(full['methods']['two']['attention']-full['methods']['drop_job']['attention'])
    carry=abs(full['methods']['two']['investigate']-full['methods']['drop_history']['investigate'])
    assert shift<1.e-8 and carry<1.e-8
    return dict(visibility=truncated(p),fixed_roster=full['methods']['fixed_roster'],
                same=len(strict),same_arms=same_arms,job_invariant=shift,history_invariant=carry)
def run():
    certify()
    assert forecast_pins()==load(D/'forecast.json')
    check()
    with (RAW/'comparison.pkl').open('rb') as f:base=pickle.load(f)
    diags={}
    for p in projects():
        diags[p]=diagnostics(p,base)
        print(p,diags[p]['same'],diags[p]['visibility'],flush=True)
    table=load(D/'results.json')['per_project']
    for p,d in diags.items():table[p]['methods']['fixed_roster']=d['fixed_roster']
    alternative=compare(table,'original_tree',SIMPLE,'investigate')
    change=compare(table,'original_tree',['fixed_roster'],'investigate')
    active=[v['same_arms'] for v in diags.values() if v['same']]
    panel={k:float(np.mean([z[k]for z in active])) for k in active[0]} if active else {}
    result=dict(fixed=combined(table)['fixed_roster'],recorded=combined(table)['original_tree'],
            original_against_simple=alternative,original_against_fixed=change,identical_rosters=panel,
            equal_pair_count=sum(v['same'] for v in diags.values()),projects=len(active),details=diags,
            diagnostic_only=True,original=sha(D/'results.json'),method=sha(D/'sensitivity.py'))
    put(D/'sensitivity.json',result)
    print(result['equal_pair_count'],result['projects'],result['fixed'],panel,flush=True)
if __name__=='__main__':run()
