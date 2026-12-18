from search import BASE,X,run,essential,Search
from itertools import combinations
from collections import Counter,defaultdict
from pathlib import Path
import random,hashlib,json,sqlite3,sys
assert hashlib.sha256(Path('protocol.md').read_bytes()).hexdigest().upper()==Path('protocol.sha256').read_text().strip()
r=random.Random(12122026)
orders=random.Random(12122026)
def bits(x,I):return sum(((x>>i)&1)<<j for j,i in enumerate(I))
def table(I,v):return [(v>>bits(x,I))&1 for x in X]
def support(y):
    return [i for i in range(8) if any(y[a]!=y[b] and (a^b)==1<<i for a in X if not a&(1<<i) for b in [a+(1<<i)])]
def cases():
    for _ in range(256):yield 'random4',table(r.sample(range(8),4),r.getrandbits(16))
    for I in combinations(range(8),4):
        yield 'parity',[bits(x,I).bit_count()%2 for x in X]
        for j in r.sample(range(16),2):yield 'rare4',table(I,1<<j)
        a,b,c,d=I
        for i,j,k in [(b,c,d),(c,b,d),(d,b,c)]:
            yield 'either',[int(((x>>a ^ x>>i)&1)==0 or ((x>>j ^ x>>k)&1)==0) for x in X]
    for I in combinations(range(8),3):yield 'triple',table(I,127)
    for n,count in [(5,128),(6,56)]:
        for _ in range(count):
            while True:
                y=table(r.sample(range(8),n),r.getrandbits(1<<n))
                if len(support(y))==n:break
            yield 'outside'+str(n),y
    for j in X:yield 'point',[int(x!=j) for x in X]

stats=defaultdict(Counter)
examples={}
def grade(result,y,slots):
    status,t=result
    if status!='fit':return status
    values=[(t>>x)&1 for x in X]
    if values!=y:return 'misleading'
    assert essential(t)==slots
    return 'exact'
for num,(kind,y) in enumerate(cases()):
    slots=support(y)
    group='inside' if len(slots)<=4 else 'outside'
    mixed=BASE+orders.sample(sorted(set(X)-set(BASE)),16)
    for name,order in [('adaptive',BASE),('balanced+',mixed),('random',orders.sample(X,80))]:
        first,s=run(y.__getitem__,order)
        for budget,result in [(64,first),(80,s.result())]:
            g=grade(result,y,slots)
            if group=='inside':assert g in ('exact','open')
            for cat in [group,kind]:
                stats[cat,name,budget].update([g])
                stats[cat,name,budget]['calls']+=min(budget,len(s.log))
            if name=='adaptive' and budget==80:
                key=kind+' '+g
                if key not in examples or len(examples[key]['log'])<len(s.log):
                    examples[key]=dict(case=num,slots=slots,log=list(s.log.items()),truth=y)
for key,c in stats.items():
    if key[0] in ('inside','outside') or key[1:] == ('adaptive',80):print(*key,dict(c))
print('cases',num+1)
db=sqlite3.connect(':memory:')
db.execute('create table receipt(account,request,draft,revision)')
db.execute('insert into receipt values(0,0,0,7)')
perm=orders.sample(range(8),8)
print('fixture mapping after inference (stored account, stored request, caller, request, other, draft, noise, noise)',perm)
for mode,clause in [('scoped','and account=:caller'),('missing',''),('wrong','and account=:other'),('draft too','and account=:caller and draft=:draft')]:
    def ask(x):
        a,b,c,d,e,f,_,_=[(x>>i)&1 for i in perm]
        db.execute('update receipt set account=?,request=?',(a,b))
        q='select revision from receipt where request=:req '+clause
        return int(db.execute(q,dict(req=d,caller=c,other=e,draft=f)).fetchone() is not None)
    first,s=run(ask,BASE)
    y=[ask(x) for x in X]
    g=grade(s.result(),y,support(y))
    print('sqlite',mode,g,'discovered',essential(s.result()[1]) if s.result()[0]=='fit' else None,'actual',support(y),'calls',len(s.log))
    examples['sqlite '+mode]=dict(log=list(s.log.items()),truth=y)
db.close()
Path('examples.json').write_text(json.dumps(examples,indent=1))
