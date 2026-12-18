"""Frozen Trac replication and independent readback."""
from lock import checked,mark
from reader import *
from binding import bind, proposal, current
from signed import grade
from wiki import CARD,create,independent
from bench_native import transform
import json, tempfile, time, psutil, random, math
from collections import Counter

FILES=['crossed.py','cross_effects.py','cross.pt','cross-effects.pt','cross-training.json',
       'cross-effects-training.json','wiki.py','wiki.txt','branches.txt','second.py','revision.md',
       'pinned.json','native-results.json','native-predictions.json']


def verify(pin=False):
    first=checked(D)
    hashes={p:mark(D/p) for p in FILES}
    hashes['first']=first
    for f in ('trac/env.py','trac/wiki/model.py','trac/db/sqlite_backend.py'):
        hashes[f]=mark(D/'tracvendor'/f)
    lock=D/'cross-pinned.json'
    if pin:
        with lock.open('x') as out:json.dump(hashes,out,indent=2)
    if hashes!=json.loads(lock.read_text()):raise ValueError('changed replication')
    return mark(lock)


class Revised(Reader):
    def __init__(self):
        super().__init__()
        self.models.update(load(D/'cross.pt'))
        self.effects.load_state_dict(torch.load(D/'cross-effects.pt',weights_only=True,map_location='cpu'))


def inputs():
    texts=[r.split('|',1)[1] for r in (D/'wiki.txt').read_text(encoding='utf8').splitlines()]
    turns=[(['Indigo','Maple','Hazel'],int(j),s) for j,_,s in
           (r.split('|') for r in (D/'branches.txt').read_text(encoding='utf8').splitlines())]
    assert len(turns)==60 and len(texts)==80
    return texts,turns


def disjoint(texts,turns):
    previous={tuple(words(t)) for _,t in json.loads((D/'cross-training.json').read_text())}
    previous.update(tuple(unmark(t)[0]) for _,_,t,_ in json.loads((D/'cross-effects-training.json').read_text()))
    for name in ('changesets.txt','dispatch.txt'):
        previous.update(tuple(words(t.split('|')[-1])) for t in (D/name).read_text().splitlines())
    for name in (D/'explore.json',I/'assurance/review-evidence.json'):
        previous.update(tuple(words(x['text'])) for x in json.loads(name.read_text()))
    test=[tuple(words(t)) for t in texts+[x[-1] for x in turns]]
    assert len(set(test))==len(test) and not previous.intersection(test)


def grade_receipt(saved,db):
    cases=[s.split('|')[0] for s in (D/'wiki.txt').read_text(encoding='utf8').splitlines()]
    assert Counter(cases)=={k:20 for k in LABELS}
    results={}
    for mode in saved['forecasts'][0]['codes']:
        c=Counter(exact=0,ambiguous=0,correct=0,possible=0,false=0)
        stress=Counter(correct=0,possible=0,false=0)
        errors=[]
        for i,(truth,pred,match) in enumerate(zip(cases,saved['forecasts'],saved['links'],strict=True)):
            forecast=disclose(pred['codes'][mode])
            c['ambiguous' if truth=='clarify' else 'exact']+=int(truth==forecast)
            fail=[]
            for j,(group,returned) in enumerate(zip(saved['windows'],match[mode],strict=True)):
                record=c if j<7 else stress
                expected=[]
                for name in group:
                    real=db[name]
                    if truth=='clarify':continue
                    fields=['file','body','reference']
                    if truth in ('personal','timed'):fields.append('person')
                    if truth=='timed':fields.append('instant')
                    if all(real[k]==CARD[k] for k in fields):expected.append(name)
                record['possible']+=int(len(expected)==1)
                if returned is not None:
                    if [returned]==expected:record['correct']+=1
                    else:
                        record['false']+=1
                        fail.append(j)
            if forecast!=truth or fail:
                errors.append(dict(index=i,truth=truth,guess=forecast,wrong=fail))
        assert c['possible']==120 and stress['possible']==180
        results[mode]=dict(seven=dict(c),stress=dict(stress),errors=errors,
                           meets_numbers=c['false']==0 and c['exact']>=54 and c['ambiguous']==20 and c['correct']>=108,
                           extra_pass=stress['false']==0 and stress['correct']>=162)
    return results


def validate(samples,mapping,windows):
    for key,col in mapping.items():
        assert not bind([(a,dict(b,tie=b[col])) for a,b in samples])
        assert not bind([(a,{k:v for k,v in b.items() if k!=col}) for a,b in samples])
        partial=dict(next(iter(windows[0].values())))
        del partial[col]
        context=dict(project='wiki',revision='first',request='trial',user='tester')
        assert proposal(context,1,CARD,mapping,dict(windows[0],partial=partial))['candidate'] is None
        for code in (1,3,15):
            snapshot=proposal(context,code,CARD,mapping,windows[0])
            assert snapshot['candidate'] is not None
            assert not current(snapshot,dict(context,revision='next'),code,CARD,mapping,windows[0])
            assert not current(snapshot,context,code,CARD,mapping,windows[6])
            assert proposal(context,code,CARD,mapping,windows[6])['candidate'] is None


def run(output):
    pin=verify()
    texts,turns=inputs()
    disjoint(texts,turns)
    reader=Revised()
    prior=restore()
    order=list(range(140))
    random.Random(390781).shuffle(order)
    out=[None]*80
    signed=[None]*60
    first=[None]*60
    costs={'signed':[],'receipt':[]}
    for i in order:
        start=time.perf_counter()
        if i<80:
            out[i]=reader.receipts(texts[i])
            costs['receipt'].append(time.perf_counter()-start)
        else:
            j=i-80
            signed[j]=reader.signed(*turns[j])
            costs['signed'].append(time.perf_counter()-start)
            first[j]=interpret(prior,reader.encoder,*turns[j])
            alt=interpret(reader.effects,reader.encoder,*transform(*turns[j]))
            remapped={str([2,0,1][int(edge[0])])+edge[1:] for edge in alt['proposal']}
            assert remapped==set(signed[j]['candidate']['proposal'])
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)/'trac'
        samples,mapping,windows,refs=create(root,90761)
        validate(samples,mapping,windows)
        links=[]
        for text,pred in zip(texts,out,strict=True):
            ctx=dict(project='wiki',revision='live',user=CARD['person'],request=text)
            links.append({k:[proposal(ctx,code,CARD,mapping,w)['candidate'] for w in windows]
                          for k,code in pred['codes'].items()})
        snapshot=dict(pin=pin,signed=signed,older=first,forecasts=out,links=links,
                      windows=windows,samples=samples,mapping=mapping)
        assert verify()==pin
        path=output/'cross-predictions.json'
        with path.open('x') as f:json.dump(snapshot,f,indent=1)
        saved=json.loads(path.read_text())
        db=independent(root,refs)
        for group in windows:
            for k,obs in group.items():
                assert {r:obs[c] for r,c in mapping.items()}==db[k]
    receipts=grade_receipt(saved,db)
    gold=[set(s.split('|')[1].split()) for s in (D/'branches.txt').read_text().splitlines()]
    scores=grade(saved['signed'],gold)
    scores['first_effects']=grade([dict(row,candidate=old) for row,old in zip(signed,first,strict=True)],gold)['candidate']
    print({k:(v['seven'],v['stress']) for k,v in receipts.items()},flush=True)
    print(scores)
    assert verify()==pin
    result=dict(pin=pin,predictions=mark(path),primary='joint-cross',receipt=receipts,signed=scores,reference=db,
                renamed=60,overlap=0,p95_ms={k:round(sorted(t)[math.ceil(.95*len(t))-1]*1000,2) for k,t in costs.items()},
                peak_mib=round(psutil.Process().memory_info().peak_wset/2**20,2),release=False)
    with (output/'cross-results.json').open('x') as f:json.dump(result,f,indent=2)


if __name__=='__main__':
    if '--pin' in sys.argv:print(verify(True))
    elif '--recheck' in sys.argv:
        with tempfile.TemporaryDirectory() as td:
            run(Path(td))
            assert json.loads((Path(td)/'cross-predictions.json').read_text())==json.loads((D/'cross-predictions.json').read_text())
    else:run(D)
