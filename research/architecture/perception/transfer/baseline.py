from harness import *
import subprocess
# Recreate just the old driver's expected directory layout in a disposable root.
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)/'architecture'
    route=root/'perception/audit'
    proj=root/'perception/project'
    route.mkdir(parents=True)
    proj.mkdir()
    for f in ['protocol.md','protocol.sha256','route.py']:shutil.copyfile(D.parent/'audit'/f,route/f)
    shutil.copyfile(D.parent/'project/change.py',proj/'change.py')
    (root/'foundation').mkdir()
    shutil.copyfile(D.parents[1]/'foundation/core.py',root/'foundation/core.py')
    shutil.copytree(S,proj/'upstream')
    run=subprocess.run([sys.executable,'-B',str(route/'route.py')],capture_output=True,text=True)
    assert run.returncode and 'assert rev==' in run.stderr
    print('Unchanged driver stopped at the Flask revision pin before any operation. No match and no edit.')
    print(run.stderr.splitlines()[-2:])
