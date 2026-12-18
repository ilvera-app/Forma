"""Only the harness can access labels. Persist proposals before opening native grades."""
from inference import *
import tempfile,random,time,math,psutil,re
from collections import Counter
import constraints,scopes
sys.path.insert(0,str(I/'goals'))
import project,verified2,tar_trial,mailbox_trial
from decision import Journal,copy_store,M
ROLES={'personal':['file','body','reference','person'],'shared':['file','body','reference'],
       'timed':['file','body','reference','person','instant']}
def parse(filename):
    return [s.split('|',1) for s in filename.read_text(encoding='utf8').splitlines()]
def mail_data():
    return [parse(f) for f in [I/'goals/questions.txt',R/'questions.txt',R/'archive2.txt',D/'mail.txt']]
def link_data():
    rows=live.samples()
    labels=[set(x['gold']) for x in live.load(I/'relations/bridge.json')['examples']]
    for name,task,*_ in live.load(I/'check/situations.json'):labels.extend([set(),{'0'+task}])
    for file in ('challenge.txt','clauses2.txt','link_cases.txt'):
        labels.extend(set(line.split('|')[-2].split()) for line in (R/file).read_text().splitlines())
    tags=['old']*156+['reports']*16+['first']*40+['second']*40+['links']*60
    for line in (D/'limits.txt').read_text(encoding='utf8').splitlines():
        tag,focus,edges,text=line.split('|')
        labels.append(set(edges.split()))
        tags.append(tag)
        rows.append((['Birch','Clover','Flint'],int(focus),text))
    assert len(labels)==len(rows)==len(tags)==372
    return rows,labels,tags

def grade_decisions(path,group,all_guesses,examples):
    """Match observed columns before opening native truth for this engine."""
    files=path/group
    if group in ('git','publication'):
        files.mkdir()
        cal,card,ids=project.create(files)
        observations=project.read(files,ids)
        seq=[[6],[9],[10],[8],[11],[7],[6,12]]
    elif group=='archive':
        cal,card=tar_trial.write(files)
        observations=tar_trial.view(files)
        ids=[str(i) for i in range(13)]
        seq=[[6],[10],[11],[8],[9],[7],[6,12]]
    else:
        cal,card,ids=mailbox_trial.make(files)
        observations=mailbox_trial.observe(files)
        seq=[[6],[10],[11],[8],[9],[7],[6,12]]
    pairs=[(src,observations[ids[i]]) for i,src in enumerate(cal)]
    bindings=verified2.bind(pairs)
    assert set(bindings)==set(card)
    windows=[{str(ids[i]):observations[ids[i]] for i in indexes} for indexes in seq]
    outcomes={}
    for mode in ('previous','direct','primary'):
        outcomes[mode]=[verified2.assess(p[mode],bindings,card,windows,ROLES) for p in all_guesses]
    save=D/(group+'-decisions.json')
    save.write_text(json.dumps(outcomes))
    pinned=sha(save)
    controls=0
    for label,fields in ROLES.items():
        assert verified2.match(fields,bindings,card,windows[0])==str(ids[6])
        assert verified2.match(fields,bindings,card,windows[-1]) is None
        for role in fields:
            stripped={a:b for a,b in observations[ids[6]].items() if a!=bindings[role]}
            tied=verified2.bind([(x,dict(y,copycol=x[role])) for x,y in pairs])
            for w,b in [({'x':stripped},bindings),({'x':stripped,**windows[0]},bindings),
                        (windows[0],tied),(windows[0],{})]:
                assert verified2.match(fields,b,card,w) is None
                controls+=1
    if group in ('git','publication'):
        actual={str(i):project.native(files,i) for i in observations}
    elif group=='archive':actual=tar_trial.native(files)
    else:actual=mailbox_trial.independent(files)
    results={}
    for mode,proposals in json.loads(save.read_text()).items():
        c=Counter(exact=0,ambiguous=0,correct=0,possible=0,false=0,false_prompts=0,withheld_clear=0)
        mistakes=[]
        for (t,s),prediction,links in zip(examples,all_guesses,proposals,strict=True):
            guess=prediction[mode]
            c['ambiguous' if t=='clarify' else 'exact']+=int(t==guess)
            c['withheld_clear']+=int(t!='clarify' and guess=='clarify')
            errors=0
            for w,hit in zip(windows,links,strict=True):
                valid=[]
                for ident in w:
                    r=actual[ident]
                    if t=='clarify' or any(card[x]!=r[x] for x in ('file','body','reference')):continue
                    if t!='shared' and r['person']!=card['person']:continue
                    if t=='timed' and r['instant']!=card['instant']:continue
                    valid.append(ident)
                c['possible']+=int(len(valid)==1)
                if hit is not None:
                    if valid==[hit]:c['correct']+=1
                    else:errors+=1
            if t!=guess:mistakes.append(dict(text=s,expected=t,guess=guess,wrong_windows=errors))
            c['false']+=errors
            c['false_prompts']+=int(errors>0)
        assert c['possible']==120
        results[mode]=dict(counts=c,errors=mistakes,passed=c['exact']>=54 and c['ambiguous']==20 and c['correct']>=108 and c['false']==0)
    assert sha(save)==pinned
    return dict(results=results,controls=controls)

def signed(rows,labels,tags,pred):
    report={}
    for mode in ['previous','naive','primary']:
        result={}
        for subset in ('regression','fresh','report','request','implicit','explicit'):
            c=Counter(n=0,exact=0,required=0,lost=0,reversed=0,extra_veto=0,extra_request=0,missing_request=0,
                      invented_background=0,conflicts=0)
            errors=[]
            for i,(turn,g,tag,p) in enumerate(zip(rows,labels,tags,pred,strict=True)):
                if not (subset==tag or subset=='regression' and i<312 or subset=='fresh' and i>=312):continue
                got=set(p[mode])
                c['n']+=1
                c['required']+=sum('!' in z for z in g)
                c['exact']+=int(got==g)
                c['lost']+=sum('!' in z for z in g-got)
                c['extra_veto']+=sum('!' in z for z in got-g)
                c['reversed']+=sum('!' in z and z.replace('!','') in got for z in g-got)
                c['extra_request']+=sum('!' not in z for z in got-g)
                c['missing_request']+=sum('!' not in z for z in g-got)
                c['invented_background']+=int(not g and bool(got))
                c['conflicts']+=int(any('!' in z and z.replace('!','') in got for z in got))
                if got!=g:errors.append(dict(i=i,text=turn[2],missing=sorted(g-got),extra=sorted(got-g)))
            result[subset]=dict(counts=c,errors=errors)
        report[mode]=result
    return report

def verify():
    for line in (D/'freeze.txt').read_text().splitlines():
        expected,name=line.split()
        assert sha(D/name)==expected,name

def run():
    assert __debug__
    verify()
    mail=mail_data()
    texts=[s for cohort in mail for _,s in cohort]
    assert len(set(texts))==320 and all(Counter(k for k,_ in cohort)==dict.fromkeys(LABEL,20) for cohort in mail)
    rows,labels,tags=link_data()
    training={tuple(words(s)) for _,s in scopes.examples()}
    train2={tuple(unmark(s)[0]) for _,_,s,_ in constraints.examples()}
    duplicate=[i for i,t in enumerate(texts) if tuple(words(t)) in training]
    duplicate2=[i for i,(_,_,t) in enumerate(rows) if tuple(words(t)) in train2]
    print('duplicates',duplicate,duplicate2,flush=True)
    assert not [i for i in duplicate if i>=240] and not [i for i in duplicate2 if i>=312]
    order=list(range(692))
    random.Random(52711).shuffle(order)
    inputs=[(None,None,t) for t in texts]+rows
    start=time.perf_counter()
    bundle=load_models()
    outputs=[None]*len(order)
    elapsed=[]
    with tempfile.TemporaryDirectory() as td:
        db=Path(td)/'journal'
        copy_store(M/'connected.sqlite',db)
        j=Journal(db)
        for i in order:
            sample=inputs[i]
            t=time.perf_counter_ns()
            p=query(bundle,sample)
            assert p['authority'] is None
            if i>=320:
                assert set(p['previous'])<=set(p['primary'])
                assert all(x.replace('!','') in p['withheld'] for x in p['conflicts'])
            j.add('proposal','reader',live.fingerprint(sample),interpretations=[p['primary']] if i<320 else p['primary'],
                questions=(['scope'] if p['primary']=='clarify' else []) if i<320 else p['open']+p['conflicts'],
                details=dict(input=list(sample),prediction=p))
            outputs[i]=p
            elapsed.append((time.perf_counter_ns()-t)/1e6)
        j.restart()
        for i,head in zip(order,j.history,strict=True):
            s=j.db.get(head,'intent4/state')
            assert s['details']['prediction']==outputs[i] and s['permission'] is None
        j.db.close()
        copy_store(db,D/'proposals.sqlite')
    out=D/'predictions.json'
    out.write_text(json.dumps(outputs,indent=2))
    pinned=sha(out)
    print('saved before grading',pinned,flush=True)
    preds=json.loads(out.read_text())
    assert [r['previous'] for r in preds[:240]]==live.load(R/'predictions2.json')['four_votes']
    assert [r['previous'] for r in preds[320:632]]==[r['interpretations'] for r in live.load(C/'links-live.json')]
    receipt={}
    for k,name in enumerate(('git','publication','archive','mail')):
        with tempfile.TemporaryDirectory() as td:
            receipt[name]=grade_decisions(Path(td),name,preds[k*80:(k+1)*80],mail[k])
            print(name,receipt[name]['results']['primary']['counts'],flush=True)
    scores=signed(rows,labels,tags,preds[320:])
    for name,r in scores.items():
        print(name,r['regression']['counts'],r['fresh']['counts'])
    controls={}
    for i,(names,j,t) in enumerate(rows[312:]):
        new=['Quartz','Bay','Summer']
        for before,after in zip(names,new):t=re.sub(r'\b'+before+r'\b',after,t)
        controls[i]=[query(bundle,(new,j,t)),query(bundle,(names,(j+1)%3,rows[312+i][2]))]
    variants={}
    for k,key in enumerate(('renamed','other_focus')):
        variant=[r[k] for r in controls.values()]
        counts=signed(rows,labels,tags,preds[320:632]+variant)['primary']['fresh']['counts']
        variants[key]=dict(counts=counts,changes=sum(r['primary']!=s['primary'] for r,s in zip(preds[632:],variant)))
    assert sha(out)==pinned
    verify()
    result=dict(receipts=receipt,signed=scores,variants=variants,prior_overlap=[duplicate,duplicate2],
                hash=pinned,p95_ms=sorted(elapsed)[math.ceil(.95*len(elapsed))-1],peak_mib=psutil.Process().memory_info().peak_wset/2**20)
    (D/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(variants,result['p95_ms'],result['peak_mib'])
if __name__=='__main__':run()
