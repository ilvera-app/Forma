import run
from run import *
def outside(db):
    for label,code in [
        ('ambient setting',b"import os\nAPPLICATION_ROOT=os.getenv('FORMA_OUTSIDE_SCOPE','/default')"),
        ('outside path',b"import os\nwith open(os.environ['FORMA_TEST_PREFIX']) as f: APPLICATION_ROOT=f.read()")]:
        with tempfile.TemporaryDirectory() as temp,patch.dict(os.environ):
            path=Path(temp)/'external'
            path.write_text('/one')
            os.environ['FORMA_OUTSIDE_SCOPE']='/one'
            setup(db,'plain')
            write(db,CONFIG,code)
            write(db,'@FORMA_TEST_PREFIX',str(path).encode())
            db.commit()
            plan=render(db,'/',True)
            os.environ['FORMA_OUTSIDE_SCOPE']='/two'
            path.write_text('/two')
            decision,why=publish(db,plan)
            actual=render(db,'/',False)
            assert plan['body']!=actual['body']
            print(label,decision,why,flush=True)
            if '--check' in sys.argv:assert decision=='unknown'
if __name__=='__main__':
    sys.dont_write_bytecode=True
    with tempfile.TemporaryDirectory() as t:
        run.DBPATH=str(Path(t)/'app.sqlite')
        db=sqlite3.connect(run.DBPATH)
        try:outside(db)
        finally:db.close()

