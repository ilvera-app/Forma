"""Bounded model checks and a native replay. No simulated choice counts as model accuracy."""
from scope_ledger import *
from pathlib import Path
from itertools import product
from collections import Counter
import tempfile,sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'repair'))
import verified2
import annotated
ROLES={'personal':['file','body','reference','person'],'shared':['file','body','reference'],
       'timed':['file','body','reference','person','instant']}
def exhaustive(fields):
    card=dict.fromkeys(fields,1)
    binding={k:'field'+str(i) for i,k in enumerate(fields)}
    rows=[]
    for state in product((None,0,1),repeat=len(fields)):
        completions=set()
        for fill in product((0,1),repeat=state.count(None)):
            values=iter(fill)
            filled=[next(values) if value is None else value for value in state]
            completions.add(all(x==1 for x in filled))
        rows.append((dict(zip(binding.values(),state)),completions))
    c=Counter()
    for (a,sa),(b,sb) in product(rows,repeat=2):
        outcomes=set()
        for x,y in product(sa,sb):
            if x and y:outcomes.add(('duplicate',None))
            elif x or y:outcomes.add(('unique','a' if x else 'b'))
            else:outcomes.add(('absent',None))
        expected=next(iter(outcomes)) if len(outcomes)==1 else ('incomplete',None)
        actual=assess(fields,binding,card,dict(a=a,b=b))
        assert actual['state']==expected[0]
        if expected[1]:assert actual['known']==[expected[1]]
        c[actual['state']]+=1
    return c

def native():
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)/'tags'
        cal,card,ids=annotated.create(root)
        rows=annotated.view(root)
        binding=verified2.bind([(a,rows[ids[i]]) for i,a in enumerate(cal)])
        actual=annotated.native(root)
        report=[]
        for j,indexes in enumerate([[6],[10],[11],[8],[9],[7],[6,12]]):
            window={ids[i]:rows[ids[i]] for i in indexes}
            context=dict(user=card['person'],project='tag-fixture',turn='example',revision=str(j))
            args=(context,ROLES,binding,card,window)
            snapshot=evidence(*args)
            harness=Review()
            assert snapshot['confirmed'] is None and snapshot['permission'] is None
            for role in ROLES:
                seen=[]
                for idx in window:
                    record=actual[idx]
                    if any(record[k]!=card[k] for k in ('file','reference','body')):continue
                    if role!='shared' and record['person']!=card['person']:continue
                    if role=='timed' and record['instant']!=card['instant']:continue
                    seen.append(idx)
                expected=seen[0] if len(seen)==1 else None
                assert harness.resolve(snapshot,*args,ticket=role) is None
                issued=harness.select(snapshot,role)
                assert harness.resolve(snapshot,*args,ticket=issued)==expected
                assert harness.resolve(snapshot,*args,ticket=issued) is None
                assert Review().resolve(snapshot,*args,ticket=harness.select(snapshot,role)) is None
                for field in context:
                    expired=harness.select(snapshot,role)
                    assert harness.resolve(snapshot,dict(context,**{field:'other'}),*args[1:],ticket=expired) is None
                    assert harness.resolve(snapshot,*args,ticket=expired) is None
                assert harness.resolve(snapshot,*args[:-1],{},ticket=harness.select(snapshot,role)) is None
            report.append(snapshot)
        assert [x['scope_can_change_answer'] for x in report]==[False,True,True,False,False,False,False]
        return report

def pressure():
    p=json.loads((D/'second-predictions.json').read_text())[80:]
    inputs=json.loads((D.parent/'closure/links-live.json').read_text())
    labels=[set(x['gold']) for x in json.loads((D.parent/'relations/bridge.json').read_text())['examples']]
    for name,task,*_ in json.loads((D.parent/'check/situations.json').read_text()):labels.extend([set(),{'0'+task}])
    for name in ['challenge','clauses2','link_cases']:
        labels.extend(set(s.split('|')[-2].split()) for s in (D.parent/'repair'/(name+'.txt')).read_text().splitlines())
    for name in ['guards','limits']:
        content=(D/(name+'.txt')).read_text().splitlines()
        labels.extend(set(s.split('|')[2].split()) for s in content)
        inputs.extend(dict(details=dict(message=s.split('|')[3])) for s in content)
    result=[]
    c=Counter()
    for row,g,item in zip(p,labels,inputs,strict=True):
        review=restriction_review(row)
        review['text']=item['details']['message']
        proposed={v['edge'] for v in review['candidate_restrictions']}
        gold={e for e in g if '!' in e}
        assert all(e in proposed for e in row['previous'] if '!' in e)
        assert not review['authorized'] and not review['confirmed']
        c['required']+=len(gold)
        c['seen']+=len(proposed&gold)
        c['unsupported']+=len(proposed-gold)
        c['opposed']+=len(review['opposite_requests'])
        if gold-proposed:print('not proposed',review['text'],sorted(gold-proposed))
        result.append(review)
    (D/'review-evidence.json').write_text(json.dumps(result,indent=2))
    return c

def run():
    assert __debug__
    profiles={k:exhaustive(v) for k,v in ROLES.items()}
    checks=native()
    counts=pressure()
    print(profiles,counts)
    (D/'ledger-results.json').write_text(json.dumps(dict(completions=profiles,conditional=checks,review=counts),indent=2))
if __name__=='__main__':run()
