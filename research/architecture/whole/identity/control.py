"""Post-score stronger structural rival. Single toggles reveal disjunctions without errors."""
from audit import *
from relation import possible
def main():
    spec,trained=verify()
    official=read(D/'outcomes.json')
    controls=read(D/'comparisons.json')
    results={}
    for s in SOURCES:
        table=read(RAW/(s+'-held.json'))
        for view in GROUPS:
            tag=s+'-'+view
            values=table[view]
            rows,columns=native(values)
            single=spec['query']['single']
            joint=spec['query']['separated']
            training=[rows[x]for x in single]
            masks=[sum((b<<j)for j,b in enumerate(col))for col in zip(*training,strict=True)]
            # Guesser commits to OR. It is not requiring a unique fit among arbitrary local functions.
            estimates=[tuple(int(bool(z&x))for z in masks)for x in DOMAIN]
            old=restore(trained[tag]['clean'])
            stats=Counter()
            for j in range(len(columns)):
                stats['channels']+=1
                stats['OR_correct']+=int(all(v[j]==t[j] for v,t in zip(estimates,rows)))
                stats['local_correct']+=int(old[j]is not None and all(old[j](x)==rows[x][j] for x in DOMAIN))
            for x in sorted(set(range(1,SIZE))-set(single)-set(joint)):
                stats['paired']+=1
                stats['OR_complete']+=int(estimates[x]==rows[x])
                stats['local_complete']+=int(forward(old,x)==rows[x])
            stats['max_OR_inputs']=max(x.bit_count()for x in masks)
            # Pooled random control totals over paired cases.
            random={}
            for arm in ['clean','fault']:
                totals=Counter()
                for key,g in controls[tag].items():
                    if not key.startswith('random') or not key.endswith(arm):continue
                    a,b=g['paired_inverse']
                    totals['pairs']+=1
                    totals.update(g['maps'])
                    for method,v in [('random',a),('designed',b)]:
                        for k in ('verified','bits','unjustified','outright_wrong','conflicts'):
                            totals[method+'_'+k]+=v[k]
                random[arm]=totals
            results[tag]=dict(posthoc=stats,random=random)
    cases=Counter()
    for f in possible(N):
        guess=sum(f(1<<j)<<j for j in range(N))
        exact=all(f(x)==int(bool(guess&x))for x in DOMAIN)
        cases['worlds']+=1
        cases['correct_OR']+=int(exact)
    putative=read(D/'design.json')['query']['separated']
    dense=sum(1<<j for j in range(N))
    distances=[sum(bool(x&dense)!=bool(x&(dense^(1<<j)))for x in DOMAIN)for j in range(N)]
    on_design=[sum(bool(x&dense)!=bool(x&(dense^(1<<j)))for x in putative)for j in range(N)]
    assert max(distances)==min(distances)==1
    print({k:v['posthoc']for k,v in results.items()},cases,distances,on_design)
    save(D/'control.json',dict(tables=results,logic=cases,dense_vs_almost_all=distances,dense_on_design=on_design,
         after=sha(D/'outcomes.json'),method=sha(D/'control.py'),status='post-score diagnostic'))
if __name__=='__main__':
    assert __debug__
    main()
