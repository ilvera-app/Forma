"""Open historical grading paths only after all proposals are locked."""
from graph import *
def verify():
    f=ROOT/'proposals.json'
    assert digest(f.read_bytes())==json.loads((ROOT/'lock.json').read_text())['sha']
    gold={r['id']:r for r in json.loads((ROOT.parent/'focus-grades.json').read_text())}
    original={r['id']:r for r in rows()}
    cases=json.loads(f.read_text())
    py={r[0] for r in requests()}
    assert len(cases)==len(gold)==800
    for row in cases:
        key=row['id'];ref=original[key]
        x,paths,oids,commit=load_case(key)
        assert row['commit']==commit==ref['commit'] and ref['project']==row['repo']
        assert row['repo'] not in row['training'] and set(row['training'])<=py
        assert not row['active'] and row['permission'] is None
        target=set(gold[key]['gold'])
        assert target
        index={p:i for i,p in enumerate(paths)}
        correct={index[p] for p in target if p in index}
        row.update(size=len(target),unreachable=len(target)-len(correct),seed_correct=row['seed'] in correct,
                   cohort='python' if row['repo'] in py else 'transfer')
        for budget,policies in row['answers'].items():
            b=int(budget)
            assert policies['baseline']==ref['ranks']['passage'][:b]
            for k,ids in policies.items():
                assert len(set(ids))==len(ids)==b and all(0<=j<len(paths) for j in ids)
                assert ids[:2]==ref['ranks']['passage'][:2]
                if k=='conservative':assert ids[:5]==ref['ranks']['passage'][:5]
                hits=len(correct.intersection(ids))
                policies[k]=dict(found=hits,all=hits==len(target),waste=b-hits)
    assert sum(r['size']>1 for r in cases)==182
    assert sum(r['size']>1 and r['answers']['5']['baseline']['all'] for r in cases)==34
    return cases

def stats(cases,b,key):
    vals=[r['answers'][b][key] for r in cases]
    return dict(n=len(cases),complete=sum(x['all'] for x in vals),any_hit=sum(x['found']>0 for x in vals),
        recalled=sum(x['found'] for x in vals),wasted=sum(x['waste'] for x in vals),
        fractional=round(float(np.mean([x['found']/r['size'] for x,r in zip(vals,cases)])),5) if cases else None)

def change(rows,b,key):
    diffs=[int(r['answers'][b][key]['all'])-int(r['answers'][b]['baseline']['all']) for r in rows]
    repos=sorted(set(x['repo'] for x in rows))
    stats0=np.array([[sum(d for d,r in zip(diffs,rows) if r['repo']==p),sum(r['repo']==p for r in rows)] for p in repos])
    sample=np.random.default_rng(4417).integers(0,len(repos),size=(10000,len(repos)))
    boot=stats0[sample].sum(1)
    return dict(gained=diffs.count(1),lost=diffs.count(-1),delta=sum(diffs),projects_up=int((stats0[:,0]>0).sum()),
        projects_down=int((stats0[:,0]<0).sum()),interval=np.quantile(boot[:,0]/boot[:,1],[.025,.975]).tolist())

def audit():
    cases=verify()
    multi=[r for r in cases if r['size']>1]
    result={}
    for b in ('5','10'):
        slices={'all':cases,'single':[r for r in cases if r['size']==1],'multi':multi,
          'possible':[r for r in multi if r['size']<=int(b) and not r['unreachable']],
          'seed_hit':[r for r in multi if r['seed_correct']],'seed_miss':[r for r in multi if not r['seed_correct']],
          'python':[r for r in multi if r['cohort']=='python'],'transfer':[r for r in multi if r['cohort']=='transfer']}
        report={}
        for method in cases[0]['answers'][b]:
            d={label:stats(sub,b,method) for label,sub in slices.items()}
            d['paired']=change(multi,b,method)
            d['single_change']=change(slices['single'],b,method)
            report[method]=d
            print(b,method,'multi',d['multi']['complete'],'individual paths',d['multi']['recalled'],
                'single',d['single']['complete'],'transfer',d['transfer']['complete'],'waste',d['all']['wasted'])
        result[b]=report
    main=result['5']
    test=main['learned'];base=main['baseline']
    checks=dict(gain=test['paired']['delta']>=10,transfer=test['transfer']['complete']>base['transfer']['complete'],
        aligned=test['multi']['complete']>main['rotated']['multi']['complete'],
        protect=test['single_change']['lost']<=8,budget=test['all']['wasted']<=base['all']['wasted']*1.01)
    meta=[json.loads(p.read_text()) for p in out.glob('*.json')]
    assert len(meta)==53 and sum(r['cases'] for r in meta)==800
    cost=dict(events=sum(r['events'] for r in meta),worker_seconds=round(sum(r['seconds'] for r in meta),2),
          bytes=sum(r['bytes'] for r in meta),peak_worker_mib=max(r['peak_mib'] for r in meta),
          ms=np.quantile([r['ms'] for r in cases],[.5,.95,1]).tolist())
    print(checks,cost)
    (ROOT/'grades.json').write_text(json.dumps(cases))
    (ROOT/'report.json').write_text(json.dumps(dict(results=result,checks=checks,cost=cost,passed=all(checks.values())),indent=2))
if __name__=='__main__':audit()
