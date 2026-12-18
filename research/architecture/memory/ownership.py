"""Frozen ownership controls, including saved Chapter 2 field selections."""
from checkpoint import Checkpoints
from store import Memory,Conflict,encode,digest
from pathlib import Path
import tempfile,json

D=Path(__file__).resolve().parent
def check_plan():
    assert __debug__ and digest((D/'finish.md').read_bytes()).upper()==(D/'finish.sha256').read_text().strip()

def reject(call):
    try:call()
    except Conflict:return
    raise AssertionError('unsafe update accepted')

def run(cls,path,reverse):
    m=cls(path,create=True)
    scope=dict(project='book',schema=1,revision='a',path='reader',generation=1)
    raw=b'controlled reader v1'
    refs=[digest(raw)]
    roles=['requester','document','submission','content','revision']
    def subject(i):return dict(zip(roles,[i,7,'same','draft',3]))
    def claim(i):return dict(context='receipts',scope=scope,identity=subject(i),requires=roles)
    keys=list(range(1,121))
    if reverse:keys.reverse()
    h=m.commit(None,'requirements',{'context/receipts':scope,**{'claim/'+str(i):claim(i) for i in keys}},blobs=[raw])
    def add(i,data,branch='main'):
        return m.observe(m.head(branch),str(i),'reader',scope,data,refs,branch)
    for i in keys:
        data=subject(i)
        if i%3==0:data.pop('requester')
        if i%3==1:data['requester']+=1
        h=add(i,data)
    def validate():
        for i in keys:
            a=m.inspect(h,str(i))
            assert a['eligible']==(i%3==2) and a['permission'] is None
            assert a['conditions']['requester']==['unknown','contradicted','supported'][i%3]
    validate()
    m.close()
    m=cls(path)
    validate()
    m.fork('possible',h)
    hyp=add(3,subject(3),'possible')
    assert m.inspect(hyp,'3')['supported'] and not m.inspect(hyp,'3')['eligible']
    reject(lambda:m.commit(h,'import dream',{'proofs/3':m.get(hyp,'proofs/3')}))
    reject(lambda:m.observe(h,'2','reader',dict(scope,project='other'),subject(2),refs))
    reject(lambda:m.commit(h,'rewrite',{'claim/2':claim(3)}))
    add(2,subject(3))
    assert m.inspect(m.head(),'2')['conditions']['requester']=='disputed'
    reject(lambda:m.commit(m.head(),'forget conflict',{'proofs/2':[]}))
    reject(lambda:m.commit(h,'stale',{'result':1}))
    add(3,{'requester':3})
    assert not m.inspect(m.head(),'3')['eligible']
    # Same subject with a different claim version cannot inherit copied support.
    new=dict(claim(5),version=2)
    v=m.commit(m.head(),'split version',{'claim/new':new,'proofs/new':m.get(h,'proofs/5')})
    assert not m.inspect(v,'new')['eligible']
    with m.db:m.db.execute('delete from blobs where id=?',refs)
    assert not m.inspect(v,'5')['eligible']
    restored=m.commit(v,'restore artifact',{'repair':True},blobs=[raw])
    assert m.inspect(restored,'5')['eligible']
    selections=json.loads((D.parent/'perception/transfer/selection/runs.json').read_text())
    tested=0
    for case in selections:
        if case['regime']!='missing':continue
        fields={k:v for (k,v),position in zip(subject(6).items(),case['positions'])
                if position in case['policies']['adaptive']['picks']}
        assert 'requester' not in fields
        assert not m.inspect(add(6,fields),'6')['eligible']
        tested+=1
    assert tested==6
    for n,change in enumerate([dict(path='renamed'),dict(schema=2),dict(revision='retired')],2):
        before=scope
        scope=dict(scope,generation=n,**change)
        current=m.commit(m.head(),'new observation boundary',{'context/receipts':scope})
        assert not m.inspect(current,'5')['eligible']
        reject(lambda:m.commit(current,'reset epoch',{'context/receipts':before}))
        if n<4:
            name='fresh'+str(n)
            m.commit(current,'replacement claim',{'claim/'+name:claim(5)})
            assert m.inspect(add(name,subject(5)),name)['eligible']
    m.close()
    m=cls(path)
    assert m.inspect(h,'5')['eligible']
    assert all(not m.inspect(m.head(),k)['eligible'] for k in ['5','fresh2','fresh3'])
    m.close()
    print(cls.__name__, 'reverse' if reverse else 'forward', '40 supported, 40 wrong owners blocked, 40 missing owners blocked, six saved selector omissions blocked. Fault controls passed.')

if __name__=='__main__':
    check_plan()
    for cls in (Memory,Checkpoints):
        for reverse in [False,True]:
            with tempfile.TemporaryDirectory() as t:run(cls,Path(t)/'db',reverse)
