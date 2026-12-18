"""Warm, single-encoding advisory replay. Compares every variant to the frozen outputs."""
from revision import *
from doubt import load_doubt,uncertainty
from scope_ledger import restriction_review
from decision import fingerprint
from partner import partner
from witness import probe

def read(f):return json.loads((D/f).read_text(encoding='utf8'))

class Once:
    """A request-local value, never a lookup table across requests."""
    def __init__(self,x,enc):
        self.tokens=words(x)
        self.vec=enc.embed([self.tokens])
    def embed(self,seq):
        assert seq==[self.tokens]
        return self.vec

def main():
    assert __debug__
    verify()
    bundle=load_models()
    verifier=Verifier()
    verifier.load_state_dict(torch.load(D/'confirm.pt',map_location='cpu',weights_only=True))
    verifier.eval()
    uncertainty_models=load_doubt()
    texts=[s for cohort in mail_data()+[parse(D/'tags.txt'),parse(D/'followup.txt')] for _,s in cohort]
    language=link_data()[0]
    language.extend((['Lotus','Aspen','Cedar'],int(j),s) for kind,j,g,s in
                    (line.split('|') for line in (D/'guards.txt').read_text(encoding='utf8').splitlines()))
    inputs=[(None,None,s) for s in texts]+language
    assert len(inputs)==912
    def answer(x):
        vector=Once(x[2],bundle[0][0])
        b=((vector,*bundle[0][1:]),*bundle[1:])
        if x[0]:
            p=propose(b,verifier,x)
            record=restriction_review(p)
            signed=record['proposal']
            return dict(interpretations=signed,questions=record['unresolved']+record['candidate_restrictions'],
                        details=dict(message=x[2],items=x[0],focus=x[1],evidence=record,permission=None))
        proposed=agreement(query(b,x))
        risk=uncertainty(uncertainty_models,vector.vec)[0]
        scope='clarify' if risk>=.25 else proposed
        return dict(interpretations=[scope],questions=['scope'] if scope=='clarify' else [],
                    details=dict(message=x[2],proposal=proposed,unsettled=risk,permission=None))
    answer(inputs[0])
    answer(inputs[-1])
    order=list(range(len(inputs)))
    random.Random(59017).shuffle(order)
    parent=sha(M/'connected.sqlite')
    timings={'receipts':[],'restrictions':[]}
    def stream(db):
        copy_store(M/'connected.sqlite',db)
        j=Journal(db)
        try:
            j.add('gate','local audit','A',details=live.load(C/'regressions.json'))
            out=[None]*len(order)
            for i in order:
                x=inputs[i]
                t=time.perf_counter_ns()
                prediction=answer(x)
                j.add('proposal','reader',fingerprint(x),**prediction)
                timings['restrictions' if x[0] else 'receipts'].append((time.perf_counter_ns()-t)/1e6)
                out[i]=prediction
            j.restart()
            for h,i in zip(j.history[1:],order,strict=True):
                state=j.db.get(h,'intent4/state')
                assert state['permission'] is None and state['source']==fingerprint(inputs[i])
                assert state['details']==out[i]['details'] and state['interpretations']==out[i]['interpretations']
                assert state['questions']==out[i]['questions'] and state['hard']==j.original['hard']
            j.rollback_probe()
            cases=partner(j)
            j.add('gate','local audit','D',details=dict(status='pending human evidence',scores=None))
            for x in live.load(C/'signals.json'):
                truth=x['truth']
                table=x['table']
                g,trace,status=probe(table,lambda k,i:(str(i),table[truth][k]),complete=True,max_errors=1)
                assert g in (None,truth)
                j.add('probe','controlled experiment',fingerprint(x),signals=dict(curiosity=True,doubt=False,satisfaction=True),
                    details=dict(source='synthetic witnesses',case=x['index'],hypothesis=g,checks=trace,status=status))
            j.restart()
            return j.history,out
        finally:j.db.close()
    with tempfile.TemporaryDirectory() as td:
        db=Path(td)/'history'
        first,out=stream(db)
        print('first run',len(first),flush=True)
        other,again=stream(Path(td)/'replay')
        assert other==first and again==out
        copy_store(db,D/'shadow.sqlite')
    assert parent==sha(M/'connected.sqlite')
    # Only now open expected predictions. No scores or evaluation prompts in the inference path.
    expected=[s['before'] if s['score']<.25 else 'clarify' for s in read('criterion-predictions.json')[:400]]
    expected.extend(s['candidate'] for s in read('followup-predictions.json'))
    assert [a['interpretations'][0] for a in out[:480]]==expected
    reviews=read('review-evidence.json')
    reviews=reviews[:312]+reviews[372:]+reviews[312:372]
    for prior,actual in zip(reviews,out[480:],strict=True):
        assert prior.pop('text')==actual['details']['message']
        assert actual['details']['evidence']==prior
    costs={k:sorted(v)[math.ceil(.95*len(v))-1] for k,v in timings.items()}
    result=dict(head=first[-1],steps=len(first),equivalent=True,matched=len(out),p95_ms=costs,
                peak_mib=psutil.Process().memory_info().peak_wset/2**20,release=False,permission=None)
    print(result)
    (D/'shadow.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':main()
