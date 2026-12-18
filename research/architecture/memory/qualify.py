"""Reproduce the Chapter 3 development gates on Windows. Replaces derived reports."""
from pathlib import Path
import subprocess,sys,json
from ownership import check_plan

D=Path(__file__).resolve().parent
FIELD=D.parent/'perception/project/field/env/Scripts/python.exe'
def run(script,report=None,interpreter=sys.executable):
    path=D/script
    print(script,flush=True)
    result=subprocess.run([interpreter,'-B',path.name],cwd=path.parent,stdout=subprocess.PIPE,text=True,check=True)
    if report:(path.parent/report).write_text(result.stdout)
    print(result.stdout.strip().splitlines()[-1],flush=True)
    return result.stdout

if __name__=='__main__':
    check_plan()
    run('review.py','regression0.txt')
    run('ownership.py','ownership.txt')
    assert 'claim state comparisons 150' in run('scale/stress.py','../regression1.txt')
    run('consequences/stress.py','regression2.txt',FIELD)
    assert '120 page results and 72 group outcomes exact' in run('consequences/audit.py','regression3.txt',FIELD)
    assert 'gate True' in run('recall/audit.py','regression4.txt')
    run('connected.py')
    run('combined_cost.py')
    assert all(r['passed'] for r in json.loads((D/'combined_cost.json').read_text()))
    print('Chapter 3 development gates passed.')
