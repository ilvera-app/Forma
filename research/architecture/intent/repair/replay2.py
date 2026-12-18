"""Replay actual untrusted predictions through a copy of the Chapter 3 checkpoint."""
import json,sys,tempfile
from pathlib import Path
D=Path(__file__).resolve().parent
M=D.parents[1]/'memory'
sys.path.insert(0,str(M))
from connected import read,Checkpoints,copy_store
from store import Conflict,encode,digest

def reconcile(confirmed,proposals):
    # The input is a set of independently confirmed prohibitions plus unverified suggestions.
    if any('!' not in x for x in confirmed):raise ValueError('invalid prohibition')
    proposed=set().union(*(set(x) for x in proposals))
    possible={x for x in proposed if '!' in x}
    constraints=possible|set(confirmed)
    blocked={e.replace('!','') for e in constraints}&proposed
    return dict(confirmed=sorted(confirmed),possible=sorted(possible-set(confirmed)),
                blocked=sorted(blocked),suggest=sorted(proposed-possible-blocked),enabled=False,
                permission=None,review=True)

def main():
    before=digest((M/'connected.sqlite').read_bytes())
    handoff=json.loads((M/'handoff.json').read_text())
    votes=json.loads((D/'bindings-out.json').read_text())
    scope=json.loads((D/'predictions2.json').read_text())
    raw=[(D.parent/'relations'/f).read_text() for f in ('trial.txt','transfer.txt','mask.txt')]
    messages=[line.split('|')[-1] for s in raw for line in s.splitlines()]
    messages.extend(q for row in json.loads((D.parent/'check/situations.json').read_text()) for q in row[2:4])
    messages.extend(line.split('|')[-1] for f in ['challenge.txt','clauses2.txt'] for line in (D/f).read_text().splitlines())
    assert len(messages)==len(votes['factor'])==252
    receipt_texts=[line.split('|')[-1] for f in [D.parent/'goals/questions.txt',D/'questions.txt',D/'archive2.txt'] for line in f.read_text(encoding='utf8').splitlines()]
    assert len(receipt_texts)==len(scope['mean'])==240
    rows={}
    for i,(text,x,y) in enumerate(zip(messages,votes['factor'],votes['previous'],strict=True)):
        rows['trial/intent/'+str(i)]=dict(source=text,candidates=[x,y],state=reconcile([], [x,y]))
    for i,text in enumerate(receipt_texts):
        rows['trial/question/'+str(i)]=dict(source=text,readings=[scope[k][i] for k in scope],permission=None,enabled=False)
    # Construct synthetic confirmation controls independently from the evaluation labels.
    checks=0
    for i in range(252):
        entry=rows['trial/intent/'+str(i)]
        for suggestion in entry['state']['suggest']:
            veto=suggestion[0]+'!'+suggestion[1:]
            replay=reconcile([veto],entry['candidates'])
            assert suggestion not in replay['suggest'] and suggestion in replay['blocked']
            assert veto in replay['confirmed'] and not replay['enabled']
            checks+=1
    assert checks
    with tempfile.TemporaryDirectory() as work:
        db=Path(work)/'local.db'
        copy_store(M/'connected.sqlite',db)
        m=Checkpoints(db)
        base=m.head()
        assert read(m,base)==handoff
        h=m.commit(base,'unverified round two proposals',rows)
        m.fork('simulation',h)
        key='trial/intent/0'
        sim=m.commit(h,'simulated human restriction',{key:dict(rows[key],state=reconcile(['0!test'],rows[key]['candidates']))},branch='simulation')
        assert m.head()==h and m.get(h,key)==rows[key]
        try:m.commit(base,'stale simulated decision',{key:rows[key]})
        except Conflict:pass
        else:raise AssertionError('stale update accepted')
        try:m.commit(h,'stale restriction override',{key:rows[key]},branch='simulation')
        except Conflict:pass
        else:raise AssertionError('stale override accepted')
        m.close()
        m=Checkpoints(db)
        assert m.head()==h and m.head('simulation')==sim
        assert '0!test' in m.get(sim,key)['state']['confirmed']
        state=reconcile(m.get(sim,key)['state']['confirmed'],[['0test','1design']])
        assert state['blocked']==['0test'] and state['suggest']==['1design']
        changed=m.commit(sim,'simulated conflicting proposal after restart',
                         {key:dict(source='simulated',state=state)},branch='simulation')
        m.close()
        m=Checkpoints(db)
        assert m.head('simulation')==changed and m.get(changed,key)['state']==state
        assert all(m.get(h,k)==v for k,v in rows.items())
        assert read(m,base)==handoff
        m.close()
        copy_store(db,D/'advisory2.sqlite')
    assert digest((M/'connected.sqlite').read_bytes())==before
    out=dict(base=base,head=h,simulation=changed,restored=len(rows),synthetic_conflicts=checks,permission=None,enabled=False)
    (D/'replay2.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)
if __name__=='__main__':main()
