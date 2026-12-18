from score import stats,change
from graph import *
def main():
    for line in (ROOT/'protect.sha256').read_text(encoding='utf-8-sig').splitlines():
        name,sha=line.split()
        assert digest((ROOT/name).read_bytes())==sha.lower()
    data=rows()
    proposals={}
    for r in data:
        k=r['id']
        orig=r['ranks']['passage']
        with np.load(out/(k+'.npz')) as file:
            assert file['anchor']==orig[0] and file['commit']==r['commit']
            co=file['prior'][:,2]
        tie=np.arange(len(co))+10
        tie[orig]=np.arange(10)
        ranking=[int(i) for i in np.lexsort((tie,-co)) if co[i]>0 and i not in orig[:5]]
        proposals[k]={}
        for slots in [1,4]:
            ids=orig[:5]+ranking[:slots]
            ids=(ids+[i for i in orig if i not in ids])[:10]
            assert ids[:5]==orig[:5] and len(set(ids))==10
            proposals[k]['keep'+str(slots)]=ids
    f=ROOT/'protect-proposals.json'
    f.write_text(json.dumps(proposals))
    digest0=digest(f.read_bytes())
    cases=json.loads((ROOT/'grades.json').read_text())
    reference={r['id']:set(r['gold']) for r in json.loads((ROOT.parent/'focus-grades.json').read_text())}
    available={}
    tests={}
    original={r['id']:r['ranks']['passage'] for r in data}
    for r in cases:
        k=r['id']
        _,names,_,sha=load_case(k)
        assert sha==r['commit']
        gold=reference[k]
        goal={i for i,p in enumerate(names) if p in gold}
        base=set(original[k])
        available[k]=[p for p in sorted(gold) if p not in names]
        tests[k]={}
        for method,ids in proposals[k].items():
            hits=len(goal.intersection(ids))
            r['answers']['10'][method]=dict(found=hits,all=hits==r['size'],waste=10-hits)
            added=set(ids)-base
            fixed=set(ids)&base
            tests[k][method]=dict(added=sorted(added),displaced=sorted(base-set(ids)),n=len(names)-10,
                                  needed=r['size']-len(fixed&goal),missing=bool(available[k]))
    report={}
    multi=[r for r in cases if r['size']>1]
    single=[r for r in cases if r['size']==1]
    rng=np.random.default_rng(4417)
    for method in ('keep1','keep4'):
        sim=np.zeros(1000,dtype=int)
        changed=[]
        for r in multi:
            info=tests[r['id']][method]
            if info['added']:changed.append(r['id'])
            need=info['needed']
            if info['missing']:continue
            if not need:sim+=1
            elif len(info['added'])>=need:
                # A draw of k uniform distinct alternatives from the n files outside the first ten.
                sim+=(rng.hypergeometric(need,info['n']-need,len(info['added']),size=1000)==need)
        report[method]=dict(multi=stats(multi,'10',method),single=stats(single,'10',method),
            transfer=stats([r for r in multi if r['cohort']=='transfer'],'10',method),
            paired=change(multi,'10',method),single_change=change(single,'10',method),
            all=stats(cases,'10',method),changed=len(changed),random_mean=float(sim.mean()),
            random_interval=np.quantile(sim,[.025,.975]).tolist(),random_max=int(sim.max()))
        print(method,report[method]['multi']['complete'],report[method]['single']['complete'],report[method]['paired'],report[method]['random_mean'])
    print('missing paths',sum(bool(x) for x in available.values()))
    (ROOT/'protect-results.json').write_text(json.dumps(dict(metrics=report,missing={k:v for k,v in available.items() if v},
        digest=digest0),indent=2))
if __name__=='__main__':main()
