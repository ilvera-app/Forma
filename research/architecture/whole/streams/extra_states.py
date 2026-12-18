"""Post-failure experiment. Keep the 300,000-state withholding untouched."""
from interfaces import *
from native import visit,files,verify,spec
from proof import classify,check_quotient,judge
from seal import check_blind
from latent import assisted
from trial import output
from machine import Machine,difference
import numpy as np
from backend import Native

def evaluate(name,q):
    ask=membership(name)
    first=load(output(name))['blind']
    hypothesis=Machine.parse(first['program'])
    original=judge(hypothesis,q,ask)
    revision=assisted(ask,lambda guess:difference(guess,q),snapshot=first)
    path=RAW/(name+'-extra-learning.json')
    put(path,revision)
    model=Machine.parse(revision['program'])
    check=judge(model,q,ask)
    require(check['exact'] and revision['verified'],'teacher did not recover exact behavior')
    c=Native(model)
    compiler=dict(trace=c.trace,tests=c.verify())
    return dict(blind=original,revised=check,learning=sha(path),teacher_calls=revision['teacher_calls'],cost=revision['cost'],
                counterexamples=[z['word']for z in revision['changes']],compiler=compiler)

def extended():
    check_blind()
    name='gb18030'
    original=verify(name)
    assert original['status']=='withhold' and original['cap']==300000
    version=sha(D/'source-gb18030.json')
    config=dict(scope=sha(D/'limits.md'),old=version,runtime=spec(),source=sha(D/'extra_states.py'),proof=sha(D/'proof.py'))
    location=D/'gb18030-extension.json'
    if not location.exists():
        obs=visit(name,360000)
        put(location,dict(observed=obs,config=config))
    data=load(location)
    assert data['config']==config
    observed=data['observed']
    assert observed['status']=='closed',observed['reason']
    assert observed['hashes']=={f.name:sha(f)for f in files(name)}
    graph,end,history=files(name)
    n=observed['state_entries']
    matrix=np.memmap(graph,mode='r',dtype='<u4',shape=(n,256))
    final=np.fromfile(end,dtype='B')
    q,k,steps=classify(matrix,final)
    check_quotient(matrix,final,q,k)
    with history.open('rb') as f:
        for i,j in enumerate(k):
            length=int.from_bytes(f.read(2),'little')
            w=f.read(length)
            assert len(w)==length and q.advance(w)==j
        assert not f.read()
    save=RAW/'gb18030-extended-machine.json'
    put(save,q.export())
    proof=RAW/'gb18030-extended-classes.u32'
    if not proof.exists():k.astype('<u4').tofile(proof)
    assert np.array_equal(np.fromfile(proof,dtype='<u4'),k)
    result=dict(reference=sha(location),classes=steps,model=sha(save),mapping=sha(proof),case=evaluate(name,q))
    assert sha(D/'source-gb18030.json')==version
    put(D/'gb18030-review.json',result)
    print(n,steps,result['case']['blind']['exact'],result['case']['revised']['exact'],flush=True)
if __name__=='__main__':
    assert __debug__
    extended()
