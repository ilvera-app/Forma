"""Keep both assignments and score against the immutable exposed archive."""
from invariance import Listener
from architecture import D,SCOPE,words,Encoder,torch,pack,decide,minibatch
import sys
sys.path.insert(0,str(D))
from replay import cases,grade
import json, random


def readers():
    out={}
    for mode,group in torch.load(D/'paired.pt',map_location='cpu',weights_only=True).items():
        out[mode]=[]
        for state in group:
            m=Listener()
            m.load_state_dict(state)
            out[mode].append(m.eval())
    return out


@torch.inference_mode()
def apply(models,x,valid):
    return {k:torch.stack([m(x,valid)[0].softmax(1) for m in group]).mean(0) for k,group in models.items()}


def run():
    assert __debug__
    cohorts,matched=cases()
    models=readers()
    rows=[row for q in cohorts.values() for row in q]+matched
    seq=[words(text) for _,text in rows]
    learned={tuple(words(text)) for row in json.loads((D/'pairs.json').read_text()) for text in row[1:3]}
    common={tuple(t) for t in seq}&learned
    if common:raise ValueError('Overlapping examples, cannot score: '+str(common))
    order=random.Random(63268).sample(range(len(seq)),len(seq))
    enc=Encoder()
    vectors=minibatch(enc,[seq[j] for j in order])
    forecasts={name:[None]*len(order) for name in models}
    for start in range(0,len(order),30):
        chunk=order[start:start+30]
        for name,probabilities in apply(models,*pack(vectors[start:start+30])).items():
            for ix,p in zip(chunk,probabilities,strict=True):
                forecasts[name][ix]=dict(distribution=p.tolist(),decision=decide(p),top=SCOPE[int(p.argmax())])
    path=D/'paired-output.json'
    if path.exists():assert forecasts==json.loads(path.read_text())
    else:path.write_text(json.dumps(forecasts,indent=1))
    results={}
    for name,p in json.loads(path.read_text()).items():
        outputs={}
        for k in ('decision','top'):
            selected=[x[k] for x in p]
            scores={title:grade(t,selected[i*80:i*80+80]) for i,(title,t) in enumerate(cohorts.items())}
            contrast=selected[-48:]
            outputs[k]=dict(cohorts=scores,
                            pairs=dict(clear=sum(a==b for (a,t),b in zip(matched[:24],contrast[:24],strict=True)),
                                       withheld=contrast[24:].count('clarify')))
            print(name,k,[(v['seven']['exact'],v['seven']['ambiguous'],v['seven']['correct'],v['seven']['false'],
                             v['stress']['false']) for v in scores.values()],outputs[k]['pairs'])
        results[name]=outputs
    (D/'paired-results.json').write_text(json.dumps(dict(scores=results,release=False),indent=2))


if __name__=='__main__':run()
