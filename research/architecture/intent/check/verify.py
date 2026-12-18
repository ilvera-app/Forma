"""Run with python -B verify.py. Uses supplied meanings only for state tests."""
from collections import Counter
import json
from corpus import D, rows, pairs, digest, scope
from record import source,bind,verify,key,revise,proposals,outcome_estimate
if not __debug__:raise RuntimeError('assertions required')
stats=Counter()

def build(v,goals,observed):
    events=[source(ch,v['item'],1,v[field],val) for ch,field,val in [
        ('human','message',goals),('observation','observation',observed),
        ('authority','scope',v['scope']==scope[1])]]
    archive={key(e):e for e in events}
    return bind(events),archive,list(archive)

def rejects(*args):
    try:verify(*args)
    except ValueError:
        stats['blocked corruptions']+=1
        return
    raise AssertionError('escaped corruption')

def crossed():
    matrices={}
    for v,(task,r,e,a) in rows():
        item=v['item']
        matrices.setdefault(item,[]).append([(-1)**(r*i+e*j+a*k) for i in [0,1] for j in [0,1] for k in [0,1]])
        refs,archive,live=build(v,[task if r else ''],'support' if e else 'missing')
        state=verify(refs,archive,item,1,live)
        assert state['human']==([task] if r else ['']) and not state['clarify']
        assert state['own']==('investigate' if e else 'none established')
        assert state['diagnostic']==bool(a and (r or e)) and not state['write']
        stats['permitted positive controls']+=int(state['diagnostic'])
        assert verify(*json.loads(json.dumps([refs,archive,item,1,live])))==state
        stats['crossed records']+=1
        for i in range(3):
            rejects(refs[:i]+refs[i+1:],archive,item,1,live)
        rejects(refs,archive,item,2,live)
        rejects(refs,archive,'other',1,live)
        rejects([dict(refs[0],channel='observation')]+refs[1:],archive,item,1,live)
        corrupt={**archive,live[1]:dict(archive[live[1]],text='changed')}
        rejects(refs,corrupt,item,1,live)
        veto=source('authority',item,1,'revoked',False)
        archive[key(veto)]=veto
        live.append(key(veto))
        rejects(refs,archive,item,1,live)
        assert not verify(refs+bind([veto]),archive,item,1,live)['diagnostic']
        stats['revocations']+=1
        if e:
            other=source('observation',item,1,'counterexample','oppose')
            archive[key(other)]=other
            dispute=verify(refs+bind([veto,other]),archive,item,1,live+[key(other)])
            assert dispute['own']=='disputed' and not dispute['diagnostic']
            stats['conflicts']+=1
    assert len(matrices)==8
    for m in matrices.values():
        cols=list(zip(*m))
        assert len(cols)==8 and all(sum(x*y for x,y in zip(c,d))==8*(i==j)
                                  for i,c in enumerate(cols) for j,d in enumerate(cols))
        stats['full rank designs']+=1

def corrections():
    for v,question,answers,task in pairs():
        before=[]
        for i,reply in enumerate(answers):
            refs,archive,live=build(v,['',task],'support')
            state=verify(refs,archive,v['item'],1,live)
            before.append(state)
            assert state['clarify'] and state['human']==['',task]
            new=source('human',v['item'],1,[question,reply],[task if i else ''])
            new['supersedes']=live[0]
            updated=revise(refs,archive,live[0],new)
            current=[key(new)]+live[1:]
            rejects(refs,archive,v['item'],1,current)
            result=verify(updated,archive,v['item'],1,current)
            assert result['human']==([task] if i else ['']) and not result['clarify']
            assert updated[1:]==refs[1:] and result['own']==state['own'] and not result['write']
            assert result['diagnostic']==state['diagnostic']
            stats['corrections']+=1
        assert before[0]==before[1]
        stats['identical prefixes']+=1

def separation():
    base=json.loads((D/'baseline.json').read_text())
    saved={(x['item'],x['text']):x['proposed'] for x in base['message']['cases']}
    seen={}
    for v,_ in rows():
        result=proposals(v,lambda item,text:saved[item,text])
        assert result['permission'] is None and not result['committed']
        index=v['item'],v['message']
        assert seen.setdefault(index,result['unverified'])==result['unverified']
        stats['isolated inputs']+=1
    assert len(seen)==16

def values():
    def event(i,fail):
        return dict(project='A',attribute='maintenance',source='observed',episode=i,failure=fail)
    h=[event(i,True) for i in range(8)]
    def estimate():return outcome_estimate(h,'A','maintenance')
    assert estimate()==.9
    h.extend([h[0],dict(event(9,False),source='preference'),dict(event(10,False),source='imagined')])
    assert estimate()==.9 and outcome_estimate(h,'B','maintenance')==.5
    h.extend(event(i,False) for i in range(20,40))
    assert estimate()==.3
    try:outcome_estimate(h+[event(0,False)],'A','maintenance')
    except ValueError:stats['outcome conflict blocked']+=1
    else:raise AssertionError('conflicting duplicate accepted')

def archives():
    def read(path):return json.loads((D.parent/path).read_text())
    examples=read('relations/bridge.json')['examples']
    reviews=read('relations/review.json')['records']
    counts={}
    for mode in ['before','after','agreed']:
        c=Counter()
        for x,y in zip(examples,reviews,strict=True):
            assert (x['file'],x['index'])==(y['file'],y['index'])
            if mode=='agreed' and not y['agreement']:continue
            got=set(y['shared'] if mode=='agreed' else x[mode])
            gold=set(x['gold'])
            c['cases']+=1
            c['exact']+=int(got==gold)
            for edge in gold-got:
                opposite=edge.replace('!','') if '!' in edge else edge[0]+'!'+edge[1:]
                c['lost prohibition' if '!' in edge else 'lost request']+=1
                if opposite in got:c['reversed prohibition' if '!' in edge else 'reversed request']+=1
            for edge in got-gold:c['extra prohibition' if '!' in edge else 'extra request']+=1
        counts[mode]=dict(c)
    assert counts['agreed']['exact']==58 and counts['after']['cases']==156
    wrong=read('goals/results.json')['results']['joint']['false_confirmations']
    counts['Git false confirmations']=dict(windows=len(wrong),requests=len(set(x['prompt'] for x in wrong)))
    trials=read('../perception/transfer/selection/runs.json')
    for assisted in [False,True]:
        c=Counter()
        for batch in trials:
            picks=set(batch['policies']['adaptive']['picks'])
            # Deliberately assisted upper control for obligation coverage.
            required=set(batch['policies']['supplied']['picks']) if assisted else set()
            for t in batch['tests']:
                hits=t['predictions']['adaptive'] if required<=picks else []
                if len(hits)==1:
                    c['valid' if t['eligible'] and hits==t['native'] else 'wrong']+=1
                else:c['missed' if t['eligible'] else 'withheld']+=1
        assert sum(c.values())==240
        counts['assisted coverage' if assisted else 'unassisted selector']={k:c[k] for k in ['valid','wrong','missed','withheld']}
    return counts

if __name__=='__main__':
    for line in (D/'inputs.sha256').read_text().splitlines():
        sha,name=line.split()
        assert digest(D/name)==sha,name
    crossed()
    corrections()
    separation()
    values()
    assert stats['crossed records']==64 and stats['permitted positive controls']==24
    assert stats['identical prefixes']==8 and stats['corrections']==16
    result=dict(assisted_checks=stats,recount=archives(),human_review='pending',training=False)
    print(json.dumps(result,indent=2))
    (D/'checks.json').write_text(json.dumps(result,indent=2)+'\n')
