"""Learning and grading separated into distinct invocations."""
from interfaces import *
from machine import Machine,difference
from latent import blind,assisted
from simple import controls
from collections import Counter
import psutil

def method():
    return dict(python=versions(),sources={k:sha(D/k) for k in ('protocol.md','interfaces.py','trial.py','machine.py','latent.py','simple.py')})
def output(name):return RAW/(name+'-student.json')
def evaluated(name):return RAW/(name+'-decisions.json')

def propose(name):
    if name not in DEV:
        from seal import check_method
        check_method()
    path=output(name)
    if path.exists():
        r=load(path)
        require(r['method']==method(),'method changed')
        return r
    ask=membership(name)
    start=time.perf_counter();cpu=time.process_time()
    record,single,pair=blind(ask)
    elapsed=time.perf_counter()-start;activity=time.process_time()-cpu
    t=time.perf_counter();own=time.process_time()
    baselines=controls(single,pair,ask(b''))
    costs=dict(selection_s=elapsed,selection_cpu=activity,controls_cpu=time.process_time()-own,
               compile_controls_s=time.perf_counter()-t,peak_mib=psutil.Process().memory_info().peak_wset/2**20)
    obj=dict(subject=name,method=method(),blind=record,controls={k:v.export()for k,v in baselines.items()},cost=costs)
    put(path,obj)
    print(name,record['status'],len(record['histories']),len(record['experiments']),record['cost']['probes'],
          's',round(elapsed,2),'known_errors',record['observed_disagreements'],flush=True)
    return obj

def assess(name):
    if name not in DEV:
        from seal import check_blind
        check_blind()
    from proof import quotient,stored,judge
    from native import record,verify
    path=evaluated(name)
    m=load(output(name))
    assert m['method']==method()
    q=quotient(name)
    observation=verify(name)
    link=dict(source=sha(record(name)),forecast=sha(output(name)),checker=sha(D/'proof.py'),model=sha(D/'machine.py'))
    if path.exists():
        prior=load(path)
        require(prior['link']==link,'grading path changed')
        return prior
    if q is None:
        obj=dict(grade='withheld',reason=observation['reason'],link=link,subject=name)
        put(path,obj)
        print(name,'no assurance',observation['reason'],flush=True)
        return obj
    ask=membership(name)
    grade={}
    candidates={**m['controls'],'blind':m['blind']['program']}
    for k,data in candidates.items():
        if data is None:grade[k]=dict(exact=False,reason='no proposal')
        else:grade[k]=judge(Machine.parse(data),q,ask)
    teacher={}
    for mode,snapshot in [('revision',m['blind']),('only',None)]:
        if mode=='revision'and grade['blind']['exact']:
            grade[mode]=grade['blind']
            teacher[mode]=dict(same=True,teacher_calls=0,cost=dict(probes=0,bytes=0))
            continue
        t=time.perf_counter();cpu=time.process_time()
        trial=assisted(ask,lambda guess:difference(guess,q),snapshot)
        spent=time.perf_counter()-t
        teacher[mode]=dict(record=trial,cost=trial['cost'],teacher_calls=trial['teacher_calls'],seconds=spent,cpu=time.process_time()-cpu)
        if trial['program']is None:grade[mode]=dict(exact=False,reason='no proposal')
        else:grade[mode]=judge(Machine.parse(trial['program']),q,ask)
        assert not trial['verified']or grade[mode]['exact']
    obj=dict(subject=name,grade=grade,teacher=teacher,proof=sha(stored(name)),link=link,
             peak_mib=psutil.Process().memory_info().peak_wset/2**20,actual=len(q),raw=observation['state_entries'])
    put(path,obj)
    print(name,'states',len(q),{k:p['exact']for k,p in grade.items()},grade['blind'].get('counterexample'),teacher['only']['cost']['probes'],flush=True)
    return obj
if __name__=='__main__':
    assert __debug__ and sys.argv[1]in ('propose','assess')
    act={'propose':propose,'assess':assess}[sys.argv[1]]
    for grp in sys.argv[2:]:
        for name in dict(dev=DEV,test=HELD+LIMIT).get(grp,(grp,)):act(name)
