import itertools as it, sqlite3, random, json, statistics, sys, hashlib
from pathlib import Path
from observer import ALL, H, infer, decode, predict, update
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'foundation'))
from core import Node, World, Reject

assert hashlib.sha256(Path('protocol.md').read_bytes()).hexdigest().upper()==Path('protocol.sha256').read_text().strip()
db=sqlite3.connect(':memory:')
db.execute('create table t(a,b,c,d)')
db.execute('insert into t values(0,0,0,0)')
def fixture(edges,perm,join=' AND '):
    sql='select 1 from t where '+(join.join('abcd'[j]+'=?'+str(i+1) for i,j in edges) or '1')
    def ask(mask):
        bits=[(mask>>k)&1 for k in perm]
        db.execute('update t set a=?,b=?,c=?,d=?',bits[4:])
        return db.execute(sql,bits[:max((i+1 for i,j in edges),default=0)]).fetchone() is not None
    return ask,sql

def cases():
    for k in range(5):
        for inputs in it.combinations(range(4),k):
            for cols in it.permutations(range(4),k):
                yield list(zip(inputs,cols))

rng=random.Random(1212)
orders={'adaptive':None,'single then pair':sorted(range(1,128),key=lambda x:min(x.bit_count(),8-x.bit_count())),'random':None}
stats={k:[] for k in orders}
rows=[]
checked=0
for edges in cases():
    perm=rng.sample(range(8),8)
    ask,sql=fixture(edges,perm)
    orders['random']=rng.sample(range(1,128),127)
    runs={name:infer(ask,order) for name,order in orders.items()}
    truth=[ask(x) for x in range(256)]
    expected={frozenset((perm[i],perm[4+j])) for i,j in edges}
    for name,(left,log) in runs.items():
        assert left
        h=decode(left)
        if h:
            assert {frozenset(i for i in range(8) if g>>i&1) for g in h if g.bit_count()>1}==expected
            assert [predict(h,x) for x in range(256)]==truth
            checked+=256
        stats[name].append(len(log) if h else 17)
    rows.append(dict(sql=sql,perm=perm,logs={k:v[1] for k,v in runs.items()},groups=decode(runs['adaptive'][0])))
assert len(rows)==209
print('cases',len(rows),'possible partitions',len(H),'prediction checks across resolved runs',checked)
for name,counts in stats.items():
    print(name,[sum(c<=b for c in counts) for b in (8,12,16)],'median',statistics.median(counts),'worst',max(counts),'(17 means >16)')
assert update(update(ALL,0,True),255,True)==ALL
print('synchronized survivors',ALL.bit_count())
ask,sql=fixture([(0,0),(1,1)],list(range(8)),' OR ')
left,log=infer(ask)
print('OR survivors after search',left.bit_count(),log)
h=decode(left)
counter=None
for x in range(256):
    left=update(left,x,ask(x))
    if not left:
        counter=x
        break
assert counter is not None
print('OR rejected by sweep at',counter)
# Use the inferred partition as an executable prediction via a Chapter 1 view.
def model(h):
    if h is None:return ('leaf',None)
    return ('split',0,tuple((x,('leaf',predict(h,x))) for x in range(256)),('leaf',None))
nodes=[Node('source',param='model'),Node('source',param='observed'),Node('view',(0,1))]
initial={0:model(rows[-1]['groups']),1:0}
w=World(nodes,initial)
assert w.values[2] is True
try:World(nodes+[Node('gate',(2,))],initial)
except Reject:pass
else:raise AssertionError('model gained authority')
# Replace the old behavior with a lookup that ignores every field.
bad=next(x for x in range(256) if not predict(rows[-1]['groups'],x))
w.commit(w.propose([(1,bad)],'new input'))
assert w.values[2] is False
changed,_=fixture([],rows[-1]['perm'])
actual=changed(bad)
if actual!=w.values[2]:
    w.commit(w.propose([(0,model(None))],'contradictory observation'))
assert World.load(w.dump()).values[2] is None
print('model forecast withdrawn on changed SQL, replay preserved unknown, gate rejected')
Path('traces.json').write_text(json.dumps(dict(cases=rows,outside=log,contradiction=counter),indent=1))
print('example',rows[-1])
print('adaptive target',max(stats['adaptive'])<=16)
