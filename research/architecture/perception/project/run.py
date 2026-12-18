from pathlib import Path
from tempfile import TemporaryDirectory
import sys,subprocess,shutil,hashlib,json,difflib,os
from change import edit,migrate_test
sys.path.insert(0,'../../foundation')
from core import World,Node,Reject
assert __debug__
D=Path.cwd()
src=D/'upstream/examples/tutorial'
def manifest(root):
    return {p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file()}
def clone(base):
    t=TemporaryDirectory()
    dest=Path(t.name)/'app'
    shutil.copytree(base,dest)
    return t,dest
def apply(root,base):
    if manifest(root)!=base:return False
    edit(root)
    return True
def diff(root,base):
    out=[]
    for name in base:
        if (src/name).read_bytes()!=(root/name).read_bytes():
            out.extend(difflib.unified_diff((src/name).read_text().splitlines(True),(root/name).read_text().splitlines(True),'a/'+name,'b/'+name))
    (D/'proposed.diff').write_text(''.join(out))
def call(root,*args,log=None):
    res=subprocess.run([sys.executable,'-B',*args],cwd=root,capture_output=True,text=True)
    output=res.stdout+res.stderr
    if log:(D/(log+'.txt')).write_text(output)
    print(log,output.strip().splitlines()[-1] if log else output,flush=True)
    if res.returncode and log!='compatibility':raise RuntimeError(output[-1200:])
    if log=='compatibility':assert res.returncode==1 and '1 failed' in output and 'test_update' in output
assert hashlib.sha256(Path('protocol.md').read_bytes()).hexdigest().upper()==Path('protocol.sha256').read_text().strip()
assert subprocess.check_output(['git','-C','upstream','rev-parse','HEAD'],text=True).strip()=='2c1b30d0503cfb064f1cb252e6614a06915a362a'
assert not subprocess.check_output(['git','-C','upstream','status','--porcelain'])
base=manifest(src)
tests=['-m','pytest','-q','-p','no:cacheprovider']
for phase in ('before','conflict','interrupt','after'):
    t,root=clone(src)
    try:
        if phase=='before':
            call(root,*tests,log='original')
            call(root,D/'exercise.py',phase)
            continue
        if phase=='conflict':
            p=root/'flaskr/blog.py'
            p.write_text(p.read_text()+'\n# concurrent change\n')
            prior=manifest(root)
            assert not apply(root,base) and manifest(root)==prior
            continue
        if phase=='after':
            w=World([Node('source',param='observed'),Node('gate',(0,))],{0:False})
            b=w.fork()
            b.commit(b.propose([(0,True)],'predict that stale submission is blocked'))
            assert b.values[1] and not w.values[1]
            try:b.ticket(1)
            except Reject:pass
            else:raise AssertionError
        assert apply(root,base)
        if phase=='interrupt':raise InterruptedError
        call(root,*tests,log='compatibility')
        migrate_test(root)
        patched=manifest(root)
        diff(root,base)
        call(root,*tests,log='migrated')
        call(root,D/'exercise.py',phase)
        result=json.loads(Path('after.json').read_text())['runs']['82']
        w.commit(w.propose([(0,result['status']==409 and result['before']==result['now'])],'after.json case 82'))
        assert w.current(w.ticket(1))
        Path('manifest.json').write_text(json.dumps(dict(base=base,patched=patched,branch=json.loads(b.dump()),actual=json.loads(w.dump())),indent=1))
    except InterruptedError:
        assert phase=='interrupt'
    finally:
        t.cleanup()
        assert not root.exists() and manifest(src)==base
        print(phase,'copy discarded, original verified',flush=True)
