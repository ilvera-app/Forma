from gate import *
import os,sys,subprocess,tempfile,shutil,json,hashlib,concurrent.futures,threading
from pathlib import Path
D=Path(__file__).resolve().parent
assert __debug__ and hashlib.sha256((D/'protocol.md').read_bytes()).hexdigest().upper()==(D/'protocol.sha256').read_text().strip()
def child():
    db=sqlite3.connect(sys.argv[1])
    mode=sys.argv[2]
    verdict=apply(db,json.loads(sys.argv[3]),stop=lambda:os._exit(41) if mode=='during' else 0)
    assert verdict=='saved'
    os._exit(42)
def run(work):
    source=D.parents[1]/'upstream/examples/tutorial'
    root=work/'app'
    shutil.copytree(source,root)
    sys.path.insert(0,str(root))
    from flaskr import create_app
    from flaskr.db import get_db,init_db
    from flask import request,g
    path=work/'state.sqlite'
    app=create_app(dict(TESTING=True,DATABASE=str(path)))
    with app.app_context():
        init_db()
        db=get_db()
        db.execute("insert into user values(1,'writer','-'),(2,'peer','-')")
        db.executemany("insert into post(author_id,title,body) values(1,'Draft',?)",[('base',)]*5)
        db.commit()
    db=sqlite3.connect(path)
    other=sqlite3.connect(path,timeout=.05)
    def value(i=1):return db.execute('select body from post where id=?',(i,)).fetchone()[0]
    def plan(i,b,deps=()):return prepare(db,i,'Draft',b,deps,basis=observe(db,i,deps))
    client=app.test_client()
    with client.session_transaction() as sess:sess['user_id']=1
    def submit(p):return client.post(f'/{p[1]}/update',data={'title':p[2],'body':p[3]},headers={'X-Plan':p[0]}).status_code
    try:
        for strategy in ['check once','last separate read']:
            old=value()
            if strategy=='last separate read':assert value()==old
            with other:other.execute("update post set body=? where id=1",('peer '+strategy,))
            assert submit(('unused',1,'Draft','mine '+strategy))==302 and value()=='mine '+strategy
            print(strategy,'overwrote peer')
        setup(db)
        # Use a new application instance for the guarded route.
        app=create_app(dict(TESTING=True,DATABASE=str(path)))
        @app.before_request
        def activate():bind(get_db(),request.headers.get('X-Plan'),g.user['id'])
        @app.errorhandler(sqlite3.IntegrityError)
        def review(err):
            if str(err)!='review required':raise err
            return 'Review conflicting edit',409
        client=app.test_client()
        with client.session_transaction() as sess:sess['user_id']=1
        old=observe(db,1)
        a=plan(1,'stale draft')
        b=plan(1,'peer')
        assert submit(b)==302 and submit(a)==409 and value()=='peer'
        assert db.execute('select body from plan where token=?',(a[0],)).fetchone()[0]=='stale draft'
        assert receipt(db,a[0]) is None
        try:prepare(db,1,'Draft','stale draft',basis=old)
        except ValueError as e:assert str(e)=='obsolete basis'
        else:raise AssertionError
        assert submit(a)==409
        assert submit(plan(1,'reviewed merge'))==302
        print('HTTP conflict 409, both drafts retained, stale planning snapshot refused, fresh edit accepted')
        def global_count():return db.execute('select sum(v) from version').fetchone()[0]
        base=global_count()
        a=plan(1,'independent')
        assert apply(other,plan(2,'unrelated'))=='saved'
        assert global_count()!=base and apply(db,a)=='saved'
        print('global version would reject unrelated change, scoped guard allowed edit')
        a=plan(1,'dependent',(2,))
        assert apply(other,plan(2,'revised dependency'))=='saved'
        assert apply(db,a)=='review' and value()=='independent'
        a=plan(1,'after return')
        prev=value()
        for body in ['transient',prev]:assert apply(other,plan(1,body))=='saved'
        assert value()==prev and apply(db,a)=='review'
        for p in [(a[0],2,'Draft','after return')]:assert apply(db,p)=='review'
        a=plan(1,'bound')
        assert apply(db,(a[0],1,'Draft','changed'))=='review'
        assert apply(db,(a[0],2,'Draft','bound'))=='review'
        assert apply(db,a,who=2)=='review'
        assert apply(db,a)=='saved' and apply(db,a)=='review'
        assert receipt(db,a[0])[2]==1
        with db:db.execute('update epoch set n=n+1')
        stale=plan(1,'old epoch')
        with db:db.execute('update epoch set n=n+1')
        assert apply(db,stale)=='review'
        gone=plan(5,'other')
        with other:
            other.execute('delete from post where id=5')
            other.execute("insert into post(id,author_id,title,body) values(5,1,'Draft','base')")
        assert apply(db,gone)=='review'
        print('dependency, change-back, owner, payload, target, replay, epoch and ID reuse passed')
        p=plan(1,'retry')
        db.execute('begin immediate')
        assert apply(other,p)=='busy'
        db.rollback()
        assert apply(other,p)=='saved'
        assert receipt(db,a[0])[2]==0
        for mode,code in [('during',41),('after',42)]:
            p=plan(1,mode)
            state=value()
            cp=subprocess.run([sys.executable,'-B',__file__,str(path),mode,json.dumps(p)])
            assert cp.returncode==code
            if mode=='during':
                assert value()==state and receipt(db,p[0]) is None
            else:
                assert value()==mode and receipt(db,p[0])[2]==1 and apply(db,p)=='review'
        print('busy retry, interruption during write and lost reply passed')
        # Deliberately omit row 3 to demonstrate the assumption, then collect it on read.
        implicit=plan(1,'derived from '+value(3))
        assert apply(other,plan(3,'new input'))=='saved'
        assert apply(db,implicit)=='saved' and value()!='derived from '+value(3)
        print('LIMIT untracked input allowed an obsolete derivation')
        def derive(get):
            return 'derived from '+get(3)[1]
        tracked=plan_from_reads(db,1,'Draft',derive)
        assert apply(other,plan(3,'another input'))=='saved'
        assert apply(db,tracked)=='review' and receipt(db,tracked[0]) is None
        fresh=plan_from_reads(db,1,'Draft',derive)
        assert apply(db,fresh)=='saved' and value()=='derived from '+value(3)
        print('automatically captured point read prevented stale derivation; revised plan saved')
        def compete(barrier,p):
            conn=sqlite3.connect(path,timeout=8)
            try:
                barrier.wait(timeout=8)
                return apply(conn,p)
            finally:conn.close()
        history=[]
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            for n in range(100):
                j=1 if n<50 else 2
                pair=[plan(1,f'left {n}'),plan(j,f'right {n}')]
                barrier=threading.Barrier(2)
                jobs=[pool.submit(compete,barrier,p) for p in pair]
                statuses=[job.result() for job in jobs]
                assert sorted(statuses)==(['review','saved'] if j==1 else ['saved','saved'])
                for p,v in zip(pair,statuses):
                    assert (receipt(db,p[0]) is not None)==(v=='saved')
                    if v=='saved':assert value(p[1])==p[3]
                history.append((pair,statuses))
        (D/'races.json').write_text(json.dumps(history,indent=1))
        print('50 same-target pairs, 50 winners, 50 withheld; 50 independent pairs, 100 saved')
        print('left winners in contested cases',sum(s[0]=='saved' for _,s in history[:50]))
    finally:
        db.close()
        other.close()
if __name__=='__main__':
    if len(sys.argv)>1:child()
    else:
        with tempfile.TemporaryDirectory() as t:run(Path(t))
