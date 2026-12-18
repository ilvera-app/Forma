"""Archive only. Preserve every variant, stage forecast and failure."""
from architecture import D,I,torch,SCOPE,Encoder,minibatch,pack,forecast,decide,words,load
import json,sys,hashlib,random
from collections import Counter
sys.path.insert(0,str(I/'linked'))
from recount import groups,accepted
# Inspect exactly the existing receipt shapes.
WINDOWS=[[0],[1],[2],[3],[4],[5],[0,6],[7],[1,2],[0,1],[0,2],[0,7],[1,7],[2,7],[0,1,2,7]]
CODES=dict(zip(SCOPE,(0,15,3,1),strict=True))


def grade(rows,predicted):
    c=Counter(exact=0,ambiguous=0,correct=0,possible=0,false=0)
    extra=Counter(correct=0,possible=0,false=0)
    errors=[]
    for (tag,text),guess in zip(rows,predicted,strict=True):
        c['ambiguous' if tag=='clarify' else 'exact']+=int(tag==guess)
        wrong=[]
        for j,g in enumerate(WINDOWS):
            counts=c if j<7 else extra
            gold=accepted(CODES[tag],g)
            got=accepted(CODES[guess],g)
            counts['possible']+=int(gold is not None)
            if got is not None:
                if got==gold:counts['correct']+=1
                else:
                    counts['false']+=1
                    wrong.append(j)
        if tag!=guess:errors.append(dict(text=text,truth=tag,predicted=guess,false=wrong))
    assert c['possible']==120 and extra['possible']==180
    return dict(seven=dict(c),stress=dict(extra),errors=errors,
                seven_pass=c['exact']>=54 and c['ambiguous']==20 and c['false']==0 and c['correct']>=108,
                extra_pass=extra['false']==0 and extra['correct']>=162)


def cases():
    cases=groups()
    assert len(cases)==9 and all(Counter(y for y,_ in q)==dict.fromkeys(SCOPE,20) for q in cases.values())
    pairs=[s.split('|') for s in (I/'assurance/questions.txt').read_text(encoding='utf8').splitlines()]
    assert len(pairs)==24
    return cases,[(y,t) for y,t,_ in pairs]+[('clarify',t) for _,_,t in pairs]


def run():
    assert __debug__
    cohorts,matched=cases()
    models=load()
    rows=[r for q in cohorts.values() for r in q]+matched
    sequences=[words(t) for _,t in rows]
    trained={tuple(words(t)) for _,t in json.loads((D/'training.json').read_text())}
    assert not {tuple(t) for t in sequences}&trained
    order=random.Random(921542).sample(range(len(rows)),len(rows))
    encoder=Encoder()
    vectors=minibatch(encoder,[sequences[j] for j in order])
    forecasts={name:[None]*len(order) for name in models}
    for start in range(0,len(order),32):
        chunk=order[start:start+32]
        output=forecast(models,*pack(vectors[start:start+32]))
        for name,probabilities in output.items():
            for ix,p in zip(chunk,probabilities,strict=True):
                forecasts[name][ix]=dict(distribution=p.tolist(),decision=decide(p),top=SCOPE[int(p.argmax())])
    for ix in order[::33]:
        one=forecast(models,*pack(encoder.embed([sequences[ix]])))
        for k,probs in one.items():
            assert forecasts[k][ix]['decision']==decide(probs[0])
    f=D/'saved.json'
    if f.exists():assert forecasts==json.loads(f.read_text())
    else:f.write_text(json.dumps(forecasts,indent=1))
    forecasts=json.loads(f.read_text())
    results={}
    for name,p in forecasts.items():
        modes={}
        for key in ('decision','top'):
            selected=[x[key] for x in p]
            scores={title:grade(t,selected[i*80:i*80+80]) for i,(title,t) in enumerate(cohorts.items())}
            contrast=selected[-48:]
            modes[key]=dict(cohorts=scores,
                            pairs=dict(clear=sum(a==b for (a,t),b in zip(matched[:24],contrast[:24],strict=True)),
                                       withheld=contrast[24:].count('clarify')))
            print(name,key,[(v['seven']['exact'],v['seven']['ambiguous'],v['seven']['correct'],v['seven']['false'],
                             v['stress']['false']) for v in scores.values()],modes[key]['pairs'])
        results[name]=modes
    out=dict(primary='conditional',development=True,release=False,scores=results)
    (D/'results.json').write_text(json.dumps(out,indent=2))


if __name__=='__main__':run()
