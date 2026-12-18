from doubt_trial import *
def native_tags(folder,cohort,preds,save):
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
    file=save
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

def recount(examples,states,threshold):
    h=dict(personal={0,2},shared={0,1,2},timed={0},clarify=set())
    c=Counter(exact=0,ambiguous=0,correct=0,false=0,possible=0,false_prompts=0,withheld_clear=0)
    mistakes=[]
    for (t,s),r in zip(examples,states,strict=True):
        g=r['before'] if r['score']<threshold else 'clarify'
        c['ambiguous' if t=='clarify' else 'exact']+=int(t==g)
        c['correct']+=len(h[t]&h[g])
        c['possible']+=len(h[t])
        c['false']+=len(h[g]-h[t])
        c['false_prompts']+=int(bool(h[g]-h[t]))
        c['withheld_clear']+=int(t!='clarify' and g=='clarify')
        if t!=g:mistakes.append([s,t,g])
    return dict(counts=c,errors=mistakes,passed=c['exact']>=54 and c['ambiguous']==20 and c['correct']>=108 and c['false']==0)

def main():
    old=mail_data()+[parse(D/'tags.txt')]
    new=parse(D/'followup.txt')
    assert Counter(t for t,s in new)==dict.fromkeys(LABEL,20)
    prior={tuple(words(s)) for group in old+[training_rows(),scopes.examples()] for t,s in group}
    assert len({tuple(words(s)) for t,s in new}-prior)==80
    states=json.loads((D/'criterion-predictions.json').read_text())
    scores={}
    for i,name in enumerate(('git','publication','archive','mail','tags')):
        scores[name]={}
        for threshold in (.05,.1,.2,.25,.3,.5,.75):
            scores[name][threshold]=recount(old[i],states[80*i:80*i+80],threshold)
        print(name,scores[name][.25]['counts'])
    bundle=load_models()
    heads=load_doubt()
    idx=list(range(80))
    random.Random(121).shuffle(idx)
    new_states=[None]*80
    for i in idx:
        text=new[i][1]
        r=query(bundle,(None,None,text))
        before=agreement(r)
        u=uncertainty(heads,bundle[0][0].embed([words(text)]))[0]
        new_states[i]=dict(before=before,score=u,previous=r['previous'],direct=before,
                         primary=before if u<.75 else 'clarify',candidate=before if u<.25 else 'clarify')
    saved=D/'followup-predictions.json'
    saved.write_text(json.dumps(new_states))
    with tempfile.TemporaryDirectory() as td:
        tag_results=native_tags(Path(td),new,json.loads(saved.read_text()),D/'followup-decisions.json')
    for threshold,mode in [(.75,'primary'),(.25,'candidate')]:
        assert tag_results[mode]['counts']==recount(new,new_states,threshold)['counts']
    print(tag_results['primary'],tag_results['candidate'])
    (D/'tradeoff-results.json').write_text(json.dumps(dict(old=scores,new=tag_results),indent=2))
if __name__=='__main__':main()
