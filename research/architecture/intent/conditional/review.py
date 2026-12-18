"""Replay both research audits, including the expanded journal. A blocked verdict exits with code 2."""
from assessment import *

def journal():
    config=read(D/'evidence-lock.json')
    for f,h in config['files'].items():assert sha(D/f)==h
    pins=config['entries']
    profile=read(D/'checked.json')
    prev=read(D/'integrated.json')
    assert profile['parent']==prev['parent'] and profile['twice']
    assert profile['steps']==2403 and profile['matches']==2137
    prior=read(P/'transfer-predictions.json')['records']
    lookup={r['id']:r['scores']['model'] for r in prior+read(P/'forecasts.json')}
    correct=read(P/'raw/transfer-y.json')
    observed=read(P/'challenge-records.json')
    verified=read(P/'challenge-index.json')
    expected={}
    for o,r in zip(observed,prior,strict=True):
        uid=r['id']
        assert o['id']==uid and verified[uid]==digest(json.dumps(o,sort_keys=True,allow_nan=False).encode())
        if o['panel']=='base':assert o['outcomes']==r['outcomes'] and o['status']==r['status']
        if o['status']=='compared':expected[uid]=o['outcomes']
    for r in read(P/'expanded.json'):
        if r['status']=='complete':expected[r['id']]=['fail' if 'fail' in t else 'pass' for t in r['runs'][1:]]
    assert set(expected)==set(pins)
    parent=read(I.parent/'memory/handoff.json')
    counts=Counter()
    phases=Counter()
    surfaces=Counter()
    def data(db,b):
        blob,=db.execute('select data from blobs where id=?',(b,)).fetchone()
        assert digest(blob)==b
        return json.loads(blob)
    def connect(name):return sqlite3.connect((D/name).as_uri()+'?mode=ro',uri=True)
    old=connect('integrated.sqlite')
    try:
        frozen={}
        for w, in old.execute("select writes from events where reason='proposal'"):
            state=data(old,json.loads(w)['intent4/state'])
            if 'inquiry' in state['details']:frozen[state['source']]=state['details']
        assert len(frozen)==1272
    finally:old.close()
    db=connect('checked.sqlite')
    try:
        head=profile['head']
        assert (head,)==db.execute("select id from heads where branch='main'").fetchone()
        for v in range(profile['steps'],0,-1):
            before,branch,phase,encoded=db.execute('select parent,branch,reason,writes from events where id=?',(head,)).fetchone()
            payload=json.loads(encoded)
            assert branch=='main' and key([before,branch,phase,payload])==head
            assert data(db,payload['intent4/previous'])==before
            state=data(db,payload['intent4/state'])
            assert state['version']==v and state['permission'] is None and state['phase']==phase
            assert state['hard']==[parent['supplied_save_goal'],parent['goal']]
            assert state['project_pending']==parent['pending'] and state['project_scope']==parent['scope']
            phases[phase]+=1
            if phase=='proposal':
                assert not state['interpretations']
                r=state['details']
                assert r['permission'] is None
                if 'inquiry' in r:
                    assert frozen.pop(state['source'])==r
                else:
                    uid=r['case']
                    assert abs(lookup.pop(uid)-r['proposal']['margin'])<1e-8
                    assert r['source']==pins.get(uid)
                    action=r['consequence']
                    assert action['permission'] is None and not action['proof_of_general_correctness']
                    pair=expected.get(uid)
                    passing=[j for j,s in enumerate(pair or []) if s=='pass']
                    assert action['passing']==passing
                    if pair is None:status='unobserved'
                    else:status=['both refuted','one survives these checks','no distinction'][len(passing)]
                    assert action['verdict']==status
                    assert action['selection']==(passing[0] if len(passing)==1 else None)
                    counts[status]+=1
                    if action['selection'] is not None:
                        if uid in correct:
                            counts['correctness_selected']+=1
                            counts['correctness_wrong']+=action['selection']!=correct[uid]
                        else:counts['lbpp_selected']+=1
            head=before
        assert head==parent['snapshot'] and not (lookup or frozen)
        assert phases==dict(read(I/'closure/assessment.json')['phases'],proposal=2137)
        assert counts==profile['opinions'] and profile['corruptions_rejected']==len(pins)*6
    finally:db.close()
    return dict(steps=profile['steps'],head=profile['head'],phases=phases,advisory=counts,
                retained_obligations=True,permissions=0,resources=profile['peak_mib']<512 and max(profile['p95_ms'].values())<250)

def review():
    if not __debug__:raise RuntimeError('Assertions required')
    result=audit()
    assert result==read(D/'assessment.json')
    verify(P,'transfer-lock.json')
    result['second_replay']=journal()
    if not result['second_replay']['resources']:result['blocks'].append('Expanded replay exceeds resource budget.')
    observed=read(P/'challenge-results.json')
    summary=observed['correctness']['all']
    assert summary['selected']+summary['withheld']==660
    assert summary['selected']==result['second_replay']['advisory']['correctness_selected']
    assert summary['wrong']==result['second_replay']['advisory']['correctness_wrong']
    assert summary['correct']+summary['wrong']==summary['selected']
    result['supplementary_correctness']=summary
    result['unseen_examples_after_two_tests']=observed['lbpp']['priority']['weighted']
    result['release']=not result['blocks']
    return result

if __name__=='__main__':
    verdict=review()
    out=D/'review.json'
    if out.exists():assert read(out)==verdict
    else:out.write_text(json.dumps(verdict,indent=2)+'\n')
    print(verdict['second_replay'])
    for item in verdict['blocks']:print(item)
    sys.exit(0 if verdict['release'] else 2)
