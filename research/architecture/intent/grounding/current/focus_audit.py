from focus import *
def main():
    lock=json.loads((D/'focus-lock.json').read_text())
    path=D/'focus-predictions.json'
    assert digest(path.read_bytes())==lock['sha']
    output=json.loads(path.read_text())
    inputs={k:(r,c) for r,k,c,_,_ in requests()+fresh()+holdout()}
    extra={r['id']:r for f in (D/'unseen').glob('*.json') for r in json.loads(f.read_text())['records']}
    assert len(extra)==98 and len(inputs)==len(output)==800
    for r in output:
        key=r['id']
        assert inputs[key]==(r['project'],r['commit']) and r['permission'] is None
        if key in extra:
            assert digest((D/'unseen'/(key+'.npz')).read_bytes())==extra[key]['index']
    labels=verified_truth()
    labels.update({k:set(changed_paths(diff)) for k,diff in multilingual().execute('select instance_id,patch from multi').fetchall()})
    details=[]
    for r in output:
        key=r['id']
        raw,names,oids,sha=load_case(key)
        assert r['commit']==sha
        ids=shortlist(raw)
        truth=labels[key]
        ranks={}
        for name,group in r['ranks'].items():
            if name in ('same_list','passage','passage_recent'):assert set(group)<=set(ids)
            ranks[name]=next((j+1 for j,i in enumerate(group) if names[i] in truth),11)
        details.append(dict(id=key,repo=r['project'],gold=sorted(truth),ranks=ranks,
            reachable=bool(truth.intersection(names)),listed=any(names[i] in truth for i in ids),count=len(ids)))
    def score(sub):
        groups=sorted(set(x['repo'] for x in sub))
        result=dict(n=len(sub),reachable=sum(x['reachable'] for x in sub),listed=sum(x['listed'] for x in sub),
            candidates=sum(x['count'] for x in sub),methods={})
        for name in sub[0]['ranks']:
            result['methods'][name]=[sum(x['ranks'][name]<=k for x in sub) for k in (1,5,10)]
        return result
    full={}
    for name,q in [('python',requests()),('transfer',fresh()),('extra',holdout())]:
        keys={x[1] for x in q}
        sub=[r for r in details if r['id'] in keys]
        report=score(sub)
        print(name,report,flush=True)
        repos=sorted(set(x['repo'] for x in sub))
        projects={p:score([r for r in sub if r['repo']==p]) for p in repos}
        report['projects']=projects
        report['macro']={k:float(np.mean([d['methods'][k][1]/d['n'] for d in projects.values()])) for k in report['methods']}
        boot=np.random.default_rng(4417).integers(0,len(repos),(10000,len(repos)))
        weights=np.array([p['n'] for p in projects.values()])
        report['contrasts']={}
        for k,b in [('passage','source'),('passage','same_list'),('passage_recent','passage')]:
            diff=np.array([p['methods'][k][1]-p['methods'][b][1] for p in projects.values()])
            report['contrasts'][k+'-'+b]=dict(delta=float(diff.sum()/len(sub)),
                 up=int((diff>0).sum()),down=int((diff<0).sum()),interval=np.quantile(diff[boot].sum(1)/weights[boot].sum(1),[.025,.975]).tolist())
        full[name]=report
    passed=all(v['methods']['passage'][1]>v['methods']['source'][1] and v['methods']['passage'][1]>=v['n']*(.7 if k=='python' else .6) for k,v in full.items())
    print('Follow-up threshold',passed)
    (D/'focus-grades.json').write_text(json.dumps(details))
    (D/'focus-results.json').write_text(json.dumps(dict(passed=passed,results=full),indent=2))
if __name__=='__main__':main()
