from locked import *
import secrets,os,subprocess,tempfile,shutil,json,time
from collections import Counter
assert __debug__ and live.hashlib.sha256((D/'protocol.md').read_bytes()).hexdigest().upper()==(D/'protocol.sha256').read_text().strip()

def issue(log,rev,op,crash=''):
    nonce,i,t,b=op
    log.execute('insert into issued(token,rev,key,title,body) values(?,?,?,?,?)',(nonce,rev,i,t,b))
    if crash=='pre':os._exit(61)
    log.commit()
    if crash=='post':os._exit(62)

def crash_process(root,mode,op,rev):
    log=live.recorder(root.parent/'ingress.sqlite')
    if mode=='verify':
        db=sqlite3.connect(root.parent/'app.sqlite')
        decide(log,db,root,rev,op[0],interrupt=True)
    else:issue(log,rev,op,mode)
    raise AssertionError

def stop(proc):
    if proc.poll() is None:
        proc.stdin.close()
        proc.wait(timeout=20)

def run(work):
    root=work/'app'
    src=D.parents[1]/'upstream/examples/tutorial'
    shutil.copytree(src,root)
    rev=revision(root)
    assert revision(src)==rev
    writers=[live.start(root),live.start(root)]
    path=work/'app.sqlite'
    db=sqlite3.connect(path,timeout=.05)
    log=live.recorder(work/'ingress.sqlite')
    log.executemany('insert into origin values(?,?,?)',db.execute('select id,title,body from post'))
    log.commit()
    db.execute('create table seals(seq integer primary key,nonce text unique,ident,title,body)')
    db.execute('''create trigger seal before update on post begin
      insert into seals select n+1,request_id(),new.id,new.title,new.body from head;
      end''')
    def op(i,t,b):return [secrets.token_hex(10),i,t,b]
    def crash(mode,request,code):
        p=subprocess.run([sys.executable,'-B',__file__,mode,json.dumps(request),rev],cwd=root)
        assert p.returncode==code
    def send(j,x):
        writers[j].stdin.write(json.dumps(x+['normal'])+'\n')
        writers[j].stdin.flush()
    def done(j):assert writers[j].stdout.readline().strip()=='302'
    def check(x,**kw):return decide(log,db,root,rev,x[0],**kw)
    records=[]
    try:
        a=op(1,'Same','Twin')
        crash('pre',a,61)
        assert not log.execute('select * from issued').fetchall()
        assert check(a).status=='UNCONFIRMED'
        crash('post',a,62)
        assert log.execute('select token from issued').fetchone()[0]==a[0]
        b=op(1,'Same','Twin')
        issue(log,rev,b)
        send(0,b)
        done(0)
        # A was never dispatched. Inject a mislabeled receipt, then correct it in
        # the interval between the old verifier reading it and acquiring its lock.
        db.execute('update ack set nonce=? where seq=1',(a[0],))
        db.commit()
        assert check(a).status=='CONFLICT'
        class Interleave(sqlite3.Connection):
            def execute(self,sql,*params):
                if sql.lower()=='begin immediate':
                    db.execute('update ack set nonce=? where seq=1',(b[0],))
                    db.commit()
                return super().execute(sql,*params)
        stale=sqlite3.connect(path,factory=Interleave)
        try:old=live.decide(log,stale,root,rev,a[0])
        finally:stale.close()
        print('old result for never-dispatched twin',old,flush=True)
        assert old=='VERIFIED'
        # Remove the bad legacy confirmation only in the test fixture.
        assert log.execute('select token from confirmed').fetchone()[0]==a[0]
        log.execute('delete from confirmed')
        log.commit()
        crash('verify',b,63)
        assert not log.execute('select * from confirmed').fetchall()
        assert check(a).status=='UNCONFIRMED' and check(b).status=='VERIFIED'
        print('recorder exits pre/post/confirmation passed; twin refused and committed sibling verified',flush=True)
        counts=Counter()
        for n in range(48):
            same=n%2==0
            i=1+n%6
            j=i if same else i+6
            p=op(i,'Item '+str(n),f'left {n}')
            q=op(j,'Item '+str(n),f'right {n}')
            if n%6==2:q[2:]=p[2:]
            issue(log,rev,p)
            issue(log,rev,q)
            if n<16:
                send(1,q);done(1)
                send(0,p);done(0)
            else:
                # Both processes receive requests while the verifier owns the write lock.
                def contenders():
                    send(0,p);send(1,q)
                    time.sleep(.025)
                sample=check(p,during=contenders)
                assert sample.status=='UNCONFIRMED'
                counts['while_locked']+=1
                done(0);done(1)
            if not n:
                legacy=live.decide(log,db,root,rev,p[0])
                assert legacy=='RECEIPT_CONFLICT'
                print('old on reverse commit order',legacy,flush=True)
            actual=db.execute('select nonce from ack order by seq desc limit 2').fetchall()
            assert {x[0] for x in actual}=={p[0],q[0]}
            last=actual[0][0]
            counts['reversed']+=last==p[0]
            counts['same']+=same
            outcomes=[]
            for x in (p,q):
                answer=check(x)
                assert answer.status=='VERIFIED' and answer.current==(not same or x[0]==last)
                if answer.current:assert read(db)[x[1]]==tuple(x[2:])
                counts['verified']+=1
                counts['superseded']+=not answer.current
                outcomes.append(list(answer))
            records.append(dict(pair=n,writes=[p,q],outcomes=outcomes))
        print('pairs',dict(counts),flush=True)
        other=sqlite3.connect(path,timeout=.02)
        other.execute('begin immediate')
        assert check(p).status=='BUSY'
        other.rollback()
        other.close()
        assert check(p).status=='VERIFIED'
        def probe(label,sql,expect):
            copy=sqlite3.connect(':memory:')
            db.backup(copy)
            copy.executescript(sql)
            decision=decide(log,copy,root,rev,p[0])
            copy.close()
            assert decision.status==expect,(label,decision)
            print(label,expect)
        probe('one missing journal','delete from journal where seq=2','VERIFIED')
        probe('both missing','delete from journal where seq=2;delete from mirror where seq=2','NO_WITNESS')
        probe('last receipt missing','delete from ack where seq=97','CONFLICT')
        probe('seal missing','delete from seals where seq=1','MISSING_SEAL')
        probe('wrong plausible writer','update journal set ident=9 where seq=1','CONFLICT')
        probe('wrong revision',"update mirror set rev='previous' where seq=3",'CONFLICT')
        probe('stale state',"drop trigger log_change;drop trigger attest;drop trigger seal;update post set title='wrong' where id=1",'DIVERGED')
        assert decide(log,db,root,'previous',p[0]).status=='STALE'
        (D/'pairs.json').write_text(json.dumps(records,indent=1))
        assert revision(root)==revision(src)==rev
        print('busy refused and retried; stale revision refused; source intact')
    finally:
        for p in writers:stop(p)
        db.close();log.close()

if __name__=='__main__':
    if len(sys.argv)>1:crash_process(Path.cwd(),sys.argv[1],json.loads(sys.argv[2]),sys.argv[3])
    else:
        with tempfile.TemporaryDirectory() as work:run(Path(work))
