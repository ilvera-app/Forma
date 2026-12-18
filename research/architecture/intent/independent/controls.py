"""Post-trial controls for shortcut learning, human agreement and counterexamples."""
from opinion import Opinion,key
from inputs import D,RAW,sha
from crosscheck import judge
from collections import Counter,defaultdict
import random,json,gzip,numpy as np


def read(name):return json.loads((D/name).read_text())


def score(v,y):
    if abs(v)<1.e-10:return .5
    return float((v>0)==y)


def run():
    assert __debug__
    labels=read('raw/sealed.json')
    features=read('raw/site-features.json')
    test=read('raw/unmarked.json')
    ordered=read('forecasts.json')
    pred={x['id']:x['scores'] for x in ordered}
    annotations=Counter()
    for line in gzip.open(RAW/'human-preference-alignment.jsonl.gz'):
        row=json.loads(line)
        # Official gt_choice refers to the published pair. The separate raw
        # annotations don't establish the order used before publication.
        directions=set(row['annotations'])-{'Tie'}
        assert len(directions)==1
        uid=key(['program',row['task_id']])
        assert labels[uid]==1-row['gt_choice']
        annotations['raw_direction_differs']+=int(('codeA' in directions)!=labels[uid])
        if 'Tie' in row['annotations']:
            annotations['with_tie']+=1
        else:
            annotations['without_tie']+=1
            annotations['matched_without_tie']+=score(pred[uid]['model'],labels[uid])
    web=[r for r in test if r['kind']=='visual']
    profiles={(r['task'],r['model']):r['features'] for r in features}
    reader=Opinion()
    # Restrict the swap to other test projects so training artifacts never enter the comparison.
    testprojects={r['project'] for r in web}
    providers={r[k] for r in web for k in ('a','b')}
    grouped={p:sorted(g for g in testprojects if (g,p) in profiles) for p in providers}
    assert min(map(len,grouped.values()))>=2
    quality={(g,p):float(np.dot(reader.weights['style']['weight'],
                          reader.vector(profiles[g,p])/np.array(reader.weights['style']['scale'])))
             for p,L in grouped.items() for g in L}
    # Compute the actual clipped pair margins, including all possible other-job swaps.
    possible={}
    for r in web:
        g,a,b=r['project'],r['a'],r['b']
        possible[r['id']]={(x,y):score(reader.margin(reader.weights['style'],reader.vector(profiles[x,a]),
                                          reader.vector(profiles[y,b])),labels[r['id']])
                            for x in grouped[a] for y in grouped[b]}
        assert possible[r['id']][g,g]==score(pred[r['id']]['model'],labels[r['id']])
    def accuracy(lookup):
        return np.mean([possible[r['id']][lookup[r['project'],r['a']],lookup[r['project'],r['b']]] for r in web])
    true=accuracy({k:k[0] for k in quality})
    rng=random.Random(34722)
    rotations=[]
    for i in range(2500):
        mapping={}
        for p in sorted(grouped):
            items=grouped[p]
            shifted=list(items)
            while any(a==b for a,b in zip(items,shifted,strict=True)):
                rng.shuffle(shifted)
            for x,y in zip(items,shifted,strict=True):mapping[x,p]=y
        rotations.append(accuracy(mapping))
    excluded={}
    for g in testprojects:
        kept=[score(pred[r['id']]['model'],labels[r['id']]) for r in web if r['project']!=g]
        excluded[g]=sum(kept)/len(kept)
    # Fully observed program outcomes. Keep the two-test order unchanged.
    behavior=read('expanded.json')
    accum=Counter()
    misses=[]
    for row in behavior:
        if row['status']!='complete':continue
        uid=row['id']
        a=row['runs'][1:]
        priority=row['priority'][:2]
        p=int(pred[uid]['model']<0)
        l=int(pred[uid]['length']<0)
        h=1-labels[uid]
        result=judge(a,priority,p,h,l)
        accum.update(result)
        if result['missed_failure']:misses.append(row['task'])
        if len([t for t in a if all(t[j]=='pass' for j in priority)])==1:accum['sole_survivor']+=1
        if not result['answered']:continue
        for label,base in [('model',p),('human',h),('length',l)]:
            check=judge(a,priority,base,h,l)
            accum[label+'_after_screen']+=check['model']
    output=dict(code_annotations=annotations,visual_match=true,producer_preserving_shuffle=dict(repeats=len(rotations),
                mean=float(np.mean(rotations)),quantiles=np.quantile(rotations,[.025,.975]).tolist(),
                at_least_observed=int(sum(v>=true for v in rotations))),without_project=excluded,
                two_tests=accum,escaped=misses,release=False)
    print(output)
    (D/'controls.json').write_text(json.dumps(output,indent=2,sort_keys=True))


if __name__=='__main__':run()
