"""Parent acts as independent ingress, child performs actual Flaskr edits."""
import sys,os,tempfile,shutil,json,sqlite3,secrets,subprocess,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'continuity'))
from verify import revision,read,setup,validate,Evidence,encode
from anchor import commitment
assert __debug__ and hashlib.sha256((D/'protocol.md').read_bytes()).hexdigest().upper()==(D/'protocol.sha256').read_text().strip()

def worker(root):
    sys.path.insert(0,str(root))
    from flaskr import create_app
    from flaskr.db import init_db,get_db
    app=create_app(dict(TESTING=True,DATABASE=str(root.parent/'app.sqlite')))
    if not (root.parent/'app.sqlite').exists():
        with app.app_context():
            init_db()
            db=get_db()
            db.execute("insert into user values(1,'writer','-')")
            db.executemany('insert into post(author_id,title,body) values(1,?,?)',[('Same','Twin')]*12)
            setup(db)
            db.executescript("""
            CREATE TABLE ack(seq integer primary key,nonce text unique not null);
            CREATE TRIGGER attest BEFORE UPDATE ON post BEGIN
              INSERT INTO ack SELECT n+1,request_id() FROM head;
              SELECT failpoint();
            END;
            """)
    client=app.test_client()
    with client.session_transaction() as sess:sess['user_id']=1
    @app.before_request
    def link():
        con=get_db()
        con.create_function('request_id',0,lambda:token)
        con.create_function('source_rev',0,lambda:revision(root))
        con.create_function('failpoint',0,lambda:os._exit(41) if mode=='before' else 0)
    print('READY',flush=True)
    for line in sys.stdin:
        token,key,title,body,mode=json.loads(line)
        result=client.post(f'/{key}/update',data=dict(title=title,body=body))
        if mode=='after':os._exit(42)
        print(result.status_code,flush=True)

def start(root):
    p=subprocess.Popen([sys.executable,'-B',__file__,'app'],cwd=root,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    assert p.stdout.readline().strip()=='READY'
    return p
def recorder(path):
    db=sqlite3.connect(path)
    db.execute('pragma synchronous=FULL')
    db.execute('create table if not exists issued(n integer primary key,token unique,rev,key,title,body)')
    db.execute('create table if not exists origin(id integer primary key,title,body)')
    db.execute('create table if not exists confirmed(seq integer primary key, token unique)')
    return db
def decide(log,db,root,rev,token):
    # Child is stopped or waiting on the next line. Only one writer in the fixture.
    if revision(root)!=rev:return 'STALE'
    init={i:(t,b) for i,t,b in log.execute('select * from origin')}
    evidence=Evidence(init)
    witnessed=set()
    order=0
    for j,nonce in db.execute('select * from ack order by seq'):
        rec=log.execute('select n,rev,key,title,body from issued where token=?',(nonce,)).fetchone()
        if not rec or rec[0]<=order or j!=len(evidence)+1:return 'RECEIPT_CONFLICT'
        order=rec[0]
        evidence.append(rec[1:])
        witnessed.add(nonce)
    historical=dict(log.execute('select * from confirmed'))
    active=dict(db.execute('select * from ack'))
    if any(active.get(k)!=v for k,v in historical.items() if k in active):return 'RECEIPT_CONFLICT'
    if len(evidence)!=db.execute('select n from head').fetchone()[0]:return 'MISSING_ACK'
    stat=validate(db,evidence,root,rev,anchor=commitment(init,evidence))
    if stat not in ('VERIFIED','RECOVERED'):return stat
    if any(k not in active for k in historical):return 'MISSING_ACK'
    if token not in witnessed:return 'UNCONFIRMED'
    log.executemany('insert or ignore into confirmed values(?,?)',active.items())
    log.commit()
    return stat

def experiment(work):
    root=work/'app'
    source=D.parent/'upstream/examples/tutorial'
    shutil.copytree(source,root)
    rev=revision(root)
    assert rev==revision(source)
    p=start(root)
    try:
        db=sqlite3.connect(work/'app.sqlite')
        path=work/'ingress.sqlite'
        log=recorder(path)
        log.executemany('insert into origin values(?,?,?)',db.execute('select id,title,body from post'))
        log.commit()
        random=secrets.SystemRandom()
        report=[]
        for step in range(72):
            mode={9:'before',22:'after',45:'before',71:'after'}.get(step,'normal')
            key=random.randrange(1,13)
            title,body=random.choice([('Shared','Text'),('Same','Twin'),('Test & trace',secrets.token_hex(4)),read(db)[key]])
            if step==0:title,body='First','Test'
            if step==10:key,title,body=report[9][2:5]
            token=secrets.token_hex(16)
            log.execute('insert into issued(token,rev,key,title,body) values(?,?,?,?,?)',(token,rev,key,title,body))
            log.commit()
            prior=read(db)
            p.stdin.write(encode([token,key,title,body,mode])+'\n')
            p.stdin.flush()
            response=p.stdout.readline().strip()
            if mode=='normal':assert response=='302'
            else:
                assert not response and p.wait()==(41 if mode=='before' else 42)
                db.close()
                log.close()
                log=recorder(path)
                db=sqlite3.connect(work/'app.sqlite')
                p=start(root)
            verdict=decide(log,db,root,rev,token)
            assert verdict==('UNCONFIRMED' if mode=='before' else 'VERIFIED')
            assert read(db)==(prior if mode=='before' else prior|{key:(title,body)})
            report.append([step,mode,key,title,body,token,verdict])
            if mode!='normal':print(step,mode,verdict,flush=True)
        assert sum(r[-1]=='VERIFIED' for r in report)==70
        print('72 issued, 70 confirmed, 2 unresolved, 4 paired restarts')
        def trial(label,sql,expected):
            other=sqlite3.connect(':memory:')
            db.backup(other)
            other.executescript(sql)
            result=decide(log,other,root,rev,token)
            print(label,result)
            assert result==expected
            other.close()
        trial('last record lost','delete from journal where seq=70','RECOVERED')
        trial('both last records lost','delete from journal where seq=70;delete from mirror where seq=70','NO_WITNESS')
        trial('ack lost','delete from ack where seq=70','MISSING_ACK')
        trial('identical content wrong nonce',f"update ack set nonce='{report[9][5]}' where seq=10",'RECEIPT_CONFLICT')
        trial('unknown id',"update ack set nonce='missing' where seq=2",'RECEIPT_CONFLICT')
        substitute=report[0][2]%12+1
        wrong=f'update journal set ident={substitute} where seq=1;'
        trial('wrong writer once',wrong,'RECOVERED')
        trial('wrong writer twice',wrong+wrong.replace('journal','mirror'),'NO_WITNESS')
        file=root/'flaskr/blog.py'
        old=file.read_bytes()
        file.write_bytes(old+b'\n# independent drift\n')
        trial('source changed','','STALE')
        file.write_bytes(old)
        assert revision(root)==revision(source)==rev
        (D/'live.json').write_text(json.dumps(dict(version=rev,events=report),indent=1))
    finally:
        if 'db' in locals():db.close()
        if 'log' in locals():log.close()
        p.stdin.close()
        p.wait()
if __name__=='__main__':
    if len(sys.argv)>1:worker(Path.cwd())
    else:
        with tempfile.TemporaryDirectory() as tmp:experiment(Path(tmp))
