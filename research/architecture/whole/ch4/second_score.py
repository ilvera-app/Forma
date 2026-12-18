"""Evaluate preserved options using existing human rankings alone."""
from alternatives import *
from collections import Counter
def grade(domain):
    assert pins()==load(ROOT/'alternatives-lock.json')
    lock=load(ROOT/f'sets-{domain}.json')
    path=CACHE/f'sets-{domain}.json'
    assert sha(path)==lock['digest']and sha(ROOT/'alternatives-lock.json')==lock['lock']
    decisions=load(path)
    if domain=='design':
        cases=load(BASE/'test-cases.json')
        votes=load(BASE/'test-grades.json')
        ids=np.load(CACHE/'visual-design.npz')['ids'].tolist()
    else:
        _,y,(_,_,people),side,clusters,langs,_,_=data(domain)
    tally={};keys=[];quantities=Counter()
    for r in decisions:
        p,g,tag=r['scope']
        idx=np.array(r['idx'])
        if domain=='design':
            assert cases[p]['axis']=='preference' and cases[p]['cluster']==g
            assert np.array_equal(idx,[ids.index(k)+398 for k in cases[p]['choices']])
            scores=5-np.array(votes[p])
            assert sorted(scores.tolist())==[1,2,3,4]
            keys.append(g)
        else:
            assert len(np.unique(clusters[idx]))==len(idx) and all(langs[idx]==tag)and all(side[idx]==g)
            scores=y[people[p],idx]
            keys.append(p)
        assert scores.min()>0 and len(scores)>=4
        quantities['tied_first']+=int((scores==scores.max()).sum()>1)
        quantities['any_tie']+=int(len(set(scores))<len(scores))
        quantities['items']+=len(scores)
        rank=r['selected']['ranked']['ids']
        altered=r['selected']['gain']['ids']
        quantities['changed']+=int(rank!=altered)
        for k,rec in r['selected'].items():
            a,b=rec['ids']
            assert a!=b
            first,second=int(scores[a]),int(scores[b])
            top=max(first,second)
            values=dict(includes=float(top==scores.max()),best=top,first=first,second=second,distance=rec['delta'],
                  wins=float(second>first),unique=float(top==scores.max()and (scores==scores.max()).sum()==1))
            for metric,num in values.items():tally.setdefault(metric,{}).setdefault(k,[]).append(num)
    stats={}
    for metric,table in tally.items():
        main=np.array(table['gain'])
        diffs={'vs_'+k:main-np.array(v) for k,v in table.items()if k!='gain'}
        stats[metric]=comparisons({**table,**diffs},np.array(keys))
    out=dict(questions=len(decisions),sources=len(set(keys)),counts=dict(quantities),results=stats,
         criterion=bool(stats['includes']['vs_ranked']['lo']>0),lock=sha(ROOT/f'sets-{domain}.json'),release=False)
    put(ROOT/f'options-{domain}.json',out)
    print(domain,len(decisions),len(set(keys)),quantities,flush=True)
    for k in ('includes','best','second','distance'):
        print(k,{m:round(d['mean'],4)for m,d in stats[k].items() if 'vs_' not in m},flush=True)
if __name__=='__main__':
    assert __debug__
    for k in sys.argv[1:]:grade(k)
