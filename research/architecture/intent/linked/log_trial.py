"""Last authored native test. Fixed weights and per-window challenges."""
from second import Revised,verify,disjoint
from forecast import D,LABELS,disclose,words
from lock import mark
from django_log import CARD,observe,independent,SITE
from consensus import seal
from binding import inspect_window
import json,tempfile,random,sys
from pathlib import Path
from collections import Counter


def check(pin=False):
    data={name:mark(D/name) for name in ['log.txt','django_log.py','log_trial.py','confirmation.md',
          'consensus.py','cross-results.json','cross-predictions.json']}
    data['django']=mark(SITE/'django/contrib/admin/models.py')
    data['prior']=verify()
    lock=D/'log-pinned.json'
    if pin:
        with lock.open('x') as out:json.dump(data,out,indent=2)
    if data!=json.loads(lock.read_text()):raise ValueError('changed confirmation inputs')
    return mark(lock)


def grade(stored,db):
    cases=[s.split('|')[0] for s in (D/'log.txt').read_text().splitlines()]
    assert Counter(cases)=={k:20 for k in LABELS}
    results={}
    for mode in ('consensus','joint-cross','joint','previous','individual','direct'):
        marks=Counter(exact=0,ambiguous=0,correct=0,possible=0,false=0)
        stress=Counter(correct=0,possible=0,false=0)
        errors=[]
        for i,(truth,p) in enumerate(zip(cases,stored['predictions'],strict=True)):
            pred=disclose(p['codes']['joint-cross' if mode=='consensus' else mode])
            marks['ambiguous' if truth=='clarify' else 'exact']+=int(truth==pred)
            failures=[]
            for j,(window,proposed) in enumerate(zip(stored['windows'],p['decisions'],strict=True)):
                scores=marks if j<7 else stress
                choice=proposed[mode]
                expected=[]
                for name in window:
                    record=db[name]
                    if truth=='clarify':continue
                    if any(CARD[k]!=record[k] for k in ('file','reference','body')):continue
                    if truth in ('personal','timed') and CARD['person']!=record['person']:continue
                    if truth=='timed' and CARD['instant']!=record['instant']:continue
                    expected.append(name)
                scores['possible']+=int(len(expected)==1)
                if choice is not None:
                    if [choice]==expected:scores['correct']+=1
                    else:
                        failures.append(j)
                        scores['false']+=1
            if failures or pred!=truth:
                errors.append(dict(index=i,truth=truth,guess=pred,wrong=failures))
        assert marks['possible']==120 and stress['possible']==180
        results[mode]=dict(seven=dict(marks),stress=dict(stress),errors=errors,
            meets_numbers=marks['exact']>=54 and marks['ambiguous']==20 and marks['false']==0 and marks['correct']>=108,
            extra_pass=stress['false']==0 and stress['correct']>=162)
    return results


def run(output):
    pin=check()
    texts=[r.split('|')[1] for r in (D/'log.txt').read_text().splitlines()]
    disjoint(texts,[])
    wiki={tuple(words(r.split('|')[1])) for r in (D/'wiki.txt').read_text().splitlines()}
    assert not wiki.intersection(tuple(words(t)) for t in texts)
    reader=Revised()
    order=list(range(80))
    random.Random(187298).shuffle(order)
    out=[None]*80
    with tempfile.TemporaryDirectory() as td:
        samples,mapping,windows=observe(Path(td)/'admin.sqlite3')
        for i in order:
            value=reader.receipts(texts[i])
            codes=value['codes']
            ctx=dict(project='Django admin',revision='isolated',request=texts[i],user=CARD['person'])
            value['decisions']=[]
            for group in windows:
                current=seal(ctx,codes,CARD,mapping,group)
                assert current['permission'] is None
                scores={k:inspect_window(code,CARD,mapping,group) for k,code in codes.items()}
                scores['consensus']=current['candidate']
                if current['candidate'] is not None:
                    assert scores['consensus']==scores['joint-cross']
                value['decisions'].append(scores)
            out[i]=value
        assert pin==check()
        pred=output/'log-predictions.json'
        with pred.open('x') as file:
            json.dump(dict(predictions=out,pin=pin,mapping=mapping,samples=samples,windows=windows),file,indent=1)
        stored=json.loads(pred.read_text())
        db=independent()
        for w in windows:
            for k,obs in w.items():assert {f:obs[c] for f,c in mapping.items()}==db[k]
        scores=grade(stored,db)
    assert pin==check()
    result=dict(pin=pin,predictions=mark(pred),primary='consensus',receipts=scores,reference=db,release=False)
    print({k:(v['seven'],v['stress']) for k,v in scores.items()})
    with (output/'log-results.json').open('x') as f:json.dump(result,f,indent=2)


if __name__=='__main__':
    if '--pin' in sys.argv:print(check(True))
    elif '--recheck' in sys.argv:
        with tempfile.TemporaryDirectory() as td:
            run(Path(td))
            assert mark(Path(td)/'log-predictions.json')==mark(D/'log-predictions.json')
    else:run(D)
