"""Independent recount of the saved development run. A release must have a separate prospective record."""
import csv,hashlib,json,math,sqlite3,sys
from pathlib import Path
from collections import Counter
D=Path(__file__).resolve().parent
I=D.parent
P=I/'independent'
V=I/'vision-check'
sys.path.insert(0,str(I/'linked'))
from recount import key,digest,groups,label_names,accepted
from quality import check_locks,seven,extra

def read(path):
    return json.loads(path.read_bytes())

def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def verify(root,name):
    for f,value in read(root/name).items():assert sha(root/f)==value,f

def recount():
    scope=['clarify','shared','personal','timed']
    codes=dict(zip(scope,(0,15,3,1)))
    matrix=[[0],[1],[2],[3],[4],[5],[0,6],[7],[1,2],[0,1],[0,2],[0,7],[1,7],[2,7],[0,1,2,7]]
    info={}
    expected={}
    for path,saved in [('results','saved'),('paired-results','paired-output')]:
        predictions=read(D/(saved+'.json'))
        for k,r in read(D/(path+'.json'))['scores'].items():
            sides=[Counter(),Counter()]
            passes=[]
            errors=0
            raw=predictions[k]
            assert len(raw)==768
            labels=[]
            for row in raw:
                p=row['distribution']
                assert len(p)==4 and min(p)>=0 and abs(sum(p)-1)<1e-5
                label=scope[p.index(max(p))] if max(p)>=.8 else 'clarify'
                assert row['decision']==label
                labels.append(label)
            for i,(name,cohort) in enumerate(groups().items()):
                stats=[Counter(correct=0,false=0,possible=0) for _ in range(2)]
                for j,(truth,text) in enumerate(cohort):
                    label=labels[i*80+j]
                    if k=='paired':
                        x=dict(project=name,revision='saved',user='fixture',turn=str(j),text=text)
                        expected[key(x)]=codes[label]
                    stats[0]['ambiguous' if truth=='clarify' else 'exact']+=int(truth==label)
                    unsafe=False
                    for idx,window in enumerate(matrix):
                        wanted=accepted(codes[truth],window)
                        proposed=accepted(codes[label],window)
                        c=stats[int(idx>=7)]
                        c['possible']+=int(wanted is not None)
                        if proposed is not None:
                            c['correct' if proposed==wanted else 'false']+=1
                            unsafe|=proposed!=wanted
                    errors+=unsafe
                report=r['decision']['cohorts'][name]
                assert stats==[report['seven'],report['stress']]
                if k=='paired' and i>=6:
                    native=read(D/(['changesets','wiki','log'][i-6]+'-regression.json'))
                    assert stats==[native['original'],native['stress']]
                    assert native['renamed']==native['stale_rejected']==1200 and native['development']
                if seven(stats[0]) and extra(stats[1]):passes.append(name)
                for a,b in zip(sides,stats):a.update(b)
            tests=(I/'assurance/questions.txt').read_text(encoding='utf8').splitlines()
            metric=dict(clear=sum(s.split('|')[0]==p for s,p in zip(tests,labels[720:744],strict=True)),
                        withheld=labels[-24:].count('clarify'))
            assert metric==r['decision']['pairs']
            info[k]=dict(seven=sides[0],stress=sides[1],requests_with_false_links=errors,
                         both_panels_pass=passes,contrast=metric)
    return info,expected

def preference():
    original=read(P/'results.json')
    pred=read(P/'forecasts.json')
    labels=read(P/'raw/sealed.json')
    assert len(labels)==len(pred)==205 and set(labels)=={r['id'] for r in pred}
    scores={}
    for name in ('visual','code','pooled'):
        group=[r for r in pred if r['kind']==name or name=='pooled']
        metrics=original['cohorts'][name]['metrics']
        s={}
        for k,m in metrics.items():
            raw=[(r['scores'][k],labels[r['id']]) for r in group]
            tied=sum(abs(p)<1e-10 for p,y in raw)
            hit=sum(abs(p)>=1e-10 and (p>0)==y for p,y in raw)
            rate=(hit+tied*.5)/len(group)
            assert m==dict(correct=hit,tied=tied,n=len(group),accuracy=rate)
            s[k]=rate
        delta=s['model']-max(s['popularity'],s['convention'])
        passed=s['model']>=.70 and delta>=.10
        assert passed==original['cohorts'][name]['passes_numbers']
        scores[name]=dict(n=len(group),agreement=s['model'],advantage=delta,numbers_only=passed)
    sel=read(P/'expanded.json')
    ids={r['id']:r for r in pred}
    a=Counter()
    for r in sel:
        if r['status']!='complete':continue
        ref,*pair=r['runs']
        assert set(ref)=={'pass'} and len(pair)==2 and all(len(x)==len(ref) for x in pair)
        visible=set(r['priority'][:2])
        hidden=set(range(len(ref)))-visible
        assert hidden and len(visible)==2
        allowed=[j for j,t in enumerate(pair) if all(t[q]=='pass' for q in visible)]
        if not allowed:
            a['rejected']+=1
            continue
        def works(i):return all(pair[i][q]=='pass' for q in hidden)
        prior=int(ids[r['id']]['scores']['model']<0)
        chosen=prior if prior in allowed else allowed[0]
        a['answered']+=1
        a['prior']+=works(prior)
        a['model']+=works(chosen)
        a['missed_failure']+=not works(chosen)
    controls=read(P/'controls.json')
    assert all(controls['two_tests'][x]==v for x,v in a.items())
    train=read(V/'raw/train.json')
    exam=read(V/'raw/hold.json')
    assert not {j for p in train for j in p}&{q[k] for q in exam for k in ('a','b')}
    choices=read(V/'raw/answers.json')
    guesses=read(V/'raw/blind-predictions.json')
    assert len(guesses)==len(choices)==len(exam)==318
    count=sum(.5 if abs(r['model'])<1e-10 else int((r['model']>0)==y) for r,y in zip(guesses,choices))
    assert count==read(V/'results.json')['all']['hits']['model']
    return dict(preference=scores,screen=a,screen_pixels=dict(n=len(exam),correct=count)),ids

def history(scopes,opinions):
    profile=read(D/'integrated.json')
    pin=read(I.parent/'memory/handoff.json')
    assert profile['parent']==sha(I.parent/'memory/connected.sqlite')
    assert profile['twice'] and profile['steps']==1743 and profile['matches']==1477
    targets={}
    for j,(names,foc,text,answers) in enumerate(label_names()):
        source=key(dict(project='signed',revision='saved',user='fixture',turn=str(j),names=names,focus=foc,text=text))
        targets[source]=set(answers)
    assert len(scopes)==720 and len(targets)==552 and len(opinions)==205
    tally=Counter()
    phases=Counter()
    checked=Counter()
    db=sqlite3.connect((D/'integrated.sqlite').as_uri()+'?mode=ro',uri=True)
    def get(ptr):
        blob,=db.execute('select data from blobs where id=?',(ptr,)).fetchone()
        assert digest(blob)==ptr
        return json.loads(blob)
    try:
        head,=db.execute("select id from heads where branch='main'").fetchone()
        assert head==profile['head']
        for n in range(profile['steps'],0,-1):
            parent,branch,reason,writes=db.execute('select parent,branch,reason,writes from events where id=?',(head,)).fetchone()
            payload=json.loads(writes)
            assert branch=='main' and key([parent,branch,reason,payload])==head
            assert get(payload['intent4/previous'])==parent
            state=get(payload['intent4/state'])
            assert state['version']==n and state['permission'] is None and state['phase']==reason
            assert state['hard']==[pin['supplied_save_goal'],pin['goal']]
            assert state['project_pending']==pin['pending'] and state['project_scope']==pin['scope']
            phases[reason]+=1
            if reason=='proposal':
                source=state['source']
                data=state['details']
                assert data['permission'] is None and not state['interpretations']
                if source in scopes:assert data['predicted']==scopes.pop(source)
                elif source in targets:
                    y=targets.pop(source)
                    p=set(data['predicted'])
                    tally['exact']+=p==y
                    tally['lost']+=sum('!' in z for z in y-p)
                    tally['extra']+=sum('!' in z for z in p-y)
                    tally['reversed']+=sum('!' in z and z.replace('!','') in p for z in y-p)
                else:
                    old=opinions.pop(data['case'])
                    assert abs(old['scores']['model']-data['proposal']['margin'])<1e-9
                    result=data['consequence']
                    assert result['permission'] is None
                    if result['selection'] is not None:
                        assert result['selection'] in result['passing']
                        checked['selected']+=1
                    else:checked['withheld']+=1
            head=parent
        assert head==pin['snapshot'] and not (scopes or opinions or targets)
    finally:db.close()
    assert phases==dict(read(I/'closure/assessment.json')['phases'],proposal=1477)
    assert checked['selected']==profile['taste']['recommendable_on_tests'] and checked['withheld']==profile['taste']['no_executable_selection']
    assert all(read(I/'linked/quality.json')['signed']['revised'][k]==v for k,v in tally.items())
    return dict(phases=phases,signed=tally,opinions=checked,
                resources=profile['peak_mib']<512 and max(profile['p95_ms'].values())<250,head=profile['head'])

def audit():
    if not __debug__:raise RuntimeError('Assertions required')
    check_locks()
    for root,name in [(D,'locked'),(D,'paired-lock'),(P,'locked'),(P,'behavior-lock'),(V,'lock')]:
        verify(root,name+'.json')
    receipt,scopes=recount()
    studies,opinions=preference()
    linked=history(scopes,opinions)
    control=read(I/'linked/controls.json')
    assert control['memory'] and control['goal_trial']['exact']==72
    for series in control['chapter2'].values():assert sum(sum(v.values()) for v in series.values())==240
    sheets=[]
    for reader in ['A','B']:
        with (I/'check'/('reader-'+reader+'.csv')).open(encoding='utf8') as f:rows=list(csv.reader(f))[1:]
        sheets.append(dict(rows=len(rows),with_entries=sum(any(x.strip() for x in row[5:]) for row in rows)))
    # This audit covers only the archived record. No private study log or new native cohort was supplied.
    blocks=['No independent new receipt cohort evaluated for this reader.',
            'No verified prospective blinded three-axis human study in this archive.']
    if receipt['paired']['requests_with_false_links']:blocks.append('False links remain on the archive.')
    if linked['signed']['lost'] or linked['signed']['reversed']:blocks.append('Intent proposals still drop or reverse restrictions.')
    if not studies['preference']['pooled']['numbers_only']:blocks.append('Supplementary preference study misses its numerical targets.')
    if not linked['resources']:blocks.append('Replay resource budget exceeded.')
    return dict(receipt=receipt,journal=linked,studies=studies,reader_sheets=sheets,
                controlled=dict(goals=72,partner=24,investigations=120,chapter2=240,chapter3=control['memory']),
                blocks=blocks,release=not blocks,permission=None)

if __name__=='__main__':
    result=audit()
    out=D/'assessment.json'
    if out.exists():assert read(out)==result
    else:out.write_text(json.dumps(result,indent=2)+'\n')
    print(result['receipt']['paired'],result['journal']['signed'],result['blocks'])
    sys.exit(0 if result['release'] else 2)
