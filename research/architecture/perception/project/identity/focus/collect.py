from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from fixture import *
from tracker import *
assert hashlib.sha256((here/'protocol.md').read_bytes()).hexdigest().upper()==(here/'protocol.sha256').read_text().strip()
rng.seed(13122026)
r=random.Random(13122026)
prior=Counter()
def focus(t,b,nt,nb):
    return int(request_detail(prior,(t,b),(t,b)!=(nt,nb)))

@app.before_request
def bind():
    db=get_db()
    db.create_function('focus',4,focus)

def start(items):
    global prior
    reset(items)
    with app.app_context():
        db=get_db()
        db.executescript("""
        DROP TABLE IF EXISTS events;
        CREATE TABLE events(seq INTEGER PRIMARY KEY, kind TEXT, token INTEGER);
        CREATE TRIGGER observe_write AFTER UPDATE ON post BEGIN
          INSERT INTO events(kind,token) VALUES ('update', CASE WHEN focus(old.title,old.body,new.title,new.body) THEN new.id END);
        END;
        CREATE TRIGGER observe_add AFTER INSERT ON post BEGIN
          INSERT INTO events(kind,token) VALUES ('insert', new.id);
        END;
        CREATE TRIGGER observe_remove AFTER DELETE ON post BEGIN
          INSERT INTO events(kind,token) VALUES ('delete', old.id);
        END;
        """)
    page,ids=view()
    prior=Counter(page)
    return dict(zip(ids,page))

def capture():
    global prior
    page,ids=view()
    with app.app_context():
        seq,op,key=get_db().execute('select * from events order by seq desc limit 1').fetchone()
    prior=Counter(page)
    return seq,op,page,key,dict(zip(ids,page))

def collect(alphabet):
    def field(i,j,t):return str(r.randrange(alphabet)) if alphabet else f'v{i}-{j}-{t}'
    initial=start([(field(i,0,0),field(i,1,0)) for i in range(12)])
    data=[]
    truth=initial
    tracker=Tracker(initial)
    for t in range(1,41):
        i=r.randint(1,12)
        old=truth[i]
        new=list(old)
        for j in r.choice([(0,),(1,),(0,1)]):new[j]=field(i,j,t)
        early=max(prior.values())>1
        post(i,new)
        seq,op,page,key,truth=capture()
        tracker.observe(seq,op,page,key)
        assert seq==t and all(tracker.state[k]=={v} for k,v in truth.items())
        data.append((seq,op,page,key,truth,i,early))
    return initial,data

def stress():
    initial=start([('X','1'),('X','1'),('Y','1')])
    with app.app_context():
        db=get_db()
        db.create_function('focus',4,focus)
        db.execute("update post set body='2' where id=1")
        assert db.execute('select token from events').fetchone()[0]==1
        db.rollback()
        assert db.execute('select count(*) from events').fetchone()[0]==0
    post(1,('X','2'))
    seq,op,page,key,actual=capture()
    assert key==1
    missed=Tracker(initial)
    missed.observe(seq,op,page,None)
    assert sum(len(v)>1 for v in missed.state.values())==2
    wrong=Tracker(initial)
    wrong.observe(seq,op,page,2)
    assert sum(v!={actual[k]} for k,v in wrong.state.items())==2
    valid=Tracker(initial)
    valid.observe(seq,op,page,key)
    assert writer.post('/1/delete').status_code==302
    deleted=capture()
    valid.observe(*deleted[:4])
    post(0,('X','2'))
    added=capture()
    valid.observe(*added[:4])
    assert Counter(added[2])==Counter(page) and 1 not in valid.state and 4 in valid.state
    gap=Tracker(actual,1)
    gap.observe(*added[:4])
    assert gap.state is None
    # An independent whole snapshot restores current state only.
    with app.app_context():
        rows={i:(t,b) for i,t,b in get_db().execute('select id,title,body from post')}
    fresh=Tracker(rows,added[0])
    assert fresh.state==valid.state
    def record(t):
        return None if t.state is None else tuple((k,tuple(sorted(v))) for k,v in sorted(t.state.items()))
    w=World([Node('source',param='model'),Node('tuple',(0,))],{0:record(missed)})
    w.commit(w.propose([(0,record(gap))],'sequence gap'))
    w.commit(w.propose([(0,record(fresh))],'verified current snapshot'))
    assert World.load(w.dump(),until=1).values[0] is None and World.load(w.dump()).values==w.values
    try:World([Node('source',param='model'),Node('gate',(0,))],{0:True})
    except Reject:pass
    else:raise AssertionError
    (here/'stress.json').write_text(json.dumps(dict(split=[seq,op,page,key,actual],deleted=deleted,added=added,history=json.loads(w.dump())),indent=1))
    print('rollback passed, dropped token 2 unresolved, plausible wrong token 2 wrong, replacement tracked, gap withheld, refresh and model replay passed')

if __name__=='__main__':
    then=time.perf_counter()
    try:
        records=[]
        for a in (0,8,4,2):
            for _ in range(4):
                init,data=collect(a)
                records.append([a,init,data])
            print('alphabet',a,'selective tokens',sum(e[3] is not None for b,_,d in records if b==a for e in d),flush=True)
        stress()
        (here/'traces.json').write_text(json.dumps(records))
    finally:
        tmp.cleanup()
        assert manifest()==base
        print('source intact, seconds',round(time.perf_counter()-then,2))
