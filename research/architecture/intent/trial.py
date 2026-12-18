"""Development test. Frozen fixtures, simulated feedback, no live approvals."""
from pathlib import Path
from collections import Counter
import json,sys,time,tempfile,statistics
from probe import infer,scan
D=Path(__file__).resolve().parent
M=D.parent/'memory'
sys.path.insert(0,str(M))
from connected import read,Checkpoints,copy_store
from store import digest,encode

def run():
    assert __debug__
    assert [digest((D/n).read_bytes()).upper() for n in ('contract.md','protocol.md')]==(D/'frozen.sha256').read_text().split()
    parent=json.loads((M/'handoff.json').read_text())
    cases=json.loads((D.parent/'perception/transfer/selection/runs.json').read_text())
    rows={}
    score=Counter()
    times=[]
    for i,case in enumerate(cases):
        slots=case['positions']
        seen=set(case['policies']['adaptive']['picks'])
        for name,target in [('personal',slots),('shared',slots[1:]),('timed',slots+[case['logged']])]:
            key=f'intent/{i}/{name}'
            truth=set(target)
            def judge(group):return truth.isdisjoint(group)
            start=time.perf_counter_ns()
            result=infer(64,judge,56)
            times.append((time.perf_counter_ns()-start)/1000)
            n=len(result['questions'])
            predicted=set(result['required'])
            missing=predicted-seen
            exact=predicted==truth and not result['unknown']
            early=infer(64,judge,4)
            silent=infer(64,lambda g:None,56)
            assert truth<=set(early['unknown']+early['required'])
            assert early['unknown'] and len(silent['unknown'])==64
            assert not silent['required'] and n<=56
            if exact:assert missing==truth-seen
            if case['regime']=='missing' and name=='personal':
                score['missing_actor']+=int(slots[0] in missing)
            score['exact']+=int(exact)
            score['selector']+=int(seen==truth)
            score['full_scan']+=int(set(scan(64,judge,64))==truth)
            score['equal_scan_hits']+=int(set(scan(64,judge,n))==truth)
            score['calls']+=n
            score['unresolved']+=int(bool(missing or result['unknown']))
            rows[key]=dict(parent=parent['snapshot'],origin='simulated sensitivity test',
                goal=name,layout=i,observed=sorted(seen),unlinked=sorted(missing),
                permission=None,verified=False,limited_unknown=early['unknown'],**result)
    assert len(rows)==72
    # A jointly necessary pair spans the split. Another necessary field masks it.
    def hidden(g):return 2 not in g and not {5,45}.issubset(g)
    outside=infer(64,hidden,56)
    score['outside_missed_pair']=int(not {5,45}<=set(outside['required']+outside['unknown']))
    rows['intent/counterexample']=dict(pair=[5,45],alone=2,result=outside,
        singleton=[hidden([5]),hidden([45])],joint=hidden([5,45]),permission=None)
    with tempfile.TemporaryDirectory() as work:
        path=Path(work)/'trial'
        copy_store(M/'connected.sqlite',path)
        m=Checkpoints(path)
        assert read(m,m.head())==parent
        h=m.commit(parent['snapshot'],'simulated goal contrasts',rows)
        m.close()
        m=Checkpoints(path)
        assert m.head()==h and all(m.get(h,k)==v for k,v in rows.items())
        assert read(m,parent['snapshot'])==parent
        assert read(m,h)['save']==parent['save'] and read(m,h)['permission'] is None
        m.close()
        copy_store(path,D/'intent.sqlite')
    result=dict(scores=dict(score),mean_questions=score['calls']/72,search_us_median=statistics.median(times),
                search_us_max=max(times),snapshot=h,parent=parent['snapshot'],max_calls=max(len(r['questions']) for r in rows.values() if 'questions' in r))
    (D/'results.json').write_text(json.dumps(result,indent=2))
    (D/'traces.json').write_bytes(encode(rows))
    print(result)
    assert score['exact']>=max(65,score['selector']+12) and score['missing_actor']==6 and score['calls']<72*64
if __name__=='__main__':run()
