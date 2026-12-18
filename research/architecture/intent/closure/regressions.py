"""Rerun the existing suites, redirecting their derived files to temporary siblings."""
import shutil,subprocess,tempfile,sys,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent
A=D.parents[1]
def run():
    assert __debug__
    source=A/'memory'
    key=lambda:hashlib.sha256((source/'connected.sqlite').read_bytes()).hexdigest()
    before=key()
    with tempfile.TemporaryDirectory(dir=A,prefix='memory-copy-') as name:
        work=Path(name)
        shutil.copytree(source,work,dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__'))
        p=subprocess.run([sys.executable,'-B','qualify.py'],cwd=work,capture_output=True,text=True)
        (D/'memory-log.txt').write_text(p.stdout+p.stderr,encoding='utf8')
        print(p.stdout[-300:],p.stderr[-900:],flush=True)
        p.check_returncode()
        assert 'Chapter 3 development gates passed.' in p.stdout
        assert json.loads((work/'handoff.json').read_text())==json.loads((source/'handoff.json').read_text())
    with tempfile.TemporaryDirectory(dir=A,prefix='intent-copy-') as name:
        work=Path(name)
        for f in ('trial.py','probe.py','contract.md','protocol.md','frozen.sha256'):
            shutil.copyfile(D.parent/f,work/f)
        subprocess.run([sys.executable,'-B','trial.py'],cwd=work,check=True)
        fresh=json.loads((work/'results.json').read_text())
        old=json.loads((D.parent/'results.json').read_text())
        assert fresh['scores']==old['scores'] and fresh['parent']==old['parent']
        assert json.loads((work/'traces.json').read_text())==json.loads((D.parent/'traces.json').read_text())
    assert key()==before
    (D/'regressions.json').write_text(json.dumps(dict(memory=True,pinned=before,goal_trial=fresh['scores']),indent=2))
if __name__=='__main__':run()
