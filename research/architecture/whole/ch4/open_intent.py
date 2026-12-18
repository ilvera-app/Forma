"""Independent, one-way test of whether a requirement is unsettled. No new commitments."""
from supply import *
I=ROOT.parents[1]/'intent'
sys.path.insert(0,str(I/'assurance'))
from doubt import load_doubt,uncertainty,training_rows
from features import Encoder,minibatch,torch,words
torch.set_num_threads(1)
def emit():
    visible=load(CACHE/'public-ask.json')
    train={tuple(words(s)) for k,s in training_rows()}
    assert all(tuple(words(t))not in train for t in visible)
    models=load_doubt()
    vec=minibatch(Encoder(),[words(t)for t in visible])
    scores=uncertainty(models,vec)
    prev=load(I/'assurance/criterion-predictions.json')
    assert max(abs(p['score']-x) for p,x in zip(prev,scores[:400]+scores[720:],strict=True))<.001
    past=load(CACHE/'settlement-new_context.json')
    assert sha(CACHE/'settlement-new_context.json')==load(ROOT/'settlement-new_context.json')['pin']
    choices={k:[a if b<threshold else 0 for a,b in zip(past['ids'],scores,strict=True)] for k,threshold in
             [('prior_conservative',.25),('even_odds',.5),('first_trial',.75)]}
    put(CACHE/'open-intent.json',dict(main='even_odds',mentions=sha(CACHE/'public-ask.json'),sensor=sha(I/'assurance/doubt.pt'),
          source=sha(I/'assurance/doubt.py'),estimator=sha(ROOT/'open_intent.py'),scores=scores,choices=choices))
def audit():
    from audit_language import panels,scope,groups
    src=load(CACHE/'open-intent.json')
    cases,labels=panels()
    assert cases['ask']==load(CACHE/'public-ask.json')
    result={}
    for k,v in src['choices'].items():
        result[k]=scope(v,labels['ask'],list(groups()))
        print(k,result[k]['summary'],flush=True)
    put(ROOT/'open-intent.json',dict(audit=sha(CACHE/'open-intent.json'),scores=result,exposed=True))
if __name__=='__main__':
    assert __debug__
    for cmd in sys.argv[1:]:{'predict':emit,'audit':audit}[cmd]()
