"""Offline one-request trial against a pinned Git checkout. Never changes the checkout."""
from focus_rank import *
import source

def locate(project,base,question):
    check_freeze()
    assert question.strip()
    indexed=requests()+fresh()+holdout()
    if not any(r==project and c==base for r,_,c,_,_ in indexed):
        raise ValueError('Choose a project and commit from the indexed study')
    training=requests()
    excluded=project if any(row[0]==project for row in training) else None
    train=train_data(training)
    chosen=[(x,y,w) for r,x,y,w in train if r!=excluded]
    xs,ys,weights=zip(*chosen)
    x=np.vstack(xs);y=np.concatenate(ys);weight=np.concatenate(weights)
    def score(width,target):
        net=ExtraTreesClassifier(n_estimators=96,max_depth=20,min_samples_leaf=2,max_features='sqrt',
              random_state=4417,n_jobs=2)
        net.fit(x[:,:width],y,sample_weight=weight)
        return net.predict_proba(target[:,:width])[:,1]
    with tempfile.TemporaryDirectory() as work:
        old=source.cache
        try:
            source.cache=Path(work)
            source.process(project,[(project,'query',base,question,None)],{})
            with np.load(Path(work)/'query.npz',allow_pickle=False) as f:
                corpus=f['features']
                paths=f['paths'].tolist()
                hashes=f['oids'].tolist()
        finally:source.cache=old
    ids=shortlist(corpus)
    contents=list(blobs(project,[hashes[j] for j in ids],Counter()))
    extra=analyze(question,[paths[j] for j in ids],contents)
    raw=normalize(corpus)[ids]
    features=np.hstack([raw[:,:58],extra,raw[:,58:68]])
    result={}
    for name,w in [('local',features.shape[1]-10),('with_history',features.shape[1])]:
        s=score(w,features)
        result[name]=[dict(path=paths[ids[i]],blob=hashes[ids[i]]) for i in order(s)[:5]]
    return dict(project=project,base=base,rankings=result,permission=None,active=False)
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('project')
    parser.add_argument('base')
    parser.add_argument('request')
    args=parser.parse_args()
    print(json.dumps(locate(args.project,args.base,args.request),indent=2))
