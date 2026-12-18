from bench import *
from collections import Counter
checked()
records=json.loads((D/'runs.json').read_text())
assert len(records)==24
summary={}
for group in ('ordinary','locked','stored','missing'):
    trials=[r for r in records if r['regime']==group]
    assert len(trials)==6
    print(group,'exact/6, calls, true/12, wrong, miss, correct refusals/48')
    summary[group]={}
    for method in trials[0]['policies']:
        c=Counter()
        for r in trials:
            policy=r['policies'][method]
            c['calls']+=policy['calls']
            c['exact']+=policy['picks']==sorted(r['positions'])
            assert policy['calls']<=8 and len(r['tests'])==10
            for t in r['tests']:
                hit=t['predictions'][method]
                if len(hit)==1:
                    if t['eligible'] and hit==t['native']:c['correct']+=1
                    else:c['wrong']+=1
                else:c['miss' if t['eligible'] else 'held']+=1
        print(method,*[c[k] for k in ('exact','calls','correct','wrong','miss','held')])
        summary[group][method]=c
    example=trials[0]
    print('adaptive roles',example['policies']['adaptive']['picks'],'true',sorted(example['positions']),'timestamp',example['logged'])
    print('false cases',[t['case'] for t in example['tests'] if len(t['predictions']['adaptive'])==1 and not t['eligible']])
print('all real calibration writes',sum(t['observations'] for t in records))
(D/'summary.json').write_text(json.dumps(summary,indent=1))
