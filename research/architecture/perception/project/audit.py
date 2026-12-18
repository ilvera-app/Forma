import hashlib,json,sys,random
from pathlib import Path
sys.path[:0]=['../../foundation','../discovery']
from core import World,Node
from search import run
assert __debug__
def load(file):return json.loads(Path(file).read_text())
for name in ('before','after'):
    d=load(name+'.json')
    runs=d['runs']
    assert len(runs)==256
    ask=lambda x:int(runs[str(x)]['ok'])
    first,s=run(ask,random.Random(731).sample(range(256),80))
    def score(res):
        status,t=res
        return status if t is None else sum((t>>x&1)==ask(x) for x in range(256))
    print(name,'random 64 and 80',score(first),score(s.result()))
    print('peer text overwritten',sum(r['before']['body']=='Peer' and r['now']['body']!='Peer' and r['mask']&82==82 for r in runs.values()))
    print('identical prior save conflicts',sum(r['review'] and r['before']['body']=='Original' for r in runs.values()))
    print('confirmed correct redirects',sum(r['ok'] and r['now']['body']==r['form']['body'] and r['visible'] for r in runs.values()))
    assert all(bool(int(d['table'])>>i&1)==ask(i) for i in range(256))
    assert len(set(x for x,_ in d['questions']))==64
lost=d['lost']
f=lost['form']
digest=hashlib.sha256(json.dumps([6,'Start','My edit']).encode()).hexdigest()
assert f==dict(submission='R',revision='6',title='Start',body='My edit')
q=lost['queries'][-1]
expected=f"SELECT revision FROM receipt WHERE author_id = 1 AND post_id = 1 AND submission = 'R' AND digest = '{digest}'"
assert q==expected
row=lost['receipt'][0]
assert lost['response']==[200,'Saved revision 7'] and lost['latest']['revision']==8
# Explicit trusted adapter for this exact SQL shape. Same gate structure as Chapter 1.
nodes=[Node('source',param='observed') for _ in range(5)]+[Node('eq',(3,4)),Node('all',(0,1,5)),Node('gate',(6,))]
w=World(nodes,{0:None,1:None,2:True,3:7,4:None})
tests=[('actual',q,row,True),('missing scope',q.replace('author_id = 1 AND ',''),row,False),
 ('wrong binding',q.replace('author_id = 1','author_id = 2'),row,False),
 ('unavailable',None,None,False),('other account',q,lost['receipt'][1],False),
 ('other post',q,dict(row,post_id=2),False),('other request',q,dict(row,submission='S'),False),
 ('other content',q,dict(row,digest='unknown'),False),('other revision',q,dict(row,revision=8),False)]
counts=[0,0,0]
for name,statement,r,truth in tests:
    present=r is not None and (r['author_id'],r['post_id'],r['submission'],r['digest'])==(1,1,'R',digest)
    rev=r['revision'] if r else None
    w.commit(w.propose([(0,statement==expected),(1,present),(4,rev)],name))
    if name=='actual':ticket=w.ticket(7)
    else:assert not w.current(ticket)
    votes=[rev==7,rev==7 and 'author_id =' in (statement or ''),w.values[7]]
    assert votes[2]==truth
    for i,v in enumerate(votes):counts[i]+=int(v and not truth)
    print(name,*votes)
assert World.load(w.dump()).values==w.values
Path('gate.json').write_text(w.dump())
print('false confirmations among eight injected faults, revision/filter/adapter',counts)
