from verify import *
from pathlib import Path
import base64,tempfile,shutil
D=Path(__file__).resolve().parent
mem=json.loads((D/'memory.json').read_text())
init,ops=json.loads((D/'intent.json').read_text())
evidence=Evidence({int(k):tuple(v) for k,v in init.items()},ops)
assert len(ops)==280
last=mem['revs'][-1]
version=last['revision']
from anchor import planned,commitment
anchor=planned([r['revision'] for r in mem['revs']])[-1]
def restore(folder,rev):
    for rel,h in rev['mapping'].items():
        p=folder/rel
        assert folder.resolve() in p.resolve().parents
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(base64.b64decode(mem['blobs'][h]))
    assert revision(folder)==rev['revision']

def check(root):
    original=sqlite3.connect((D/'posts.db').as_uri()+'?mode=ro',uri=True)
    def dbcopy():
        db=sqlite3.connect(':memory:')
        original.backup(db)
        db.create_function('source_rev',0,lambda:version)
        return db
    def probe(label,expected,sql='',changes=None,proof=evidence,source=version):
        db=dbcopy()
        if sql:db.executescript(sql)
        status=validate(db,proof,root,source,changes,anchor=anchor)
        assert status==expected,(label,status)
        if status=='RECOVERED':
            assert validate(db,proof,root,source,anchor=anchor)=='VERIFIED'
            assert db.execute('select * from journal').fetchall()==original.execute('select * from journal').fetchall()
            assert db.execute('select * from mirror').fetchall()==original.execute('select * from mirror').fetchall()
        db.close()
        print(label,status)
    probe('healthy','VERIFIED')
    probe('last event missing','RECOVERED','delete from journal where seq=280')
    probe('primary erased','RECOVERED','delete from journal')
    probe('interleaved gaps','RECOVERED','delete from journal where seq%2=0; delete from mirror where seq%2=1')
    probe('last missing from both','NO_WITNESS','delete from journal where seq=280;delete from mirror where seq=280')
    probe('tampered head','GAP','update head set n=279')
    probe('old revision','STALE',source=mem['revs'][0]['revision'])
    probe('lost external confirmation','GAP',proof=Evidence(evidence.initial,ops[:-1]))
    probe('extra entry','EXTRA','insert into journal(seq) values(281)')
    probe('stored snapshot changed','DIVERGED',"drop trigger log_change; update post set title='drift' where id=1")
    probe('wrong initial state','ORIGIN',"update origin set title='drift' where id=1")
    state=evidence.initial.copy()
    for seq,(rev,i,t,b) in enumerate(ops,1):
        twin=next((k for k in state if k!=i and state[i]==state[k] and state[i]!=(t,b)),None)
        if twin is not None:break
        state[i]=(t,b)
    assert twin is not None
    print('plausible misbinding event',seq,'actual',i,'substitute',twin)
    wrong=f'update journal set ident={twin} where seq={seq};'
    probe('wrong plausible writer','RECOVERED',wrong)
    probe('two wrong copies','NO_WITNESS',wrong+wrong.replace('journal','mirror'))
    state=read(original)
    a,b=next((a,b) for a in state for b in state if state[a]!=state[b])
    state[a],state[b]=state[b],state[a]
    probe('same visible page with swapped IDs','DISAGREE',changes=state)
    db=dbcopy()
    db.execute("create trigger fail before insert on mirror begin select raise(ABORT,'missing evidence'); end")
    try:db.execute("update post set title='bad' where id=1")
    except sqlite3.IntegrityError:db.rollback()
    else:raise AssertionError
    assert read(db)==read(original) and validate(db,evidence,root,version,anchor=anchor)=='VERIFIED'
    print('mirror failure rolled back row, counter and primary')
    db.close()
    # Source code disagreement and stale environment.
    p=root/'flaskr/posts.py'
    saved=p.read_bytes()
    p.write_bytes(saved+b'\n# changed outside tracker\n')
    probe('unannounced source edit','STALE')
    p.write_bytes(saved)
    # Negative control. Reconstruct a different past ending at the same current state.
    # At step 1 there is a no-op. Relabel as a no-op on another row in all witnesses.
    fake=[list(x) for x in ops]
    rev,i,t,b=ops[0]
    assert evidence.initial[i]==(t,b)
    j=next(k for k in evidence.initial if k!=i)
    t,b=evidence.initial[j]
    fake[0]=[rev,j,t,b]
    db=dbcopy()
    for table in ('journal','mirror'):
        db.execute('update '+table+' set ident=?,ot=?,ob=?,nt=?,nb=? where seq=1',(j,t,b,t,b))
    db.commit()
    status=validate(db,Evidence(evidence.initial,fake),root,version,anchor=anchor)
    assert status=='UNATTESTED'
    print('two journals plus local request history rewritten',status)
    assert validate(db,evidence,root,version,anchor=None)=='UNATTESTED'
    status=validate(db,Evidence(evidence.initial,fake),root,version,anchor=commitment(evidence.initial,fake))
    assert status=='VERIFIED' and read(db)==read(original)
    print('NEGATIVE CONTROL all witnesses rewritten consistently: false historical writer undetectable, current state correct')
    db.close()
    original.close()

with tempfile.TemporaryDirectory() as tmp:
    for i,rev in enumerate(mem['revs']):
        root=Path(tmp)/str(i)
        restore(root,rev)
    print('all seven content snapshots restored on disk')
    check(root)
