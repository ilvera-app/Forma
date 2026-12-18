import time,sys,json,statistics,torch,tempfile
from checks import *
from model import Model,predict
from data import generate
import linear
sys.path.insert(0,str(D.parents[1]/'memory'))
from review import copy_store
from checkpoint import Checkpoints
from store import encode,digest
def load(n):
    raw=torch.load(D/f'net{n}.pt',map_location='cpu',weights_only=True)
    m=Model(len(raw['vocab']))
    m.load_state_dict(raw['state'])
    return m.eval(),raw['vocab']
def verify():
    assert __debug__
    for line in (D/'frozen.txt').read_text(encoding='utf-8-sig').splitlines():
        name,sha=line.split()
        assert digest((D/name).read_bytes())==sha.lower()
def receipt(pred,examples):
    m=Checkpoints(D.parent/'goals/goals.sqlite')
    h=m.head()
    data=m.get(h,'intent/grade')
    mapping=m.get(h,'intent/questions')['binding']
    records=m.get(h,'intent/receipt-rows')
    m.close()
    # Pure diagnostic on a closed archive. No outcome is published.
    def hit(g,window):
        if g in (4,0):return None
        roles=['reference','body','file']+(['person'] if g!=2 else [])+(['instant'] if g==3 else [])
        hits=[k for k in window if all(records[k][mapping[c]]==data['card'][c] for c in roles)]
        return hits[0] if len(hits)==1 else None
    good=bad=exact=held=0
    for ex,g in zip(examples,pred[:,0,0],strict=True):
        expected=ex[4][0][0]
        if expected==4:held+=int(g in (0,4))
        else:exact+=int(expected==g)
        for w in data['windows']:
            found=hit(g,w)
            if found:
                if found==hit(expected,w):good+=1
                else:bad+=1
    return dict(correct_scope=exact,ambiguous_held=held,true_links=good,false_links=bad)

def score(fn,sets,ablate=None):
    results={}
    outputs={}
    for name,ex in sets.items():
        feed=[(n,-1 if ablate=='focus' else f,s,empty() if ablate=='state' else p,y) for n,f,s,p,y in ex]
        y=fn(feed)
        results[name]=metrics(ex,y)
        outputs[name]=y.tolist()
        if name=='prior':results['native']=receipt(y,ex)
    return results,outputs

def persist(net,examples,stats):
    previous=D.parent/'goals/goals.sqlite'
    y,scores,features=predict(net,examples)
    blobs=[np.ascontiguousarray(v).tobytes() for v in (y,scores,features)]
    refs=[dict(ref=digest(b),shape=list(a.shape),dtype=str(a.dtype)) for b,a in zip(blobs,(y,scores,features))]
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'copy'
        copy_store(previous,path)
        m=Checkpoints(path)
        root=m.head()
        note=dict(parent=root,origin='authored development trial',authority=None,enabled=False,
            parameters=digest((D/'net12500.pt').read_bytes()),arrays=refs)
        h=m.commit(root,'learned intent proposals',{'intent/vectors':note,'intent/dialogue-sources':
            [dict(names=n,selected=f,turn=t,before=p) for n,f,t,p,_ in examples],
            'intent/dialogue-audit':stats},blobs=blobs)
        m.close()
        m=Checkpoints(path)
        assert m.head()==h and m.get(h,'intent/vectors')==note
        for ref,b in zip(refs,blobs):assert m.bytes(ref['ref'])==b
        assert m.get(h,'intent/release')['enabled'] is False
        m.close()
        copy_store(path,D/'meaning.sqlite')
    return h

def main():
    verify()
    sets=dict(stress=list(generate(1000,7913,True)),authored=list(authored()),
        prefixes=list(contexts()),selection=list(selection()),corrections=list(corrections()),prior=list(prior()))
    stats={}
    predictions={}
    models={'linear':linear.fit(list(generate(12500,4041)))}
    small=load(1250)
    net=load(12500)
    models['small']=lambda e:predict(small,e)[0]
    models['full']=lambda e:predict(net,e)[0]
    models['no_state']=models['no_focus']=models['full']
    for name,fn in models.items():
        # Prefixes are first processed with no knowledge of the expected output.
        a,b=score(fn,sets,{'no_state':'state','no_focus':'focus'}.get(name))
        follow=[example('Did it save?',ex[4],0,pr) for ex,pr in zip(sets['prefixes'],b['prefixes'])]
        c,d=score(fn,dict(history=follow),{'no_state':'state','no_focus':'focus'}.get(name))
        a.update(c);b.update(d)
        stats[name]=a
        predictions[name]=b
        print(name,{k:r['exact'] for k,r in a.items() if k!='native'},a['native'],flush=True)
    confidence=stats['full']
    print('stress',confidence['stress'],'corrections',confidence['corrections'])
    trials=sets['authored']+sets['prefixes']+sets['selection']+sets['corrections']
    times=[]
    for ex in trials:
        t=time.perf_counter_ns()
        predict(net,[ex])
        times.append((time.perf_counter_ns()-t)/1e6)
    domain=example('learn intent the way a person shows it and put several goals into a non-text representation',empty())
    info=dict(ms=[statistics.median(times),sorted(times)[int(.95*len(times))],max(times)],
              out_of_domain_ungraded=models['full']([domain]).tolist(),stats=stats)
    info['snapshot']=persist(net,trials,info)
    (D/'results.json').write_text(json.dumps(info,indent=2))
    (D/'predictions.json').write_bytes(encode(predictions))
    print('ms median p95 max',info['ms'],'ungraded',info['out_of_domain_ungraded'])
if __name__=='__main__':main()
