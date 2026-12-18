"""Consequences and preference are measured on different observations."""
from inputs import D,RAW,sha
import json
from collections import Counter


def recommend(prior,observed):
    if not observed or len(observed)!=2 or not all(observed):return None
    if any(v not in ('pass','fail') for part in observed for v in part):return None
    allowed=[j for j,part in enumerate(observed) if 'fail' not in part]
    if len(allowed)==2:return prior
    return allowed[0] if allowed else None


def judge(outcomes,visible,prior,human,length):
    live=[[r[i] for i in visible] for r in outcomes]
    selected=recommend(prior,live)
    # Assessment can inspect the withheld examples only after selection.
    hidden=[i for i in range(len(outcomes[0])) if i not in visible]
    assert hidden
    success=[all(row[i]=='pass' for i in hidden) for row in outcomes]
    retained=selected is not None
    return dict(answered=int(retained),rejected=int(not retained),
                prior_all=int(success[prior]),human_all=int(success[human]),
                model=int(retained and success[selected]),prior=int(retained and success[prior]),
                human=int(retained and success[human]),length=int(retained and success[length]),
                random=(sum(success)/2 if retained else 0),
                changed=int(retained and prior!=selected),
                prevented=int(retained and not success[prior] and success[selected]),
                harmed=int(retained and success[prior] and not success[selected]),
                missed_failure=int(retained and not success[selected]))


def run():
    assert __debug__
    decisions=json.loads((D/'forecasts.json').read_text())
    scores={r['id']:r['scores'] for r in decisions}
    labels=json.loads((RAW/'sealed.json').read_text())
    records=json.loads((D/'compatible.json').read_text())
    both={}
    for mode in ('rotate_one','first_two'):
        totals=Counter()
        details=[]
        for r in records:
            if r['status']!='complete':continue
            y=labels[r['id']]
            item=scores[r['id']]
            n=len(r['priority'])
            options=[[i] for i in range(n)] if mode=='rotate_one' else [r['priority'][:2]]
            rows=[judge(r['runs'][1:],v,int(item['model']<0),1-y,int(item['length']<0)) for v in options]
            means={k:sum(item[k] for item in rows)/len(rows) for k in rows[0]}
            totals.update(means)
            details.append(dict(task=r['task'],results=means))
        assert abs(totals['model']-totals['prior']-totals['prevented']+totals['harmed'])<1e-8
        report=dict(tasks=len(details),retained_fraction=totals['answered']/len(details),
                    conditional={k:totals[k]/totals['answered'] for k in
                                 ('model','prior','human','length','random','changed','prevented','harmed','missed_failure')},
                    all={k:totals[k]/len(details) for k in ('model','prior_all','human_all')})
        print(mode,report)
        both[mode]=dict(summary=report,details=details)
    return dict(data=sha(D/'compatible.json'),prior=sha(D/'forecasts.json'),results=both,release=False)

if __name__=='__main__':
    data=run()
    f=D/'crosscheck.json'
    if f.exists():assert data==json.loads(f.read_text())
    else:f.write_text(json.dumps(data,indent=2))
