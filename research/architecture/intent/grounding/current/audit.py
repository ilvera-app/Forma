"""Check input provenance, then score the immutable prediction file."""
from rank import *
from collections import defaultdict
def audit():
    check_freeze()
    lock=json.loads((D/'lock.json').read_text())
    target=D/'predictions.json'
    assert digest(target.read_bytes())==lock['sha']
    rows=json.loads(target.read_text())
    assert len({r['id'] for r in rows})==702
    tasks=requests()+fresh()
    bykey={q[1]:q for q in tasks}
    manifest=[json.loads(path.read_text()) for path in sorted(cache.glob('*.json'))]
    meta={r['id']:r for x in manifest for r in x['records']}
    assert len(manifest)==30 and set(bykey)==set(meta)
    for r in rows:
        k=r['id']
        repo,_,sha,question,_=bykey[k]
        source=meta[k]
        assert source['commit']==r['commit']==sha and r['repo']==repo
        assert source['source']==digest(question.encode())
        assert digest((cache/(k+'.npz')).read_bytes())==source['index']
        assert r['permission'] is None
        if source['ancestors']:assert source['ancestors'][0]==sha
        assert len(source['ancestors'])<=31
        with np.load(cache/(k+'.npz'),allow_pickle=False) as f:
            available=dict(zip(f['paths'].tolist(),f['oids'].tolist()))
        for values in r['predictions'].values():
            assert len(values)==len(set(v[0] for v in values))<=10
            assert all(available[p]==oid for p,oid,_ in values)
    print('Provenance verified before scoring.',flush=True)
    truth=verified_truth();primary=set(truth)
    db=multilingual()
    truth.update({k:set(changed_paths(diff)) for k,diff in db.execute('select instance_id,patch from multi').fetchall() if k in bykey})
    db.close()
    assert set(truth)==set(bykey)
    old={r['id']:r for r in json.loads((D.parent/'forward-predictions.json').read_text())}
    details=[]
    for row in rows:
        k=row['id']
        with np.load(cache/(k+'.npz'),allow_pickle=False) as f:
            reachable=bool(set(f['paths'].tolist())&truth[k])
        ranks={}
        for name,options in row['predictions'].items():
            ranks[name]=next((j+1 for j,(p,_,_) in enumerate(options) if p in truth[k]),11)
        details.append(dict(id=k,project=row['repo'],cohort='python' if k in primary else 'transfer',
              gold=sorted(truth[k]),reachable=reachable,ranks=ranks,
              archive_miss=(not bool(set(old[k]['available'])&truth[k])) if k in primary else None))
    (D/'grades.json').write_text(json.dumps(details))
    assert sum(r['archive_miss'] is True for r in details)==156
    def score(sub):
        return dict(n=len(sub),reachable=sum(r['reachable'] for r in sub),
            methods={name:[sum(r['ranks'][name]<=limit for r in sub) for limit in [1,5,10]]
                     for name in sub[0]['ranks']})
    def review(sub):
        projects={name:score([r for r in sub if r['project']==name]) for name in sorted(set(r['project'] for r in sub))}
        s=score(sub)
        s['macro5']={name:round(float(np.mean([p['methods'][name][1]/p['n'] for p in projects.values()])),5) for name in sub[0]['ranks']}
        s['projects']=projects
        s['comparisons']={}
        weights=np.array([p['n'] for p in projects.values()])
        boot=np.random.default_rng(4417).integers(0,len(projects),(10000,len(projects)))
        for first,second in [('recent','source'),('source','bm25'),('recent','wrong_history'),('source','path')]:
            diff=np.array([p['methods'][first][1]-p['methods'][second][1] for p in projects.values()])
            sample=diff[boot].sum(1)/weights[boot].sum(1)
            s['comparisons'][first+'-'+second]=dict(delta=float(diff.sum()/len(sub)),
                interval=np.quantile(sample,[.025,.975]).tolist(),projects_up=int((diff>0).sum()),
                projects_down=int((diff<0).sum()),
                fixed=sum(r['ranks'][first]<=5<r['ranks'][second] for r in sub),
                lost=sum(r['ranks'][second]<=5<r['ranks'][first] for r in sub))
        return s
    report={k:review([r for r in details if r['cohort']==k]) for k in ('python','transfer')}
    report['previously_unreachable']=score([r for r in details if r['archive_miss']])
    report['current_gate']=all(v['methods']['source'][1]>=threshold*v['n'] and v['comparisons']['source-path']['delta']>0
                    for v,threshold in [(report['python'],.70),(report['transfer'],.60)])
    report['history_gate']=all(report[k]['comparisons']['recent-source']['delta']>=.03 and
        report[k]['comparisons']['recent-wrong_history']['delta']>0 for k in ('python','transfer')) and report['transfer']['comparisons']['recent-source']['interval'][0]>0
    report['cost']=dict(train_and_score=lock,files=sum(r['count'] for r in rows),blobs=sum(m['blobs'] for m in manifest),
        bytes=sum(m['bytes'] for m in manifest),path_only=sum(m.get('path_only',0) for m in manifest),
        index_worker_seconds=round(sum(m['seconds'] for m in manifest),2),peak_worker_mib=max(m['peak_mib'] for m in manifest),
        depths=dict(Counter(len(m['ancestors']) for m in meta.values())),
        ms=np.quantile([r['ms'] for r in rows],[.5,.95,1]).tolist())
    for k in ['python','transfer','previously_unreachable']:print(k,report[k]['methods'])
    print('gates',report['current_gate'],report['history_gate'],report['cost'])
    (D/'report.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':audit()
