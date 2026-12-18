from history import *
import shutil
def restore(db,root,n):
    tree=json.loads(db.execute('select tree from revisions where n=?',(n,)).fetchone()[0])
    for rel,(mode,h) in tree.items():
        p=root/rel
        assert root.resolve() in p.resolve().parents and mode in ('100644','100755')
        data=db.execute('select data from objects where h=?',(h,)).fetchone()[0]
        assert oid(data)==h
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(data)
    assert tree==full(revisions()[n])
    return tree
def main():
    db=sqlite3.connect((D/'archive.sqlite').as_uri()+'?mode=ro',uri=True)
    with tempfile.TemporaryDirectory() as tmp:
        for n in (0,49,99):
            root=Path(tmp)/str(n)
            original=restore(db,root,n)
            print('restored',n,len(original),flush=True)
        env=dict(os.environ,PYTHONPATH=str(root/'src'),PYTHONDONTWRITEBYTECODE='1',PYTEST_DISABLE_PLUGIN_AUTOLOAD='1')
        check=subprocess.check_output([sys.executable,'-c','import flask;print(flask.__file__)'],cwd=root,env=env,text=True)
        assert Path(check.strip()).is_relative_to(root)
        q=subprocess.run([sys.executable,'-m','pytest','-q','-p','no:cacheprovider','--tb=short'],cwd=root,env=env,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        (D/'framework-tests.txt').write_text(q.stdout,encoding='utf8')
        print(q.stdout[-850:])
        assert all(oid((root/p).read_bytes())==h for p,(mode,h) in original.items())
        assert q.returncode==0
    db.close()
if __name__=='__main__':main()
