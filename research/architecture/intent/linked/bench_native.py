from lock import checked,mark
from reader import *
from signed import grade
from binding import bind, proposal, current
from native import observation, independent, BASE
import random,json,tempfile,math,time,psutil,re
from collections import Counter


def native_grade(answers, codes, cases, windows, records):
    result={}
    for mode,candidates in answers.items():
        marks=Counter(exact=0,ambiguous=0,correct=0,possible=0,false=0)
        stress=Counter(correct=0,possible=0,false=0)
        errors=[]
        for i,((truth,text),guesses) in enumerate(zip(cases,candidates,strict=True)):
            pred=disclose(codes[i]['codes'][mode])
            marks['ambiguous' if truth=='clarify' else 'exact']+=int(truth==pred)
            bad=0
            for j,(choice,window) in enumerate(zip(guesses,windows,strict=True)):
                c=marks if j<7 else stress
                matches=[]
                for name in window:
                    record=records[int(name)]
                    if truth=='clarify':continue
                    if any(BASE[key]!=record[key] for key in ('file','reference','body')):continue
                    if truth!='shared' and record['person']!=BASE['person']:continue
                    if truth=='timed' and record['instant']!=BASE['instant']:continue
                    matches.append(name)
                c['possible']+=int(len(matches)==1)
                if choice is not None:
                    if [choice]==matches:c['correct']+=1
                    else:
                        c['false']+=1
                        bad+=1
            if truth!=pred or bad:
                errors.append(dict(text=text,truth=truth,guess=pred,false=bad))
        assert marks['possible']==120
        result[mode]=dict(seven=dict(marks),stress=dict(stress),errors=errors,
                          meets_numbers=marks['exact']>=54 and marks['ambiguous']==20 and marks['correct']>=108
                          and marks['false']==0)
    return result


def controls(samples,mapping,windows):
    context=dict(project='hg',revision='1',user='owner',request='request')
    assert len(samples)==4 and len(mapping)==5
    k=next(iter(windows[0]))
    full=windows[0][k]
    for key,col in mapping.items():
        assert not bind([(a,dict(b,alias=b[col])) for a,b in samples])
        assert not bind([(a,{k:v for k,v in b.items() if k!=col}) for a,b in samples])
        shadow=dict(full)
        del shadow[col]
        assert proposal(context,1,BASE,mapping,dict(windows[0],partial=shadow))['candidate'] is None
    for code in (1,3,15):
        assert proposal(context,code,BASE,mapping,windows[6])['candidate'] is None
        record=proposal(context,code,BASE,mapping,windows[0])
        assert record['candidate']==k and record['permission'] is None
        assert current(record,context,code,BASE,mapping,windows[0])
        for key in context:
            assert not current(record,{**context,key:'changed'},code,BASE,mapping,windows[0])
        assert not current(record,context,code,BASE,mapping,windows[6])
    return dict(missing=5,ties=5,partial_competitors=5,duplicates=3,changed_context=12,changed_evidence=3)


def transform(names,focus,text):
    order=[2,0,1]
    replacements=['Orchid','Copperwood','Flax']
    lookup=dict(zip(names,replacements,strict=True))
    transformed=re.sub(r'\b\w+\b',lambda m:lookup.get(m[0],m[0]),text)
    return [replacements[i] for i in order],order.index(focus),transformed


def compare(model,args,normal):
    alt=interpret(model.effects,model.encoder,*transform(*args))
    remap={str([2,0,1][int(edge[0])])+edge[1:] for edge in alt['proposal']}
    assert remap==set(normal['candidate']['proposal'])


def evaluate(root,receipt_file,signed_file,write):
    pin=checked(root)
    cases=[s.split('|',1) for s in (root/receipt_file).read_text(encoding='utf-8').splitlines()]
    assert Counter(k for k,t in cases)=={k:20 for k in LABELS}
    turns=[line.split('|') for line in (root/signed_file).read_text(encoding='utf8').splitlines()]
    assert len(turns)==60
    texts=[text for _,text in cases]
    inputs=[(['Dune','Moss','Coral'],int(j),s) for j,_,s in turns]
    training={tuple(words(t)) for _,t in json.loads((D/'training.json').read_text())}
    training.update(tuple(unmark(t)[0]) for _,_,t,_ in json.loads((D/'effects-training.json').read_text()))
    all_test=[tuple(words(t)) for t in texts+[x[2] for x in inputs]]
    assert len(set(all_test))==len(all_test)
    overlap=training&set(all_test)
    assert not overlap,overlap
    order=list(range(len(inputs)+len(texts)))
    random.Random(48465).shuffle(order)
    reader=Reader()
    raw=[None]*len(texts)
    signed=[None]*len(inputs)
    timings={'signed':[],'receipt':[]}
    for i in order:
        start=time.perf_counter()
        if i<len(texts):
            raw[i]=reader.receipts(texts[i])
            timings['receipt'].append(time.perf_counter()-start)
        else:
            j=i-len(texts)
            signed[j]=reader.signed(*inputs[j])
            timings['signed'].append(time.perf_counter()-start)
            compare(reader,inputs[j],signed[j])
    assert checked(root)==pin
    with tempfile.TemporaryDirectory() as td:
        folder=Path(td)/'sample'
        samples,mapping,windows=observation(folder,82753)
        guard=controls(samples,mapping,windows)
        answers={mode:[] for mode in raw[0]['codes']}
        for i,item in enumerate(raw):
            for mode,code in item['codes'].items():
                context=dict(project='sample',revision='current',request=texts[i],user=BASE['person'])
                answers[mode].append([proposal(context,code,BASE,mapping,w)['candidate'] for w in windows])
        inputs=dict(pin=pin,windows=windows,calibration=samples,mapping=mapping,
                    signed=signed,forecast=raw,answers=answers)
        pred=write/'native-predictions.json'
        with pred.open('x') as fh:json.dump(inputs,fh,indent=1)
        # Reopen saved predictions before reading independent native grades.
        frozen=json.loads(pred.read_text())
        independent_rows=independent(folder)
        scores=native_grade(frozen['answers'],frozen['forecast'],cases,frozen['windows'],independent_rows)
    y=[set(g.split()) for j,g,s in turns]
    signed_scores=grade(frozen['signed'],y)
    print({k:(v['seven'],v['stress']) for k,v in scores.items()},flush=True)
    print(signed_scores,flush=True)
    assert checked(root)==pin
    result=dict(pin=pin,predictions=mark(pred),primary='paired',receipt=scores,reference=independent_rows,
                checks=guard,signed=signed_scores,renamed=len(turns),overlap=len(overlap),
                p95_ms={k:round(sorted(t)[math.ceil(.95*len(t))-1]*1000,2) for k,t in timings.items()},
                peak_mib=round(psutil.Process().memory_info().peak_wset/2**20,2),release=False)
    with (write/'native-results.json').open('x') as fh:json.dump(result,fh,indent=2)


if __name__=='__main__':
    evaluate(D,'changesets.txt','dispatch.txt',D)
