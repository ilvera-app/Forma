"""Post-trial compatibility repair. Map the requested function name to the published test import only."""
import re,ast,json
from behavior import workloads,evaluate,Guest,D,sha,files


def adapt(task,source):
    signature=re.match(r'(?:def\s+)?([A-Za-z_]\w*)\s*\(',task['signature'])
    if signature is None:return source
    wanted=signature.group(1)
    available=task['title']
    if wanted==available:return source
    defined={n.name for n in ast.parse(source).body if isinstance(n,ast.FunctionDef)}
    imported={a.name for n in ast.parse(task['test_setup']).body if isinstance(n,ast.ImportFrom)
              and n.module=='code' for a in n.names}
    if wanted in defined or wanted not in imported or available not in defined:return source
    assert available.isidentifier() and wanted.isidentifier()
    return source+'\n'+wanted+' = '+available+'\n'


def run():
    assert files()==json.loads((D/'behavior-lock.json').read_text())
    observed=json.loads((D/'observations.json').read_text())
    guest=Guest()
    repaired=0
    for row,(uid,task,priority,tests,pair) in zip(observed,workloads(),strict=True):
        assert row['id']==uid
        if row['status']!='incomplete' or set(row['runs'][0])!={'pass'}:continue
        aligned=[adapt(task,c) for c in pair]
        if all(a!=b for a,b in zip(aligned,pair,strict=True)):
            repaired+=1
            row['alias']=True
            row['runs'][1:]=[[guest.check(c,task['test_setup'],test) for test in tests] for c in aligned]
            if not any(set(run)-{'pass','fail'} for run in row['runs']):row['status']='complete'
            if repaired%5==0:print(repaired,flush=True)
    records=D/'compatible.json'
    if records.exists():assert observed==json.loads(records.read_text())
    else:records.write_text(json.dumps(observed,indent=1))
    result=dict(original=sha(D/'observations.json'),adapter=sha(D/'adapter.py'),aliased=repaired,**evaluate(observed))
    print(result)
    (D/'compatible-results.json').write_text(json.dumps(result,indent=2))


if __name__=='__main__':run()
