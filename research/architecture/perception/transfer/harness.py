from pathlib import Path
import os,sys,tempfile,shutil,hashlib,json,random
D=Path(__file__).resolve().parent
S=D/'upstream'
def sha(data):return hashlib.sha256(data).hexdigest()
def stamp(x):return sha(json.dumps(x,sort_keys=True).encode())
def manifest(root):return {p.relative_to(root).as_posix():sha(p.read_bytes()) for p in root.rglob('*') if p.is_file() and '.git' not in p.parts}
def boot(root,db):
    sys.path[:0]=[str(root),str(root/'tests')]
    from test_project import settings as opts
    from django.conf import settings
    opts.DATABASES={'default':{'ENGINE':'django.db.backends.sqlite3','NAME':str(db)}}
    settings.configure(**{k:getattr(opts,k) for k in dir(opts) if k.isupper()})
    import django
    django.setup()
    import reversion
    assert Path(reversion.__file__).resolve().is_relative_to(root)
def checks():
    with tempfile.TemporaryDirectory() as td:
        app=Path(td)/'app'
        shutil.copytree(S,app,ignore=shutil.ignore_patterns('.git'))
        boot(app,Path(td)/'native.db')
        from django.test.runner import DiscoverRunner
        labels=['test_app.tests.test_api.'+x for x in ('SaveTest','SetCommentTest','SetUserTest','CreateRevisionTest','CreateRevisionAtomicTest')]
        labels+=['test_app.tests.test_models.'+x for x in ('GetForObjectReferenceTest','FieldDictTest')]
        assert DiscoverRunner(verbosity=1,interactive=False).run_tests(labels)==0
if __name__=='__main__':checks()
