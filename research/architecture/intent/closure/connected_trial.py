"""One replayable development history, fail closed for promotion."""
from decision import *
from partner import partner
from signals import trial
import tempfile,psutil,math
from collections import Counter

R=I/'repair'
def receipt_records(j):
    guesses=load(R/'predictions2.json')['four_votes']
    assert len(guesses)==240
    groups={}
    for i,(name,path) in enumerate([('git',I/'goals/questions.txt'),('publication',R/'questions.txt'),('archive',R/'archive2.txt')]):
        inputs=[s.split('|',1) for s in path.read_text(encoding='utf8').splitlines()]
        windows=dict(personal={0,2},timed={0},shared={0,1,2},clarify=set())
        c=Counter(exact=0,ambiguous=0,possible=0,correct=0,false=0)
        for (target,text),reading in zip(inputs,guesses[80*i:80*i+80],strict=True):
            j.add('proposal','reader',fingerprint([name,text]),interpretations=[reading],
                  questions=['Which owner and time should count?'] if reading=='clarify' else [],
                  details=dict(cohort=name,utterance=text,proof_status='unverified',permission=None))
            c['ambiguous' if target=='clarify' else 'exact']+=int(target==reading)
            c['correct']+=len(windows[target]&windows[reading])
            c['possible']+=len(windows[target])
            c['false']+=len(windows[reading]-windows[target])
        assert c==load(R/'round2-scope.json')['four_votes '+name]['counts']
        groups[name]=dict(c)
    predictions=load(R/'bindings-out.json')['factor']
    estimates=load(R/'link_predictions.json')
    assert predictions==[row['fallback'] for row in estimates[:252]]
    for i,row in enumerate(estimates[:252]):
        j.add('proposal','reader',fingerprint(row),interpretations=row['fallback'],questions=['Confirm unresolved scope before commitment'],
              details=dict(source='repair/link_predictions.json',record=i,raw=row))
    return groups

def run(path,signal_report,episodes):
    copy_store(M/'connected.sqlite',path)
    j=Journal(path)
    reg=load(D/'regressions.json')
    assert reg['pinned']==digest((M/'connected.sqlite').read_bytes())
    j.add('gate','local audit',fingerprint(reg),details=reg)
    groups=receipt_records(j)
    j.restart()
    j.rollback_probe()
    cases=partner(j)
    j.add('gate','local audit','D',details={'status':'no independent judgments','model':None})
    for row in episodes:
        j.add('probe','controlled experiment',fingerprint(row),signals=signal_report['keep'],
              details=dict(case=row['index'],outcomes=row['outcomes'],fixture='signals.json'))
    j.restart()
    version=j.current
    for head in reversed(j.history):
        assert version==head
        s=j.db.get(head,'intent4/state')
        assert s['hard']==j.original['hard'] and s['project_pending']==j.pin['pending'] and s['permission'] is None
        version=j.db.get(head,'intent4/previous')
    assert version==j.pin['snapshot']
    assert read(j.db,version)==j.pin
    assert len(j.state['outcomes'])==24
    j.db.close()
    return dict(history=j.history,partner=cases,receipts=groups,preview=j.original,tail=j.current),j.times

def main():
    assert __debug__
    for line in (D/'frozen.txt').read_text().splitlines():
        expected,name=line.split()
        assert digest((D/name).read_bytes())==expected,name
    report,episodes=trial()
    with tempfile.TemporaryDirectory() as tmp:
        first,times=run(Path(tmp)/'first',report,episodes)
        repeat,more=run(Path(tmp)/'second',report,episodes)
        assert encode(first)==encode(repeat)
        copy_store(Path(tmp)/'first',D/'decisions.sqlite')
    times+=more
    p95=sorted(times)[math.ceil(len(times)*.95)-1]
    memory=psutil.Process().memory_info().peak_wset/2**20
    # Blocked evidence cannot be upgraded by fast replay.
    gates=dict(A='scoped pass',B='failed transfer',C='controlled pass',D='missing human evidence',
               E='controlled ablations',F='incomplete')
    export=dict(schema=1,release=False,permission=None,blocked=['B','D','F'],gates=gates,
                project=first['preview'],history_head=first['tail'],status='research preview only')
    summary=dict(gates=gates,replayed=len(first['history']),identical=True,receipts=first['receipts'],
                 controlled_cases=len(first['partner']),signals=report,p95_checkpoint_ms=p95,
                 peak_process_mib=memory,within_replay_budget=p95<250 and memory<512)
    for name,value in [('results',summary),('history',first),('signals',episodes),('blocked-preview',export)]:
        (D/(name+'.json')).write_text(json.dumps(value,indent=2)+'\n')
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
