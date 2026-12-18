from pathlib import Path
import sys,tempfile,os,subprocess,hashlib,json,shutil,concurrent.futures
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]))
from change import edit,migrate_test
assert __debug__ and hashlib.sha256((D/'protocol.md').read_bytes()).hexdigest().upper()==(D/'protocol.sha256').read_text().strip()
tip='2c1b30d0503cfb064f1cb252e6614a06915a362a'
ref='refs/heads/trial'
stamp='refs/forma/generation'
def git(*args,data=None,allow=False):
    p=subprocess.run(['git','--git-dir='+str(bare),*args],input=data,capture_output=True,env=env)
    if allow:return p.returncode==0
    if p.returncode:raise RuntimeError(p.stderr)
    return p.stdout.decode().strip()
def commit(msg):
    tree=git('write-tree')
    return git('commit-tree',tree,'-p',tip,'-m',msg)
def add(path,contents):
    blob=git('hash-object','-w','--stdin',data=contents)
    git('update-index','--add','--cacheinfo','100644',blob,path)
def publish(base,generation,target):
    # Update the protected refs together. A new generation survives a move back to base.
    fresh=git('commit-tree',git('rev-parse',target+'^{tree}'),'-p',generation,'-m','generation '+target)
    msg=f'start\nupdate {ref} {target} {base}\nupdate {stamp} {fresh} {generation}\nprepare\ncommit\n'
    return git('update-ref','--stdin',data=msg.encode(),allow=True)
def rev(name):return git('rev-parse',name)
def trial():
    assert rev('HEAD')==tip
    git('read-tree',tip)
    folder=work/'candidate'
    prefix='examples/tutorial/'
    shutil.copytree(D.parents[1]/'upstream/examples/tutorial',folder)
    for p in folder.rglob('*'):
        if p.is_file():assert git('hash-object','--stdin',data=p.read_bytes())==rev(tip+':'+prefix+p.relative_to(folder).as_posix())
    edit(folder)
    migrate_test(folder)
    for p in folder.rglob('*'):
        if p.is_file():add(prefix+p.relative_to(folder).as_posix(),p.read_bytes())
    proposed=commit('Require revision and receipt on post edits')
    test=subprocess.run([sys.executable,'-B','-m','pytest','-p','no:cacheprovider','-q'],cwd=folder,text=True,capture_output=True)
    assert test.returncode==0 and '24 passed' in test.stdout,test.stdout
    for p in folder.rglob('*'):
        if p.is_file():assert git('hash-object','--stdin',data=p.read_bytes())==rev(proposed+':'+prefix+p.relative_to(folder).as_posix())
    paths=git('diff','--name-only',tip,proposed).splitlines()
    assert len(paths)==4,paths
    print('candidate',paths,test.stdout.splitlines()[-1],flush=True)
    git('read-tree',tip)
    rel='flaskr/blog.py'
    content=(D.parents[1]/'upstream/examples/tutorial'/rel).read_bytes()
    add(prefix+rel,content+b'\n# peer documentation change\n')
    peer=commit('Competing change to same file')
    assert peer!=proposed
    git('update-ref',ref,tip)
    git('update-ref',stamp,tip)
    # Intentionally unsafe control, only in the disposable bare repository.
    assert rev(ref)==tip
    git('update-ref',ref,peer,tip)
    git('update-ref',ref,proposed)
    assert rev(ref)==proposed and not git('merge-base','--is-ancestor',peer,ref,allow=True)
    print('unconditional control displaced peer')
    git('update-ref',ref,tip)
    approved=(tip,tip,proposed)
    def apply(candidate):
        return candidate==approved and publish(*candidate)
    assert not apply((tip,tip,peer)) and rev(ref)==tip
    assert publish(tip,tip,peer)
    assert not apply(approved) and rev(ref)==peer
    assert publish(peer,rev(stamp),tip)
    assert rev(ref)==tip and not apply(approved)
    print('changed payload and stale parent rejected; managed move away and back rejected')
    # Control: an outside writer can move away and back bypassing the generation.
    prior=rev(stamp)
    git('update-ref',ref,peer,tip)
    git('update-ref',ref,tip,peer)
    assert publish(tip,prior,proposed)
    print('LIMIT external move away and back invisible to managed generation')
    assert publish(proposed,rev(stamp),tip)
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        for _ in range(10):
            gen=rev(stamp)
            tasks=[pool.submit(publish,tip,gen,x) for x in (peer,proposed)]
            wins=[t.result() for t in tasks]
            assert sum(wins)==1
            winner=(peer,proposed)[wins.index(True)]
            assert rev(ref)==winner and not publish(tip,gen,proposed)
            assert publish(winner,rev(stamp),tip)
    print('10 paired publications, 10 single winners, 10 conditional restorations')
    assert rev(ref)==tip
with tempfile.TemporaryDirectory() as tmp:
    work=Path(tmp)
    bare=work/'project.git'
    env=dict(os.environ,GIT_INDEX_FILE=str(work/'scratch.idx'),GIT_AUTHOR_NAME='Test',GIT_COMMITTER_NAME='Test',GIT_AUTHOR_EMAIL='test@example.invalid',GIT_COMMITTER_EMAIL='test@example.invalid')
    subprocess.run(['git','clone','--bare','--no-hardlinks','-q',str(D.parent/'history.git'),str(bare)],check=True)
    trial()
