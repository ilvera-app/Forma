"""Post-forecast comparison, including the cost and benefit of state identity."""
from interfaces import *
from machine import Machine,difference
from proof import judge,quotient
from trial import output,evaluated
from native import verify
from seal import check_blind
from collections import Counter
import itertools

def collapse(m):
    groups={}
    representatives=[]
    for i,yes in enumerate(m.accepting):
        if yes not in groups:groups[yes]=len(representatives);representatives.append(i)
    steps=tuple(tuple(groups[m.accepting[j]]for j in m.transition[i])for i in representatives)
    return Machine(tuple(m.accepting[i]for i in representatives),steps)

def distinguishing(a,b):
    # A backward fixed point without using the learned model's breadth-first search.
    frontier={(i,j):b''for i,x in enumerate(a.accepting)for j,y in enumerate(b.accepting)if x!=y}
    others={(i,j)for i,x in enumerate(a.accepting)for j,y in enumerate(b.accepting)if x==y}
    while (0,0)not in frontier and others:
        changed={}
        for i,j in others:
            for k,rel in enumerate(zip(a.transition[i],b.transition[j])):
                if rel in frontier:
                    changed[i,j]=bytes([k])+frontier[rel]
                    break
        if not changed:break
        others.difference_update(changed)
        frontier.update(changed)
    return frontier.get((0,0))

def show(word):return word.hex()if word is not None else None
def summarize():
    check_blind()
    result={};learned={};actual={}
    totals=Counter();versions={}
    for s in HELD+LIMIT:
        hypothesis=load(output(s))
        grade=load(evaluated(s))
        v=verify(s)
        assert grade['subject']==s and grade['link']['forecast']==sha(output(s))
        assert grade['link']['source']==sha(D/f'source-{s}.json')
        q=quotient(s)
        r=hypothesis['blind']
        stats=dict(rows=len(r['histories']),features=len(r['experiments']),blind=r['cost'],
                   seconds=hypothesis['cost'],source=dict(states=v['state_entries'],checks=v['checks'],status=v['status'],
                   seconds=v['seconds'],why=v['reason'],peak_mib=v['peak_mib']),status=r['status'])
        versions[s]=dict(assessment=sha(evaluated(s)),observation=grade['link']['source'])
        if r['program']is not None:learned[s]=Machine.parse(r['program'])
        if q is None:
            stats['held']=True
            if s in HELD:totals['withheld']+=1
        else:
            actual[s]=q
            stats['actual']=len(q)
            stats['decisions']=grade['grade']
            stats['teacher']={k:dict(probes=x['cost']['probes'],counterexample_checks=x['teacher_calls'],seconds=x.get('seconds',0.))
                                for k,x in grade['teacher'].items()}
            if s in learned:
                stats['decisions']['collapsed']=judge(collapse(learned[s]),q,membership(s))
            if s in HELD:
                totals['graded']+=1
                totals['raw_states']+=v['state_entries']
                totals['runtime_queries']+=v['checks']['transition_calls']
                totals['classes']+=len(q)
                for k,report in stats['decisions'].items():
                    totals[k]+=int(report['exact'])
                    if 'completion'in report:
                        totals[k+'_completions']+=report['completion']['exact']
                        totals[k+'_invalid_repair']+=report['completion']['invalid_output']
        if s in HELD:
            totals['interfaces']+=1;totals['queries']+=r['cost']['probes']
            totals['observed_wrong']+=int(r['observed_disagreements']or 0)
        result[s]=stats
        print(s,v['status'],v['state_entries'],stats.get('actual'),r['cost']['probes'],flush=True)
    links={}
    for a,b in itertools.combinations(HELD,2):
        k=a+'/'+b
        if a not in actual or b not in actual or a not in learned or b not in learned:
            links[k]=dict(confirmed=False,reason='missing machine')
            continue
        claim=difference(learned[a],learned[b])
        witness=distinguishing(actual[a],actual[b])
        assert witness==difference(actual[a],actual[b])
        if witness is not None:assert membership(a)(witness)!=membership(b)(witness)
        ok=claim==witness
        links[k]=dict(confirmed=ok,claimed=show(claim),wanted=show(witness))
        totals['equal_pairs']+=int(witness is None)
        totals['exact_pairs']+=int(ok)
    good=totals['blind']>=10 and result['utf-8'].get('decisions',{}).get('blind',{}).get('exact',False)
    summary=dict(official=totals,interfaces=result,pairs=links,primary_met=good,inputs=versions,
                 lock=sha(D/'forecasts.json'),comparisons=sha(D/'compare.py'),effect_permission=False)
    put(D/'results.json',summary)
    print(good,dict(totals),flush=True)

if __name__=='__main__':
    assert __debug__
    summarize()
