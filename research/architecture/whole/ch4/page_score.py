"""Independent arithmetic and uncertainty, opened only after all session folds have predictions."""
from pages import *
from resampling import comparisons
def summarize(rows,people,channel):
    ids=sorted(people)
    s=np.array([r['s'] for r in rows])
    truth=np.array([people[ids[r['s']]][r['q'],2] for r in rows])
    support=np.array([r['support'] for r in rows])
    scores={k:np.array([r[channel][k] for r in rows]) for k in rows[0][channel]}
    assert all(np.isfinite(v).all() for v in scores.values())
    hit={k:np.where(abs(v)<1e-10,.5,(v>0)==truth) for k,v in scores.items()}
    for key in ('personal','exchanged'):
        count='support' if key=='personal' else 'other'
        assert all(r[count] or r[channel][key]==r[channel]['shared'] for r in rows)
    primary=hit['personal']
    comp=['shared','popularity','convention']
    strongest=max(comp,key=lambda k:float(hit[k].mean()))
    mask=np.array([r['a'] for r in rows])
    sides=np.array([(r['a'],r['b']) for r in rows])
    delta=primary-hit[strongest]
    jack=[delta[(sides!=i).all(1)].mean() for i in np.unique(sides)]
    stats=comparisons(dict(**hit,
            personal_advantage=delta,vs_shared=primary-hit['shared'],vs_exchanged=primary-hit['exchanged']),s)
    flips=(np.sign(scores['personal'])!=np.sign(scores['shared']))
    sub={}
    for tag,index in [('cold',support==0),('one_or_more',support>0),('at_least_four',support>=4),('at_least_eight',support>=8),('flip',flips)]:
        if index.any():
            sub[tag]=dict(n=int(index.sum()),cases={k:float(v[index].mean())for k,v in hit.items()})
    return dict(n=len(s),sessions=len(set(s)),sites=len(np.unique(sides)),mean_support=float(support.mean()),
                ties={k:int((v==.5).sum()) for k,v in hit.items()},statistics=stats,
                best_control=strongest,omit_site_range=[float(min(jack)),float(max(jack))],groups=sub,
                target=bool(primary.mean()>=.7 and delta.mean()>=.1 and stats['vs_shared']['lo']>0 and stats['vs_exchanged']['lo']>0))
def score():
    assert load(ROOT/'pages-lock.json')==lock()
    report=load(ROOT/'pages-coverage.json')
    assert report['lock']==sha(ROOT/'pages-lock.json') and report['digest']==sha(CACHE/'pages-predicted.json')
    rows=load(CACHE/'pages-predicted.json')
    data,x=sessions()
    assert x==report['sessions']
    info,_=visual()
    ids=sorted(data)
    for r in rows:
        rec=data[ids[r['s']]]
        a,b,_=rec[r['q']]
        assert r['a']==a and r['b']==b and info[-1][a]==info[-1][b]
        assert r['fold']==bucket(ids[r['s']],5)
        assert r['support']==sum(all(info[-1][i]!=info[-1][a] for i in z[:2]) for z in rec[:r['q']])
    out={k:summarize(rows,data,k) for k in ['novel','known']}
    for k,item in out.items():
        print(k,{j:tuple(round(v[a],4) for a in ('mean','lo','hi')) for j,v in item['statistics'].items()},item['groups']['flip']['n'])
    put(ROOT/'pages-results.json',dict(coverage=report,comparisons=out,human_gate=False))
if __name__=='__main__':
    assert __debug__
    score()
