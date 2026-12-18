from transfer import *
from collections import Counter
import itertools
def load(name):return json.loads((D/name).read_text())
assert verify()==load('manifest.json')['commit']
assert manifest(S)==load('manifest.json')['original']
w=World.load((D/'history.json').read_text())
mapping=fit(load('training.json'))
assert mapping==load('mapping.json')['anonymous']
assert w.values[2] is None and w.values[3] is None
traces=load('predictions.json')
answers=load('grade.json')
stats={}
assert len(traces)==len(answers)==172
for p,g in zip(traces,answers,strict=True):
    s=World.load((D/'history.json').read_text(),until=p['revision'])
    assert s.values[2:5]==[p['result'],p['support'],stamp(mapping)]
    expected=g['expected']
    assert expected==(len(g['ids'])==1 and p['scoped'])
    if p['scoped']:
        ids={opaque(['reversion_version',i]) for i in g['ids']}
        assert set(p['hits'])<=ids,(p['case'],p['hits'],ids)
    chosen=p['result']=='one matching history candidate'
    if p['group']=='stress':
        print(p['case'],'candidate',chosen,'native rows',len(g['ids']))
        continue
    for name,pick in [('abstain',False),('anywhere',p['presence']),('one linked row',p['one_row']),('without links',p['no_links']),('frozen matcher',chosen)]:
        c=stats.setdefault(name,Counter(hit=0,miss=0,false=0,withheld=0))
        c[('hit' if pick else 'miss') if expected else ('false' if pick else 'withheld')]+=1
print('fresh replay',w.revision,'events, no active result')
for k,c in stats.items():print(k,dict(c))
dump('scores.json',stats)
for b in range(12):
    rows=[p for p in traces if p['batch']==b]
    assert len(rows)==14
    assert rows[-1]['result']=='unresolved' and rows[9]['result']=='unresolved'
assert traces[-1]['support']==traces[-2]['support']
print('same matching record without a new attempt: indistinguishable')
print('elapsed transfer seconds',round(load('manifest.json')['seconds'],2))
