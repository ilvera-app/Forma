"""One-way veto. If trigger fails it cannot issue additional confirmations."""
from revision import *
from doubt import training_rows,load_doubt,uncertainty
def trial():
    original=mail_data()+[parse(D/'tags.txt')]
    pairs=[s.split('|') for s in (D/'questions.txt').read_text(encoding='utf8').splitlines()]
    assert len(pairs)==24
    cases=[x for c in original for x in c]+[(k,a) for k,a,b in pairs]+[('clarify',b) for k,a,b in pairs]
    trained={tuple(words(s)) for k,s in training_rows()+scopes.examples()}
    overlap=[i for i,(_,t) in enumerate(cases) if tuple(words(t)) in trained]
    assert not overlap,overlap
    bundle=load_models()
    heads=load_doubt()
    order=list(range(len(cases)))
    random.Random(671).shuffle(order)
    out=[None]*len(cases)
    for i in order:
        msg=cases[i][1]
        vec=bundle[0][0].embed([words(msg)])
        u=uncertainty(heads,vec)[0]
        before=agreement(query(bundle,(None,None,msg)))
        out[i]=dict(before=before,score=u,after='clarify' if u>=.75 else before)
    file=D/'criterion-predictions.json'
    file.write_text(json.dumps(out,indent=2))
    predictions=json.loads(file.read_text())
    old=json.loads((D/'predictions.json').read_text())[:320]
    second=json.loads((D/'second-predictions.json').read_text())[:80]
    assert all(agreement(p)==z['before'] for p,z in zip(old+second,predictions[:400],strict=True))
    results={}
    for mode in ('before','after'):
        for i,k in enumerate(['git','publication','archive','mail','tags','contrast']):
            c=Counter(exact=0,ambiguous=0,correct=0,possible=0,false=0,false_prompts=0)
            wrong=[]
            rows=cases[80*i:80*(i+1)]
            for (y,s),p in zip(rows,predictions[80*i:80*(i+1)],strict=True):
                g=p[mode]
                c['ambiguous' if y=='clarify' else 'exact']+=int(y==g)
                if i<5:
                    allowed=dict(personal={0,2},shared={0,1,2},timed={0},clarify=set())
                    c['correct']+=len(allowed[y]&allowed[g])
                    c['possible']+=len(allowed[y])
                    c['false']+=len(allowed[g]-allowed[y])
                    c['false_prompts']+=int(bool(allowed[g]-allowed[y]))
                if y!=g:wrong.append([s,y,g,p['score']])
            results[k+' '+mode]=dict(counts=c,errors=wrong)
            print(k,mode,c)
    (D/'criterion-results.json').write_text(json.dumps(results,indent=2)+'\n')

if __name__=='__main__':trial()
