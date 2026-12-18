"""Connected live run. Invoke with --compact. No execution bridge for unverified input."""
import sys
if '--compact' not in sys.argv:raise SystemExit('use --compact')
from live import prepare,query,samples
from decision import *
from partner import partner
from connected_trial import receipt_records
from signals import trial
from witness import probe
import psutil,math,tempfile
from collections import Counter

def stream(bundle,path,episodes):
    copy_store(M/'connected.sqlite',path)
    j=Journal(path)
    reg=load(D/'regressions.json')
    assert reg['pinned']==digest((M/'connected.sqlite').read_bytes())
    original=deepcopy(j.original)
    j.add('gate','local audit',fingerprint(reg),details=reg)
    prompts=[(None,None,s.split('|',1)[1]) for f in [I/'goals/questions.txt',I/'repair/questions.txt',I/'repair/archive2.txt']
             for s in f.read_text(encoding='utf8').splitlines()]
    language=samples()
    times={}
    for cohort,inputs in [('receipts',prompts),('links',language)]:
        durations=[]
        predictions=[]
        for x in inputs:
            before=time.perf_counter_ns()
            p=query(bundle,x)
            j.add('proposal','reader',fingerprint(x),**p)
            durations.append((time.perf_counter_ns()-before)/1e6)
            predictions.append(p)
        # Compare to the reference process only after predictions.
        assert predictions==load(D/(cohort+'-live.json'))
        times[cohort]=durations
        j.restart()
    j.rollback_probe()
    cases=partner(j)
    j.add('gate','local audit','D',details=dict(status='pending human evidence',scores=None))
    timings=[]
    c=Counter(correct=0,unresolved=0,wrong=0)
    for x in episodes:
        start=time.perf_counter_ns()
        truth=x['truth']
        table=x['table']
        g,trace,status=probe(table,lambda k,i:(str(i),table[truth][k]),complete=True,max_errors=1)
        j.add('probe','controlled experiment',fingerprint(x),
              signals=dict(curiosity=True,doubt=False,satisfaction=True),
              details=dict(source='synthetic witnesses',case=x['index'],hypothesis=g,checks=trace,status=status))
        timings.append((time.perf_counter_ns()-start)/1e6)
        c['unresolved' if g is None else 'correct' if g==truth else 'wrong']+=1
    times['probes']=timings
    assert c['wrong']==0 and c['correct']>0
    j.restart()
    assert j.state['project_pending']==original['project_pending']
    assert read(j.db,j.pin['snapshot'])==j.pin
    previous=j.current
    for head in reversed(j.history):
        assert head==previous
        s=j.db.get(head,'intent4/state')
        assert s['hard']==original['hard'] and s['permission'] is None
        assert s['project_brief']==original['project_brief'] and s['project_scope']==original['project_scope']
        previous=j.db.get(head,'intent4/previous')
    assert previous==original['revision']
    j.db.close()
    return dict(commits=j.history,partner=cases,signals=c,head=j.current),times

def main():
    before=digest((M/'connected.sqlite').read_bytes())
    bundle=prepare()
    _,episodes=trial()
    assert episodes==load(D/'signals.json')
    with tempfile.TemporaryDirectory() as td:
        path=Path(td)/'trial'
        first,t=stream(bundle,path,episodes)
        print('first history',len(first['commits']),flush=True)
        second,t2=stream(bundle,Path(td)/'replay',episodes)
        assert encode(first)==encode(second)
        copy_store(path,D/'integrated.sqlite')
    assert digest((M/'connected.sqlite').read_bytes())==before
    peak=psutil.Process().memory_info().peak_wset/2**20
    costs={k:sorted(t[k]+t2[k])[math.ceil(.95*(len(t[k])+len(t2[k])))-1] for k in t}
    result=dict(records=len(first['commits']),equivalent=True,head=first['head'],
                retained=first['signals'],p95_ms=costs,peak_mib=peak,
                measured_budget=max(costs.values())<250 and peak<512,
                missing=['live taste model','blinded judgments','independent interpretation pass'])
    print(result)
    (D/'integrated.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':main()
