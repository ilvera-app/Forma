"""Fresh storage and field layouts, repeated language. A regression, never a new qualification."""
from architecture import D,I,Encoder,torch,words,pack,decide,SCOPE
from check_pairs import apply,readers
from replay import CODES
from binding import bind,proposal,current
from pathlib import Path
import tempfile,sys,json,random,hashlib


def verify_locks():
    for path in ('locked.json','paired-lock.json'):
        for name,expected in json.loads((D/path).read_text()).items():
            assert hashlib.sha256((D/name).read_bytes()).hexdigest()==expected,name


def run(which):
    verify_locks()
    seed=2761617
    title=['changesets','wiki','log'][which]
    texts=[r.split('|',1)[1] for r in (I/'linked'/(title+'.txt')).read_text(encoding='utf8').splitlines()]
    assert len(texts)==80
    model=readers()
    enc=Encoder()
    saved=[{} for _ in texts]
    for i in random.Random(seed).sample(range(len(texts)),len(texts)):
        law=apply(model,*pack(enc.embed([words(texts[i])])))
        saved[i]['scope']=decide(law['paired'][0])
    with tempfile.TemporaryDirectory() as td:
        path=Path(td)/'app'
        if which==0:
            from native import observation,independent,BASE
            samples,mapping,windows=observation(path,seed)
        if which==1:
            from wiki import create,independent,CARD as BASE
            samples,mapping,windows,refs=create(path,seed)
        if which==2:
            from django_log import observe,independent,CARD as BASE
            samples,mapping,windows=observe(path.with_suffix('.db'))
        for col in mapping.values():
            assert not bind([(v,{key:x for key,x in b.items() if key!=col}) for v,b in samples])
            assert not bind([(v,dict(b,tie=b[col])) for v,b in samples])
        # Perturb all opaque column names a second time without consulting labels.
        key=lambda s:hashlib.sha256((title+'-second-'+s).encode()).hexdigest()[:20]
        rename=lambda b:{key(k):v for k,v in reversed(list(b.items()))}
        m=bind([(x,rename(r)) for x,r in samples])
        assert len(m)==len(mapping)==5
        for i,pred in enumerate(saved):
            ctx=dict(project=title,revision='repeat',request=texts[i],user=BASE['person'])
            code=CODES[pred['scope']]
            pred['answers']=[]
            for w in windows:
                v=proposal(ctx,code,BASE,mapping,w)
                assert v['permission'] is None
                assert not current(v,dict(ctx,revision='changed'),code,BASE,mapping,w)
                changed={name:rename(obs) for name,obs in w.items()}
                assert proposal(ctx,code,BASE,m,changed)['candidate']==v['candidate']
                pred['answers'].append(v['candidate'])
        file=D/(title+'-decisions.json')
        if file.exists():assert saved==json.loads(file.read_text())
        else:file.write_text(json.dumps(saved,indent=1))
        if which==0:actual={str(k):v for k,v in independent(path).items()}
        elif which==1:actual=independent(path,refs)
        else:actual=independent()
        stored=json.loads(file.read_text())
        labels=[r.split('|')[0] for r in (I/'linked'/(title+'.txt')).read_text(encoding='utf8').splitlines()]
        controls=[dict(correct=0,false=0,possible=0) for _ in range(2)]
        exact=ambiguous=0
        for label,pred in zip(labels,stored,strict=True):
            if label=='clarify':ambiguous+=int(label==pred['scope'])
            else:exact+=int(label==pred['scope'])
            for j,(group,output) in enumerate(zip(windows,pred['answers'],strict=True)):
                score=controls[int(j>=7)]
                wanted=[]
                for name,row in group.items():
                    record=actual[name]
                    assert record=={k:row[col] for k,col in mapping.items()}
                    if label=='clarify':continue
                    fields=['file','reference','body']
                    if label!='shared':fields.append('person')
                    if label=='timed':fields.append('instant')
                    if all(record[x]==BASE[x] for x in fields):wanted.append(name)
                score['possible']+=int(len(wanted)==1)
                if output!=None:score['correct' if wanted==[output] else 'false']+=1
        controls[0].update(exact=exact,ambiguous=ambiguous)
        source=json.loads((D/'paired-results.json').read_text())['scores']['paired']['decision']['cohorts']
        assert [(a['seven'],a['stress']) for a in source.values()][6+which]==tuple(controls)
        assert controls[0]['possible']==120 and controls[1]['possible']==180
        summary=dict(original=controls[0],stress=controls[1],renamed=1200,stale_rejected=1200,development=True)
        print(title,summary)
        (D/(title+'-regression.json')).write_text(json.dumps(summary,indent=2))


if __name__=='__main__':
    run(int(sys.argv[1]))
