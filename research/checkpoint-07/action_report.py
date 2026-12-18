from report import *
rows=json.loads((D/'actions.json').read_text())
def group(rows,m):
    scores=defaultdict(list)
    for t in rows:scores[t['label'][0]].append(t['loss'][m] if m in t['loss'] else t[m])
    return {f:np.mean(v) for f,v in scores.items()}
for cost,abstain in sorted(set((v['cost'],v['abstain']) for v in rows)):
    for hard in [False,True]:
        sub=[v for v in rows if (not hard or v['variable']) and (v['cost'],v['abstain'])==(cost,abstain)]
        print('variable' if hard else 'all',cost,abstain,'choice counts',np.sum([v['choices'] for v in sub],axis=0))
        print({m:round(float(np.mean(list(group(sub,m).values()))),6) for m in [*sub[0]['loss'],'policy_cover','more_or_skip_cover','stay_or_skip_cover']})
        if (cost,abstain)==(.002,.1):
            for m in ['stay','more','stay_or_skip','more_or_skip','force']:
                print('policy minus',m,compare(group(sub,'policy'),group(sub,m)))
            print('largest gain and regression',sorted([(v['loss']['policy']-v['loss']['stay'],v['label'][1:]) for v in sub])[::len(sub)-1])

