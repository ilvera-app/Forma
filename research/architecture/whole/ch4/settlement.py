"""Separate the scope a settled request would have from an objection that it is not settled."""
from agreement import *
def vote(a,b,threshold=.80):
    # The previously fixed four-to-one loss ratio. Do not select a threshold on the panels.
    if not (a.shape==b.shape and a.ndim==2 and a.shape[1]==4):raise ValueError('invalid hypotheses')
    for v in (a,b):
        if not np.isfinite(v).all() or np.any(v<0) or not np.allclose(v.sum(1),1.,atol=.00001):raise ValueError('invalid probabilities')
    left=1+a[:,1:].argmax(1)
    right=1+b[:,1:].argmax(1)
    ids=np.arange(len(a))
    agreement=left==right
    positive=np.maximum(a[ids,left],b[ids,right])>=threshold
    objection=np.maximum(a[:,0],b[:,0])>=threshold
    # Ties for the leading scope supply no unique resolution.
    unique=(((a[:,1:]==a[ids,left,None]).sum(1)==1)&((b[:,1:]==b[ids,right,None]).sum(1)==1))
    return left*(agreement&positive&~objection&unique)
def save_round(stage):
    families=sources(stage)
    vectors=[np.mean([source(k)for k in arm],0)for arm in families]
    a,b=vectors
    result=vote(a,b)
    assert np.array_equal(result,vote(b,a))
    for perm in [[1,3,2],[2,1,3],[2,3,1],[3,1,2],[3,2,1]]:
        ids=np.array([0,*perm])
        assert np.array_equal(result,ids[vote(a[:,ids],b[:,ids])])
    path=CACHE/f'settlement-{stage}.json'
    put(path,dict(ids=result.tolist(),families=families,left=a.tolist(),right=b.tolist(),program=sha(ROOT/'settlement.py'),prior=sha(ROOT/'agreement.py'),
          wording=sha(CACHE/'public-ask.json'),permutations=5))
    return path
def score_round(name,path):
    from audit_language import panels,scope,groups
    v,y=panels()
    z=load(path)
    assert load(CACHE/'public-ask.json')==v['ask']
    r=scope(z['ids'],y['ask'],list(groups()))
    others=[i for i in range(720,768)if ['clarify','shared','personal','timed'][z['ids'][i]]!=y['ask'][i]]
    print(name,r['summary'],others,flush=True)
    put(ROOT/f'settlement-{name}.json',dict(retrospective=True,exposed=True,permission=None,chosen_after_inspection=True,
            pin=sha(path),controls_missed=others,**r))
if __name__=='__main__':
    assert __debug__
    for tag in sys.argv[1:]:score_round(tag,save_round(tag))
