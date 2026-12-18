"""Working on disposable continuations of the existing ledger and project, always from read-only originals."""
from pathlib import Path
import tempfile,hashlib,sqlite3,json,sys,contextlib,os
R=Path(__file__).resolve().parent
A=R.parents[1]
M=A/'memory'
P=A/'perception/project'
I=A/'intent/conditional'
RAW=R/'raw'
RAW.mkdir(exist_ok=True)
sys.dont_write_bytecode=True
sys.path[:0]=[str(M),str(A/'foundation')]
from store import Memory,Conflict,Missing,encode,digest
from checkpoint import Checkpoints
from core import Node,Thought,World,Reject
def read(p):return json.loads(p.read_bytes())
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,x):
    if p.exists():
        if read(p)!=x:raise Conflict('refusing to change an existing record '+p.name)
    else:
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('x') as out:json.dump(x,out,ensure_ascii=True,allow_nan=False,indent=1,sort_keys=True)
def stamp(obj):return digest(encode(obj))
def ensure(test,why):
    if not test:raise Missing(why)
def lineage_files():
    names=['foundation/core.py','memory/store.py','memory/checkpoint.py','memory/connected.py','memory/connected.sqlite','memory/handoff.json',
           'memory/consequences/app.sqlite','memory/consequences/fixture.py','memory/consequences/README.md',
           'perception/project/field/perception/run.py','perception/project/field/perception/observe.py',
           'perception/project/manifest.json','intent/conditional/checked.sqlite','intent/conditional/checked.json',
           'intent/contract.md','whole/runtime/protocol.md','whole/runtime/ancestry.py']
    return {f:sha(A/f) for f in names}
def check_lineage():
    ensure(read(R/'lineage.json')==lineage_files(),'changed inherited source')
def duplicate(original,copy):
    ensure(not copy.exists(),'target is not empty')
    with contextlib.closing(sqlite3.connect(original.resolve().as_uri()+'?mode=ro',uri=True)) as a:
        with contextlib.closing(sqlite3.connect(copy))as b:a.backup(b)

def check_store(ledger):
    profile=read(I/'checked.json')
    history=read(M/'handoff.json')
    head=profile['head']
    ensure(ledger.head()==head,'unexpected prior state')
    at=head
    phase=ledger.get(head,'intent4/state')
    ensure(phase['version']==profile['steps'] and phase['permission'] is None,'unrecognized version')
    ensure(phase['hard']==[history['supplied_save_goal'],history['goal']],'prior requirement')
    ensure(phase['project_pending']==history['pending'] and phase['project_scope']==history['scope'],'prior scope')
    for _ in range(profile['steps']):at=ledger.parents[at]
    ensure(sha(M/'connected.sqlite')==profile['parent'],'wrong parent database')
    h=history['snapshot']
    ensure(at==h,'missing earlier snapshot')
    # The Chapter 3 state must have survived every prior overlay.
    earlier=ledger.load(h,full=True)
    live=ledger.load(head,full=True)
    ensure(all(live.get(k)==v for k,v in earlier.items()),'superseded inherited field')
    ensure(live==ledger.load(head),'replayed map mismatch')
    source=ledger.get(head,'source-map')
    ensure(stamp(source)==history['source_index'] and len(source)==history['paths'],'untrusted map')
    preview=ledger.inspect(head,'preview')
    ensure(preview==history['preview'] and preview['permission'] is None,'preview result')
    ensure(ledger.inspect(head,'save')==history['save'],'unrelated obligation')
    ensure(ledger.get(head,'question/banner')==history['pending'],'lost question')
    ensure(ledger.get(head,'direction/launch')==history['brief'],'lost direction')
    ensure(ledger.get(head,'recommendation/launch')==history['recommendation'],'lost recommendation')
    ensure(ledger.get(head,'outcome/launch')==history['outcome'] if 'outcome/launch' in live
           else ledger.get(head,'measured/launch')==history['outcome'],'invented outcome')
    for ref in source.values():ledger.bytes(ref)
    return dict(past=head,parent=profile['parent'],prior_events=profile['steps'],project=history['project'],
            scope=history['scope'],goal=history['goal'],hard=phase['hard'],base=h,files=len(source),
            inherited=len(earlier),available=len(live),preview=preview['claim']['identity']['digest'],
            permission=None)

def verify_project(db):
    supplied=read(M/'handoff.json')
    data={s:digest(v) for s,v in db.execute('select name,content from inputs')}
    ensure(len(data)==supplied['paths']and stamp(data)==supplied['source_index'],'wrong project contents')
    ensure(db.execute('select n from generation').fetchone()==(supplied['generation'],),'wrong generation')
    return data

@contextlib.contextmanager
def local():
    check_lineage()
    with tempfile.TemporaryDirectory(prefix='forma-replay-') as name:
        work=Path(name)
        duplicate(I/'checked.sqlite',work/'journal.sqlite')
        duplicate(M/'consequences/app.sqlite',work/'app.sqlite')
        db=sqlite3.connect(work/'app.sqlite')
        ledger=Checkpoints(work/'journal.sqlite')
        try:
            ensure(verify_project(db)==ledger.get(ledger.head(),'source-map'),'source mismatch')
            check_store(ledger)
            yield work,db,ledger
        finally:
            ledger.close()
            db.close()
    check_lineage()

if __name__=='__main__':
    assert __debug__
    save(R/'lineage.json',lineage_files())
    with local() as (_,db,l):
        result=check_store(l)
        save(R/'resume.json',result)
        print(result)
