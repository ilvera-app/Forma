"""Run the unchanged first-build scenario in disposable stores, then inject faults."""
from bench import *
import first
from store import Conflict,Missing
from contextlib import contextmanager

def child(path,mode,action):
    first.Memory=lambda p,create=False:connect(p,mode,create)
    if action=='boot':first.boot(path)
    elif action=='interrupt':first.interrupt(path)
    elif action=='resume':first.resume(path)

def stress():
    ref=Memory(D.parent/'memory.sqlite')
    expected=ref.head()
    expected_branch=ref.head('imagination')
    count=0
    for mode in modes:
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'trial.db'
            for action in ('boot','interrupt','resume'):
                q=subprocess.run([sys.executable,'-B',__file__,str(path),mode,action],capture_output=True,text=True)
                if q.returncode!=(47 if action=='interrupt' else 0):raise RuntimeError(q.stdout+q.stderr)
            m=connect(path,mode,False)
            assert m.head()==expected and m.head('imagination')==expected_branch
            steps=list(m.events(expected))
            for h in [x[0] for x in steps]+[expected_branch]:
                m.cache.clear()
                assert m.load(h)==ref.load(h,full=True)
                if 'claim/save' in m.load(h):
                    m.cache.clear()
                    assert m.inspect(h,'save')==ref.inspect(h,'save')
                    count+=1
            q15=next(x[0] for x in steps if x[2]=='audit 15')
            q17=next(x[0] for x in steps if x[2]=='audit 17')
            assert m.inspect(q15,'save')['conditions']['requester']=='unknown'
            assert m.inspect(q17,'save')['eligible']
            assert not m.inspect(expected_branch,'save')['eligible']
            assert m.get(expected,'direction/launch')=='cinematic full-bleed photography' and m.get(expected,'forma/style') is None
            try:m.commit(q17,'stale approval',{'outcome':True})
            except Conflict:pass
            else:raise AssertionError
            # Deliberately erase every derived checkpoint. No event or artifact is removed.
            if mode!='original':
                with m.db:m.db.execute('delete from snapshots')
                m.cache.clear()
                assert m.inspect(q15,'save')['conditions']['requester']=='unknown' and m.repairs==0
                assert m.load(q17)==ref.load(q17,full=True) and m.repairs==1
                with m.db:m.db.execute("update snapshots set content=x'00'")
                m.cache.clear()
                assert m.load(q17)==ref.load(q17,full=True) and m.repairs==2
                assert len(m.cache)<=2
            # Self-consistent preference reset cannot silently remove an obligation.
            try:m.commit(expected,'erase actor',{'claim/save':{'requires':[]}})
            except Conflict:pass
            else:raise AssertionError
            k=m.get(q17,'reader')['hash']
            with m.db:m.db.execute('delete from blobs where id=?',(k,))
            m.cache.clear()
            assert not m.inspect(q17,'save')['eligible']
            assert m.inspect(q17,'save')['conditions']['requester']=='unavailable'
            assert 'requester' in m.get(q17,'claim/save')['requires']
            with m.db:m.db.execute("update events set reason='altered' where id=?",(q15,))
            m.close()
            try:connect(path,mode,False)
            except Missing:pass
            else:raise AssertionError
            print(mode,'37 exact states plus branch, crash, source loss, stale writer, log tamper passed',
                  'and 2 repairs' if mode!='original' else '',flush=True)
    ref.close()
    print('claim state comparisons',count)
if __name__=='__main__':
    if len(sys.argv)>1:child(Path(sys.argv[1]),*sys.argv[2:])
    else:stress()
