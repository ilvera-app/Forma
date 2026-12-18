"""Second trial. All earlier scores remain frozen."""
from evaluate import *
from confirm import Verifier,contrasts
from constraints import ACTIONS
from train_veto import arrays
import annotated

def agreement(p):
    # Recover only a scope supported by both generations. A disagreement cannot turn
    # a request for clarification into an answer.
    if p['primary']=='clarify' and p['direct']==p['previous']:return p['direct']
    return p['primary']

@torch.inference_mode()
def propose(bundle,verifier,sample):
    p=query(bundle,sample)
    if not sample[0]:
        p['candidate']=agreement(p)
        return p
    names,focus,text=sample
    vectors=bundle[0][0].embed([words(text)])
    x,it,owners,y=tensorize([(names,focus,text,None)],vectors,1)
    scores=verifier(x[owners],it).softmax(-1)
    witnesses=[]
    for i in range(len(names)):
        for t,k in enumerate(scores[i].argmax(1).tolist()):
            if k>len(ACTIONS):
                witnesses.append(dict(edge=str(i)+'!'+ACTIONS[k-1-len(ACTIONS)],token=t,score=round(float(scores[i,t,k]),6)))
    verified={w['edge'] for w in witnesses}
    earlier=set(p['previous'])
    corroborated=verified&(set(p['independent'])|set(p['direct_witnesses']))
    combined=earlier|corroborated
    p['verifier']=sorted(earlier|verified)
    p['candidate']=sorted(combined)
    p['secondary_evidence']=witnesses
    p['candidate_conflicts']=sorted(z for z in combined if '!' in z and z.replace('!','') in combined)
    p['candidate_withheld']=sorted(z.replace('!','') for z in p['candidate_conflicts'])
    assert earlier<=combined
    return p

def native_tags(folder,cohort,preds):
    root=folder/'tags'
    cal,card,ids=annotated.create(root)
    rows=annotated.view(root)
    pairs=[(c,rows[ids[i]]) for i,c in enumerate(cal)]
    binding=verified2.bind(pairs)
    assert set(binding)==set(card)
    windows=[{ids[i]:rows[ids[i]] for i in seq} for seq in [[6],[10],[11],[8],[9],[7],[6,12]]]
    for g,roles in ROLES.items():
        assert verified2.match(roles,binding,card,windows[-1]) is None
        for role in roles:
            partial={k:v for k,v in rows[ids[6]].items() if k!=binding[role]}
            assert verified2.match(roles,binding,card,{'incomplete':partial,**windows[0]}) is None
            tied=verified2.bind([(x,dict(y,alias=x[role])) for x,y in pairs])
            assert verified2.match(roles,tied,card,windows[0]) is None
    outputs={k:[verified2.assess(p[k],binding,card,windows,ROLES) for p in preds] for k in ('previous','direct','primary','candidate')}
    file=D/'tags-decisions.json'
    file.write_text(json.dumps(outputs))
    actual=annotated.native(root)
    result={}
    for k,out in json.loads(file.read_text()).items():
        c=Counter(exact=0,ambiguous=0,correct=0,possible=0,false=0,false_prompts=0,withheld_clear=0)
        mistakes=[]
        for (t,s),p,hits in zip(cohort,preds,out,strict=True):
            guess=p[k]
            c['ambiguous' if t=='clarify' else 'exact']+=int(t==guess)
            c['withheld_clear']+=int(t!='clarify' and guess=='clarify')
            wrong=0
            for w,h in zip(windows,hits,strict=True):
                real=[v for v in w if t!='clarify' and all(actual[v][f]==card[f] for f in ('body','file','reference'))
                      and (t=='shared' or actual[v]['person']==card['person']) and (t!='timed' or actual[v]['instant']==card['instant'])]
                if len(real)==1:c['possible']+=1
                if h is not None:
                    if real==[h]:c['correct']+=1
                    else:wrong+=1
            if t!=guess:mistakes.append(dict(text=s,truth=t,guess=guess,wrong_windows=wrong))
            c['false']+=wrong
            c['false_prompts']+=int(bool(wrong))
        assert c['possible']==120
        result[k]=dict(counts=c,errors=mistakes)
    return result

def recount(group,examples,preds):
    # Reuse actual saved native decisions for the first four cohorts. Candidate
    # decisions equal either the primary decisions or the direct ones by construction.
    saved=json.loads((D/(group+'-decisions.json')).read_text())
    c=Counter(exact=0,ambiguous=0,correct=0,possible=0,false=0,false_prompts=0,withheld_clear=0)
    mistakes=[]
    truth_windows=dict(shared={0,1,2},personal={0,2},timed={0},clarify=set())
    for i,((t,q),p) in enumerate(zip(examples,preds,strict=True)):
        g=p['candidate']
        k='primary' if g==p['primary'] else 'direct'
        assert p[k]==g
        hits={j for j,h in enumerate(saved[k][i]) if h is not None}
        assert hits==truth_windows[g]
        c['ambiguous' if t=='clarify' else 'exact']+=int(t==g)
        c['withheld_clear']+=int(t!='clarify' and g=='clarify')
        c['correct']+=len(hits&truth_windows[t])
        c['possible']+=len(truth_windows[t])
        c['false']+=len(hits-truth_windows[t])
        c['false_prompts']+=int(bool(hits-truth_windows[t]))
        if t!=g:mistakes.append([q,t,g])
    return dict(counts=c,errors=mistakes)

def main():
    assert __debug__
    verify()
    for line in (D/'second.freeze').read_text().splitlines():
        expected,name=line.split()
        assert sha(D/name)==expected
    cohort=parse(D/'tags.txt')
    assert Counter(t for t,s in cohort)==dict.fromkeys(LABEL,20)
    old=mail_data()
    assert len({tuple(words(s)) for group in old+[cohort] for t,s in group})==400
    assert not {tuple(words(s)) for t,s in scopes.examples()}&{tuple(words(s)) for t,s in cohort}
    rows,labels,tags=link_data()
    prior=json.loads((D/'predictions.json').read_text())
    rows,labels,tags=rows[:312],labels[:312],tags[:312]
    for line in (D/'guards.txt').read_text().splitlines():
        tag,focus,edges,text=line.split('|')
        labels.append(set(edges.split()))
        tags.append(tag)
        rows.append((['Lotus','Aspen','Cedar'],int(focus),text))
    assert len(rows)==372
    from confirm import corpus
    original,_=corpus()
    train={tuple(unmark(s)[0]) for _,_,s,_ in original+list(constraints.examples())+list(contrasts())}
    overlap=[i for i,(_,_,s) in enumerate(rows) if tuple(words(s)) in train]
    del original,_
    print('duplicates',overlap,flush=True)
    assert not [i for i in overlap if i>=312]
    bundle=load_models()
    verifier=Verifier()
    verifier.load_state_dict(torch.load(D/'confirm.pt',map_location='cpu',weights_only=True))
    verifier.eval()
    all_rows=rows+link_data()[0][312:]
    inputs=[(None,None,s) for _,s in cohort]+all_rows
    index=list(range(len(inputs)))
    random.Random(33157).shuffle(index)
    out=[None]*len(index)
    for i in index:out[i]=propose(bundle,verifier,inputs[i])
    save=D/'second-predictions.json'
    save.write_text(json.dumps(out,indent=2))
    predictions=json.loads(save.read_text())
    for p in prior[:320]:p['candidate']=agreement(p)
    report={k:recount(k,x,prior[80*i:80*(i+1)]) for i,(k,x) in enumerate(zip(('git','publication','archive','mail'),old))}
    with tempfile.TemporaryDirectory() as td:
        tag_results=native_tags(Path(td),cohort,predictions[:80])
    report['tags']=tag_results['candidate']
    for k,s in report.items():print(k,s['counts'])
    before=predictions[80:392]
    for p,q in zip(before,prior[320:632],strict=True):
        assert all(p[k]==v for k,v in q.items())
    trials={}
    for tag,testing,gold,types,p in [('new',rows,labels,tags,predictions[80:452]),('first',*link_data(),before+predictions[452:])]:
        mapped=[dict(previous=x['previous'],primary=x['candidate'],naive=x['verifier']) for x in p]
        s=signed(testing,gold,types,mapped)
        trials[tag]=dict(candidate=s['primary'],verifier=s['naive'],previous=s['previous'])
        for key,z in trials[tag].items():print(tag,key,z['fresh']['counts'])
    print('regression',trials['new']['candidate']['regression']['counts'])
    renamed=[]
    for names,j,text in rows[312:]:
        new=['Valley','Orchid','Gale']
        for a,b in zip(names,new):text=re.sub(r'\b'+a+r'\b',b,text)
        renamed.append(propose(bundle,verifier,(new,j,text)))
    testdata=[dict(previous=x['previous'],primary=x['candidate'],naive=x['verifier']) for x in before+renamed]
    changes=sum(x['candidate']!=z['candidate'] for x,z in zip(renamed,predictions[392:452],strict=True))
    summary=dict(receipt=report,tags=tag_results,limits=trials,renamed=signed(rows,labels,tags,testdata)['primary']['fresh']['counts'],
                 changes=changes,overlap=overlap)
    (D/'second-results.json').write_text(json.dumps(summary,indent=2)+'\n')

if __name__=='__main__':main()
