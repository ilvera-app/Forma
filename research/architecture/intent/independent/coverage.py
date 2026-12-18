"""Retry only incomplete tasks with more guest fuel or one unambiguous spelling change."""
from behavior import D,workloads,evaluate,Guest,files,sha
from adapter import adapt
from isolate import w
from unittest.mock import patch
import json,re,ast,sys


def interface(task,candidate):
    out=adapt(task,candidate)
    if out!=candidate:return out
    imported={a.name for n in ast.parse(task['test_setup']).body if isinstance(n,ast.ImportFrom)
              and n.module=='code' for a in n.names}
    declared={n.name for n in ast.parse(candidate).body if isinstance(n,ast.FunctionDef)}
    normalize=lambda s:s.casefold().replace('_','')
    for wanted in sorted(imported-declared):
        found=[n for n in declared if normalize(n)==normalize(wanted)]
        if len(found)==1:out+='\n'+wanted+' = '+found[0]+'\n'
    return out


def run():
    assert files()==json.loads((D/'behavior-lock.json').read_text())
    observed=json.loads((D/'compatible.json').read_text())
    baseline=sha(D/'compatible.json')
    guest=Guest()
    original_limit=w.Store.set_fuel
    def higher(store,value):
        assert value==1500000000
        return original_limit(store,value*4)
    for row,(uid,task,priority,tests,pair) in zip(observed,workloads(),strict=True):
        assert row['id']==uid
        if row['status']!='incomplete':continue
        aligned=[task['completion']]+[interface(task,c) for c in pair]
        row['aligned']=[a!=b for a,b in zip(aligned[1:],pair,strict=True)]
        with patch.object(w.Store,'set_fuel',higher):
            obs=[[guest.check(c,task['test_setup'],test) for test in tests] for c in aligned]
        row['runs']=obs
        if not any(set(run)-{'pass','fail'} for run in obs):
            row['status']='complete' if set(obs[0])=={'pass'} else 'invalid_reference'
        print(row['task'],row['status'],flush=True)
    records=D/'expanded.json'
    if records.exists():assert observed==json.loads(records.read_text())
    else:records.write_text(json.dumps(observed,indent=1))
    result=dict(original=baseline,adapter=sha(D/'coverage.py'),**evaluate(observed))
    print(result)
    (D/'expanded-results.json').write_text(json.dumps(result,indent=2))


if __name__=='__main__':run()
