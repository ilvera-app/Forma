from expand import *
from score import stats,change
from scipy.stats import rankdata

def choices(rec,model):
    key=rec['id']
    base=rec['ranks']['passage']
    raw,names,_,sha=load_case(key)
    assert sha==rec['commit']
    with np.load(out/(key+'.npz')) as file:
        features=file['features']
        assert file['anchor']==base[0]
    n=len(names)
    p=model.predict_proba(features)[:,1]
    related=rankdata(p,method='average')/n
    x=raw[:,[0,17,23]]
    textual=(x/np.maximum(x.max(0),1e-8)).max(1)
    prior=np.zeros(n)
    prior[base]=1/np.sqrt(1+np.arange(10))
    # Strong links can boost a plausible candidate, but cannot create textual relevance.
    base_score=prior+.36*textual
    answers={}
    for k,signal in [('query',np.zeros(n)),('aligned',related),('misplaced',np.roll(related,n//2))]:
        s=base_score*(1+2*signal**6)
        s[base[:2]]=-1
        answers[k]=base[:2]+np.argsort(-s,kind='stable')[:8].tolist()
        assert len(set(answers[k]))==10
    return answers

def run():
    assert __debug__
    for line in (ROOT/'hybrid.sha256').read_text(encoding='utf-8-sig').splitlines():
        name,sha=line.split()
        assert digest((ROOT/name).read_bytes())==sha.lower()
    py={r[0] for r in requests()}
    results={}
    data=rows()
    for excluded in [None]+sorted(py):
        model,_=learn(excluded,py)
        for rec in data:
            if rec['project']==excluded or (excluded is None and rec['project'] not in py):
                results[rec['id']]=choices(rec,model)
    assert len(results)==800
    f=ROOT/'hybrid-proposals.json'
    f.write_text(json.dumps(results))
    (ROOT/'hybrid-lock.txt').write_text(digest(f.read_bytes()))

def grade():
    path=ROOT/'hybrid-proposals.json'
    assert digest(path.read_bytes())==(ROOT/'hybrid-lock.txt').read_text()
    proposals=json.loads(path.read_text())
    cases=json.loads((ROOT/'grades.json').read_text())
    grade={r['id']:set(r['gold']) for r in json.loads((ROOT.parent/'focus-grades.json').read_text())}
    for r in cases:
        k=r['id']
        _,names,_,sha=load_case(k)
        assert sha==r['commit']
        for b in ['5','10']:
            for method,ids in proposals[k].items():
                hits=sum(names[i] in grade[k] for i in ids[:int(b)])
                r['answers'][b][method]=dict(found=hits,all=hits==r['size'],waste=int(b)-hits)
    report={}
    multi=[r for r in cases if r['size']>1]
    single=[r for r in cases if r['size']==1]
    for b in ['5','10']:
        report[b]={}
        for k in ['baseline','query','aligned','misplaced']:
            d=dict(all=stats(cases,b,k),multi=stats(multi,b,k),single=stats(single,b,k),
                   transfer=stats([r for r in multi if r['cohort']=='transfer'],b,k),
                   paired=change(multi,b,k),single_change=change(single,b,k))
            report[b][k]=d
            print(b,k,'complete',d['multi']['complete'],'single',d['single']['complete'],'transfer',d['transfer']['complete'])
    a=report['5'];t=a['aligned']
    passed=(t['paired']['delta']>=10 and t['transfer']['complete']>a['baseline']['transfer']['complete'] and
        t['multi']['complete']>max(a[k]['multi']['complete'] for k in ('query','misplaced')) and
        t['single_change']['lost']<=8 and t['all']['wasted']<=a['baseline']['all']['wasted']*1.01)
    (ROOT/'hybrid-report.json').write_text(json.dumps(dict(results=report,passed=passed),indent=2))
if __name__=='__main__':
    with threadpool_limits(limits=2):
        if 'grade' in sys.argv:grade()
        else:run()
