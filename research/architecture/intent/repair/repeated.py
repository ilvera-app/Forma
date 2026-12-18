"""Only supplied operational access. The observer sees neither truth nor regime."""
from continuity import *
import repeat_fixture
from collections import defaultdict

def learn(ask,width):
    samples=[]
    def record(bits):
        z=ask(bits)
        samples.append(z)
        return z
    original,n=infer(record,width,'adaptive')
    groups=signatures(samples)
    shape=shape_of(groups,samples[0][1])
    changing=[]
    for z in [0,1]:
        left=samples[z]
        right=ask((z,)*width)
        assert left[0]==right[0]
        a=[r for r in left[1].values() if tuple(sorted(r))==shape]
        b=[r for r in right[1].values() if tuple(sorted(r))==shape]
        changing.append({k for k in shape if a[0][k]!=b[0][k]} if len(a)==len(b)==1 else set())
    varying=set.intersection(*changing)
    return dict(shape=shape,groups=groups,varying=varying,original=original,n=n)

def select(mem,current,mode):
    shape=current['shape']
    groups=current['groups']
    if mode=='isolated':return current['original']
    records=[h for h in mem if h['shape']==shape and shape]
    if len(records)<2:return {}
    sets=[set(pattern(h['groups'])) for h in records]
    required=set.union(*sets)
    if mode=='intersection':required=set.intersection(*sets)
    if mode=='repeat':
        # No missing correspondence is excused by frequency alone.
        for cols in tuple(required):
            evidence=[set(cols)<=h['varying'] for h in records if cols not in pattern(h['groups'])]
            if len(evidence)>=2 and all(evidence):
                if cols not in pattern(groups) and not set(cols)<=current['varying']:return {}
                required.remove(cols)
    if not required:return {}
    return recover([tuple(sorted(required))]*2,groups)

def predict(sessions):
    all_predictions=[]
    for i,(current,cases) in enumerate(sessions):
        answers={}
        for name in ['isolated','intersection','union','repeat','forward']:
            memory=[s for j,(s,_) in enumerate(sessions) if (j<i if name=='forward' else j!=i)]
            mapping=select(memory,current,'repeat' if name=='forward' else name)
            if name=='isolated':hits=[sorted(match(mapping,v,r,decide)) for v,r in cases]
            else:hits=[scoped_hits(mapping,current['shape'],v,r) for v,r in cases]
            answers[name]=hits
        all_predictions.append(answers)
    return all_predictions

def run(seed):
    sessions=[]
    def calibrate(ask,width):
        data=learn(ask,width)
        cases=[]
        sessions.append((data,cases))
        def stage(values,rows):cases.append((values,rows))
        return stage
    bench.checked()
    before=bench.manifest(bench.S)
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)/'app'
        shutil.copytree(bench.S,root,ignore=shutil.ignore_patterns('.git'))
        assert bench.manifest(root)==before
        grade=repeat_fixture.exercise(root,Path(td)/'observations.db',calibrate,seed)
    assert bench.manifest(bench.S)==before
    bench.checked()
    outputs=predict(sessions)
    assert len(outputs)==40
    store=D/f'repeat-{seed}.json'
    store.write_text(json.dumps(outputs,sort_keys=True))
    scores=defaultdict(Counter)
    slices=defaultdict(lambda:defaultdict(Counter))
    for batch,predictions in zip(grade,json.loads(store.read_text()),strict=True):
        for name,answers in predictions.items():
            for t,hits in zip(batch['tests'],answers,strict=True):
                key=('correct' if t['eligible'] and hits==t['native'] else 'wrong') if len(hits)==1 else ('miss' if t['eligible'] else 'withheld')
                scores[name][key]+=1
                slices[name][batch['regime']][key]+=1
    print(dict(scores))
    print(dict(slices['repeat']))
    calls=sum(s['n'] for s,_ in sessions)
    assert all(sum(c.values())==400 for c in scores.values())
    (D/f'study-{seed}.json').write_text(json.dumps(dict(scores=scores,slices=slices,calls=calls,extra=len(sessions)*2),indent=2)+'\n')

if __name__=='__main__':run(int(sys.argv[1]) if len(sys.argv)>1 else 427201)
