"""Audit the recorded trial. Exit 2 for a genuine blocked release, 1 for an invalid audit."""
import sys,json,sqlite3
from pathlib import Path
from recount import D,I,fetch,audit,digest,key


def check_locks():
    def sha(p):return digest(p.read_bytes())
    original=fetch('pinned.json')
    for f,h in original['hashes'].items():
        assert sha(I/f)==h,f
    for lock in ('cross-pinned.json','log-pinned.json'):
        for name,value in fetch(lock).items():
            if name in ('first','prior'):
                path=D/('pinned.json' if name=='first' else 'cross-pinned.json')
            elif name=='django':
                path=I.parent/'perception/transfer/env/Lib/site-packages/django/contrib/admin/models.py'
            elif name.startswith('trac/'):
                path=D/'tracvendor'/name
            else:
                path=D/name
            assert sha(path)==value,name
    for run,pin in [('native','pinned'),('cross','cross-pinned'),('log','log-pinned')]:
        result=fetch(f'{run}-results.json')
        assert result['pin']==sha(D/(pin+'.json'))
        assert result['predictions']==sha(D/(run+'-predictions.json'))
        assert fetch(f'{run}-predictions.json')['pin']==result['pin']
    assert sha(I.parent/'memory/connected.sqlite')==fetch('controls.json')['pinned']==fetch('integration.json')['parent']


def seven(data):
    return data['exact']>=54 and data['ambiguous']==20 and data['correct']>=108 and data['possible']==120 and data['false']==0


def extra(data):
    return data['correct']>=162 and data['possible']==180 and data['false']==0


def check_restored(panel):
    profile=fetch('inquiries.json')
    assert profile['parent']==fetch('controls.json')['pinned']
    assert profile['matches']==profile['live_twice']==len(panel)
    remaining={key(c):(c,r) for c,e,r in panel}
    assert len(remaining)==len(panel)
    db=sqlite3.connect((D/'inquiries.sqlite').as_uri()+'?mode=ro',uri=True)
    try:
        head=profile['head']
        for _ in panel:
            parent,reason,writes=db.execute('SELECT parent,reason,writes FROM events WHERE id=?',(head,)).fetchone()
            assert reason=='proposal'
            blob=json.loads(writes)['intent4/state']
            value,=db.execute('SELECT data FROM blobs WHERE id=?',(blob,)).fetchone()
            assert digest(value)==blob
            state=json.loads(value)
            scope,row=remaining.pop(state['source'])
            assert not state['interpretations'] and state['permission'] is None
            assert state['details']['context']==scope and state['details']['inquiry']==row
            head=parent
        # The event chain links to the handoff revision. The independent
        # file digest in profile['parent'] covers the whole source database.
        assert head==fetch('../../memory/handoff.json')['snapshot'] and not remaining
    finally:
        db.close()
    assert profile['peak_mib']<512 and max(profile['p95_ms'].values())<250


def run():
    if not __debug__:raise RuntimeError('Assertions required')
    check_locks()
    metrics,rows=audit()
    assert metrics==fetch('recount.json')
    native={}
    for name,file in [('Mercurial','native'),('Trac','cross'),('Django','log')]:
        record=fetch(file+'-results.json')
        models=record.get('receipt',record.get('receipts'))
        selected=models[record['primary']]
        s=selected['seven']
        t=selected['stress']
        assert seven(s)==selected['meets_numbers']
        native[name]=dict(candidate=record['primary'],seven=s,stress=t,original_pass=seven(s),stress_pass=extra(t))
        if name=='Mercurial':
            # Recount its original policy and outcomes directly using stored native data.
            p=fetch('native-predictions.json')
            target=[line.split('|')[0] for line in (D/'changesets.txt').read_text().splitlines()]
            assert len(target)==80
            ref=record['reference']
            perfect=ref[next(iter(p['windows'][0]))]
            for first,last,grades in ((0,7,s),(7,15,t)):
                counts=dict(possible=0,correct=0,false=0)
                for k,truth in enumerate(target):
                    for j in range(first,last):
                        allowed=[]
                        for entry in p['windows'][j]:
                            differences={key for key,v in perfect.items() if ref[entry][key]!=v}
                            free={'shared':{'person','instant'},'personal':{'instant'},'timed':set()}
                            if truth in free and differences<=free[truth]:allowed.append(entry)
                        answer=p['answers']['paired'][k][j]
                        counts['possible']+=int(len(allowed)==1)
                        if answer is not None:counts['correct' if allowed==[answer] else 'false']+=1
                assert all(grades[k]==v for k,v in counts.items())
    combined=fetch('integration.json')
    controls=fetch('controls.json')
    assert combined['equivalent'] and combined['matches']==1192
    assert combined['partner']==24 and combined['investigations']==120
    assert controls['memory'] and controls['goal_trial']['exact']==72
    assert all(sum(sum(group.values()) for group in cases.values())==240 for cases in controls['chapter2'].values())
    sign=metrics['signed']['revised']
    assert all(sign[field]==sum(g['candidate'][field] for g in combined['signed'].values())
               for field in ('exact','lost','extra','reversed'))
    observed=fetch('challenge.json')
    assert observed['signed']['wrong_revised']==len(rows)-sign['exact']
    assert observed['signed']['missing_full_target']==sum(
        set(r['target']) not in [set(x) for x in r['interpretations']] for r in rows)
    panel=fetch('questions.json')
    assert len(panel)==1272 and all(r['permission'] is None and r['confirmed']==[] for c,e,r in panel)
    check_restored(panel)
    enough=combined['peak_mib']<512 and max(combined['p95_ms'].values())<250
    review=fetch('overlap.json')['signed']['trac']
    # The archive has no blinded cohort or independently reviewed requests.
    # This recount cannot create or authenticate new human evidence.
    assessment=dict(native=native,signed=metrics['signed'],overlap=review,resources_met= enough,
                    archived_decisions=combined['matches'],steps=combined['steps'],
                    independent_taste_choices=0,release=False,permission=None,
                    blocks=['Independent review and blinded taste evidence are absent.',
                            'No qualified taste learner participates in the connected run.'])
    if not native['Django']['original_pass'] or not native['Django']['stress_pass']:
        assessment['blocks'].append('The last locked transfer fails the false-link or coverage requirements.')
    if sign['lost'] or sign['reversed']:
        assessment['blocks'].append('The revised reader still drops or reverses restrictions.')
    if not enough:
        assessment['blocks'].append('The available components exceed the resource limits.')
    return assessment


if __name__=='__main__':
    verdict=run()
    print('Audit complete. Release blocked.')
    for reason in verdict['blocks']:print(reason)
    report=D/'quality.json'
    if report.exists():assert fetch(report)==verdict
    else:report.write_text(json.dumps(verdict,indent=2)+'\n')
    sys.exit(2)
