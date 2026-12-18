from pathlib import Path
from run import *
import sys,tempfile
sys.path.insert(0,str(D.parents[1]/'memory'))
from checkpoint import Checkpoints
from review import copy_store
from store import encode,digest

KEYS=['code','fail']
def measurements(clf,x):
    n=len(x['code'])
    values=array(x,KEYS).reshape(n,n,-1)
    def assess(a):
        top=ranks(a)[:,0]
        if a.shape[1]<2:return top,np.full(n,-1e9)
        s=np.sort(a,axis=1)[:,-2:]
        return top,np.minimum(s[:,1],s[:,1]-s[:,0])
    scores=clf.decision_function(values.reshape(n*n,-1)).reshape(n,n)
    orig,strength=assess(scores)
    ix=np.broadcast_to(np.arange(n),(n,n))[~np.eye(n,dtype=bool)].reshape(n,n-1)
    minus=values[np.arange(n)[:,None],ix].copy()
    raw=minus[:,:,::2]
    minus[:,:,1::2]=raw/(raw.max(1,keepdims=True)+1e-6)
    absent=clf.decision_function(minus.reshape(n*(n-1),-1)).reshape(n,n-1)
    alt,other=assess(absent)
    wrong=ix[np.arange(n),alt]
    assert (wrong!=np.arange(n)).all()
    return orig,strength,wrong,other

def main():
    for line in (D/'missing.sha256').read_text(encoding='utf-8-sig').splitlines():
        name,sha=line.split()
        assert digest((D/name).read_bytes())==sha.lower()
    sets=datasets()
    hist={r:make(bank) for r,bank in sets['historical'].items()}
    projects=sorted(hist)
    results={}
    proposals=[]
    evidence=[]
    for repo,bank in sets['verified'].items():
        i=projects.index(repo)
        calibration=[projects[(i+j)%len(projects)] for j in (1,2,3)]
        train={k:v for k,v in hist.items() if k not in calibration and k!=repo}
        clf=model(train,KEYS)
        negatives=[]
        for r in calibration:
            winner,normal,wrong,absent=measurements(clf,hist[r])
            negatives.extend(normal[winner!=np.arange(len(normal))])
            negatives.extend(absent)
        threshold=float(max(negatives))
        winner,normal,wrong,absent=measurements(clf,make(bank))
        ok=winner==np.arange(len(winner))
        accepted=normal>threshold
        report=dict(n=len(bank),threshold=threshold,raw=int(ok.sum()),correct=int((accepted&ok).sum()),
            incorrect=int((accepted&~ok).sum()),missing_false=int((absent>threshold).sum()),
            calibration=calibration,training=sorted(train))
        results[repo]=report
        for j,row in enumerate(bank):
            proposals.append(dict(repo=repo,key=row['key'],match=bank[winner[j]]['key'],raw_score=float(normal[j]),
                without=bank[wrong[j]]['key'],without_score=float(absent[j]),cutoff=threshold,authority=None))
            evidence.append(dict(repo=repo,source=digest(encode(row['q'])),change=digest(encode(row['patch'])),
                                 tests=digest(encode(row['fail']))))
        print(repo,report['raw'],report['correct'],report['incorrect'],report['missing_false'],flush=True)
    total={k:sum(r[k] for r in results.values()) for k in ('n','raw','correct','incorrect','missing_false')}
    assert total['n']==499
    report=dict(summary=total,results=results,proposals=proposals)
    (D/'missing.json').write_bytes(encode(report))
    print(total,flush=True)
    previous=D.parent/'relations/guided.sqlite'
    if (D/'predictions.json').exists():
        with tempfile.TemporaryDirectory() as work:
            path=Path(work)/'copy'
            copy_store(previous,path)
            m=Checkpoints(path)
            h=m.commit(m.head(),'issue retrieval on separate projects',{'intent/retrieval':proposals,
                'intent/public-source-digests':evidence,'intent/retrieval-scope':dict(active=False,permission=None)})
            new=m.commit(h,'separate benchmark grades',{'intent/retrieval-results':results,
                'intent/project-ranks':json.loads((D/'predictions.json').read_text())})
            m.close()
            m=Checkpoints(path)
            assert m.head()==new and m.get(h,'intent/retrieval')==proposals
            assert not m.get(new,'intent/release')['enabled']
            assert 'intent/project-ranks' not in m.load(h)
            m.close()
            copy_store(path,D/'grounding.sqlite')
        print('Restart and grade isolation passed')
if __name__=='__main__':
    with threadpool_limits(limits=2):main()
