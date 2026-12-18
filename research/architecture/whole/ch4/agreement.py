"""Frozen comparisons of correlated representations. No optimization on the old archive."""
from supply import *
import numpy as np
from itertools import product
I=ROOT.parents[1]/'intent'
def source(name):
    if name=='previous':
        records=load(I/'conditional/paired-output.json')['paired']
    else:
        f=CACHE/('predictions-'+name+'.json')
        info=load(ROOT/('forecast-'+name+'.json'))
        assert info['predictions']==sha(f) and info['input']==sha(CACHE/'public-ask.json')
        records=load(f)
    probabilities=np.array([r['distribution']for r in records])
    assert probabilities.shape==(768,4) and (probabilities>=0).all() and np.allclose(probabilities.sum(1),1)
    return probabilities
def method(a,b):
    # The first rule requires identity and a committed estimate from at least one family.
    left=a.argmax(1);right=b.argmax(1)
    high=a.max(1)>=.8
    other=b.max(1)>=.8
    mixed=(a+b)*.5
    prod=a*b
    prod/=prod.sum(1,keepdims=True)
    return dict(concordance=left*(left==right)*(high|other),strict=left*(left==right)*high*other,
                arithmetic=mixed.argmax(1)*(mixed.max(1)>=.8),geometric=prod.argmax(1)*(prod.max(1)>=.8))
def sources(stage):
    groups={'early':(['previous'],['claim-plain']),
        'new_context':(['previous'],['claim-plain','claim-paired']),
        'one_seed':(['previous','adapt-ask-tune-509'],['claim-plain']),
        'two_seed':(['previous','adapt-ask-tune-509-817'],['claim-plain']),
        'full':(['previous','adapt-ask-tune-509-817'],['claim-plain','claim-paired']),
        'replacement':(['adapt-ask-tune-509-817'],['claim-plain','claim-paired']),
        'control':(['previous','adapt-ask-fixed-509-817'],['claim-plain','claim-paired'])}
    return groups[stage]
def emit(stage):
    arms=sources(stage)
    vectors=[[source(k)for k in arm] for arm in arms]
    lhs,rhs=[np.mean(v,0)for v in vectors]
    data={name:p.tolist() for name,p in method(lhs,rhs).items()}
    report=dict(lhs=lhs.tolist(),rhs=rhs.tolist(),arms=arms,choices=data,code=sha(ROOT/'agreement.py'),
        design=sha(ROOT/'agreement.md'),inputs=sha(CACHE/'public-ask.json'))
    path=CACHE/f'agreement-{stage}.json'
    put(path,report)
    return path
def audit(stage,public):
    from audit_language import panels,scope,groups
    inputs,truth=panels()
    assert inputs['ask']==load(CACHE/'public-ask.json')
    data=load(public)
    report={}
    for name,p in data['choices'].items():
        result=scope(p,truth['ask'],list(groups()))
        for row in result['unsafe']:row['text']=inputs['ask'][row['i']]
        report[name]=result
    keep=report['concordance']['summary']
    print(stage,keep,'strict',report['strict']['summary']['cohorts'],flush=True)
    put(ROOT/f'agreement-{stage}.json',dict(index=sha(public),policy=sha(ROOT/'agreement.py'),assessments=report,
        criterion='concordance',exposed=True,permission=None))
if __name__=='__main__':
    assert __debug__
    for name in sys.argv[1:]:audit(name,emit(name))
