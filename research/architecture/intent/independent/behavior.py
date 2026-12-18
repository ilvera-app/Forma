"""Evidence from published test cases. The benchmark labels are read after recording outcomes."""
from inputs import D,RAW,sha
from isolate import Guest,unsupported
from collections import Counter
import csv,gzip,json,ast,hashlib,math,sys
from partition import fingerprint

def files():
    return {f:sha(D/f) for f in ('behavior.md','behavior.py','isolate.py','checks_data.py','locked.json',
             'forecasts.json','raw/lbpp.csv','raw/human-preference-alignment.jsonl.gz','raw/runtime/python.wasm')}


def workloads():
    published={r['task_id']:r for r in csv.DictReader((RAW/'lbpp.csv').open(encoding='utf8'))}
    for line in gzip.open(RAW/'human-preference-alignment.jsonl.gz'):
        row=json.loads(line)
        if not row['task_id'].startswith('lbpp/'):continue
        task=published[row['task_id']]
        assert task['instruction'].strip() in row['instruction']
        cases=ast.literal_eval(task['test_list'])
        assert all(isinstance(s,str) and 'assert ' in s for s in cases)
        order=sorted(range(len(cases)),key=lambda i:(len(list(ast.walk(ast.parse(cases[i])))),i))
        priority=[]
        while order:
            priority.append(order.pop(0))
            if order:priority.append(order.pop())
        yield fingerprint(['program',row['task_id']]),task,priority,cases,row['choices']


def measure():
    guest=Guest()
    records=[]
    for i,(ident,task,priority,tests,pair) in enumerate(workloads()):
        setup=task['test_setup']
        programs=[task['completion']]+pair
        missing=sorted({key for s in programs+[setup]+tests for key in unsupported(s)})
        result=dict(id=ident,task=task['task_id'],missing=missing,priority=priority)
        if missing:
            result['status']='unsupported'
        else:
            outcomes=[[guest.check(p,setup,t) for t in tests] for p in programs]
            result['runs']=outcomes
            if any(s in ('unsupported','limit') for codes in outcomes for s in codes):
                result['status']='incomplete'
            elif set(outcomes[0])!={'pass'}:
                result['status']='invalid_reference'
            else:result['status']='complete'
        records.append(result)
        if i%10==0:print('checked',i,flush=True)
    assert len(records)==67
    return records


def evaluate(records):
    labels=json.loads((RAW/'sealed.json').read_text())
    scores={r['id']:r['scores'] for r in json.loads((D/'forecasts.json').read_text())}
    counts=Counter(r['status'] for r in records)
    eligibility=Counter()
    passrates=Counter()
    probe=Counter()
    selection=Counter()
    for r in records:
        if r['status']!='complete':continue
        ok=[set(t)=={'pass'} for t in r['runs'][1:]]
        names=('neither','one','both')
        eligibility[names[sum(ok)]]+=1
        key=r['id']
        chosen={k:0 if scores[key][k]>0 else 1 for k in ('model','length')}
        chosen['human']=1-labels[key]
        for k,j in chosen.items():
            passrates[k]+=int(ok[j])
            if sum(ok)==1:selection[k]+=int(ok[j])
        for ts in r['runs'][1:]:
            bad=ts.count('fail')
            if not bad:continue
            probe['failing_candidates']+=1
            probe['ordered']+=int('fail' in ts[:2])
            probe['priority']+=int(any(ts[j]=='fail' for j in r['priority'][:2]))
            probe['random_expected']+=1-math.comb(len(ts)-bad,2)/math.comb(len(ts),2)
    return dict(coverage=counts,passed_in_pair=eligibility,first_pick_passed=passrates,
                sole_passing_candidate_selected=selection,first_two_cases=probe,
                known_tests_only=True,release=False)


if __name__=='__main__':
    assert __debug__
    lock=D/'behavior-lock.json'
    target=D/'observations.json'
    if '--pin' in sys.argv:
        with lock.open('x') as out:json.dump(files(),out,indent=2)
    else:
        assert files()==json.loads(lock.read_text())
        if '--audit' not in sys.argv:
            observed=measure()
            assert files()==json.loads(lock.read_text())
            if target.exists():assert observed==json.loads(target.read_text())
            else:
                with target.open('x') as out:json.dump(observed,out,indent=1)
        scores=evaluate(json.loads(target.read_text()))
        print(json.dumps(scores))
        report=D/'behavior-results.json'
        if report.exists():assert scores==json.loads(report.read_text())
        else:
            with report.open('x') as out:json.dump(scores,out,indent=2)
