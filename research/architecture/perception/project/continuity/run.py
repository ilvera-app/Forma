import tempfile,shutil,subprocess,sys
from memory import *
from anchor import planned
sys.path.insert(0,str(D.parents[2]/'foundation'))
from core import World,Node
assert __debug__ and sha((D/'protocol.md').read_bytes()).upper()==(D/'protocol.sha256').read_text().strip()
source=D.parent/'upstream/examples/tutorial'
base=json.loads((D.parent/'manifest.json').read_text())['base']
assert manifest(source)==base
def call(*args):
    result=subprocess.run([sys.executable,'-B',*args],cwd=root,text=True,capture_output=True)
    if result.returncode:raise RuntimeError((result.stdout+result.stderr)[-1600:])
    return result.stdout.strip()
w=World([Node('source',param='observed'),Node('source',param='observed'),Node('eq',(0,1)),Node('gate',(2,))],{0:'start',1:None})
with tempfile.TemporaryDirectory() as name:
    work=Path(name)
    root=work/'tutorial'
    shutil.copytree(source,root)
    revisions=[]
    for n in range(7):
        assert root.resolve().parent==work.resolve() and root.name=='tutorial'
        changes(root,n)
        rev=revision(root)
        w.commit(w.propose([(0,rev)],'manifest changed'))
        if n:assert not w.current(ticket)
        print(call(D/'memory.py',str(n)),flush=True)
        report=call('-m','pytest','-q','-p','no:cacheprovider')
        assert '24 passed' in report
        print(report.splitlines()[-1],flush=True)
        revisions.append(rev)
        roots=planned(revisions)
        (work/'roots.json').write_text(encode(roots))
        print(call(D/'session.py',str(n),rev,sha((work/'roots.json').read_bytes())),flush=True)
        assert json.loads((work/'roots.json').read_text())==roots
        assert revision(root)==rev
        w.commit(w.propose([(1,rev)],'tests and evidence verified for this revision'))
        ticket=w.ticket(3)
        assert w.current(ticket)
        w=World.load(w.dump())
        assert w.current(ticket)
    for f in ('memory.json','intent.json','posts.db','roots.json'):shutil.copyfile(work/f,D/f)
    (D/'tickets.json').write_text(w.dump())
assert manifest(source)==base
print('original intact')
