from pathlib import Path
import sys,hashlib,subprocess,shutil,tempfile,random,json,time,re,html
from collections import Counter
from decoder import probes,paths
D=Path(__file__).resolve().parent
P=D.parent
src=P/'upstream/examples/tutorial'
assert __debug__ and hashlib.sha256((D/'protocol.md').read_bytes()).hexdigest().upper()==(D/'protocol.sha256').read_text().strip()
assert subprocess.check_output(['git','-C',P/'upstream','rev-parse','HEAD'],text=True).strip()=='2c1b30d0503cfb064f1cb252e6614a06915a362a'
def manifest():
    return {p.relative_to(src).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in src.rglob('*') if p.is_file()}
base=json.loads((P/'manifest.json').read_text())['base']
assert manifest()==base
tmp=tempfile.TemporaryDirectory()
root=Path(tmp.name)/'app'
shutil.copytree(src,root)
sys.path[:0]=[str(root),str(P.parent.parent/'foundation')]
from flaskr import create_app
from flaskr.db import init_db,get_db
from core import World,Node,Reject
app=create_app({'TESTING':True,'DATABASE':str(root/'demo.sqlite')})
client=app.test_client()
with client.session_transaction() as session:session['user_id']=1
rng=random.Random(73519)
def shuffle(items):
    x=list(items)
    rng.shuffle(x)
    return x

anchors={}
captures=[]
def guard(data,answer,labels):
    # Independent label sent alongside each measurement. Reject the affected columns.
    reference=labels[0]
    stable={i for i,x in enumerate(reference) if all(row[i]==x for row in labels)}
    return {i:p for i,p in answer.items() if p[2] in stable}

def stress(data,coords,labels,score):
    from itertools import combinations
    from collections import Counter
    acts,loc,store,view,edits,render=data
    assert len(labels)==25
    # Baseline, unique marker replay, 10 form changes, reset, 12 cell changes.
    evidence=[labels[0]]+labels[2:12]+labels[13:]
    original=paths(*data)
    assert len(guard(data,original,evidence))==score(original)==30
    articles=sorted({coords[p[2]][0] for p in original.values()})
    assert len(articles)==15
    for label,count in [('one',1),('pair',2),('requests',10),('both',22)]:
        sums=Counter()
        for u,v in combinations(articles,2):
            order=[coords.index(({u:v,v:u}.get(pos,pos),tag)) for pos,tag in coords]
            def swap(rows):
                return [[r[j] for j in order] if i<count else r for i,r in enumerate(rows)]
            altered=swap(view+render)
            raw=paths(acts,loc,store,altered[:10],edits,altered[10:])
            checked=guard(data,raw,[labels[0]]+swap(evidence[1:]))
            assert len(checked)==score(checked)
            sums.update(dict(cases=1,raw_wrong=len(raw)-score(raw),checked_wrong=len(checked)-score(checked),retained=len(checked),abstained=30-len(checked)))
        print('all swaps',label,dict(sums))
    print('negative control, wrong labels supplied at capture',len(raw)-score(guard(data,raw,evidence)),'wrong on last both-stream swap')

def read():
    with app.app_context():
        rows=get_db().execute('select id,title,body from post').fetchall()
    stored={(r[0],k):r[k] for r in rows for k in ('title','body')}
    page=client.get('/').text
    shown,oracle,stamp={},{},{}
    for pos,block in enumerate(re.findall(r'<article.*?>(.*?)</article>',page,re.S)):
        link=re.search(r'href="([^"]+)"',block)[1]
        # Stable opaque label only within display layer, scoped per trial.
        label=hashlib.sha256(link.encode()).digest()
        pos=anchors.setdefault(label,len(anchors))
        ident=int(re.search(r'href="/(\d+)/update"',block)[1])
        for tag,role in [('h1','title'),('p','body')]:
            k=(pos,tag)
            shown[k]=html.unescape(re.search(fr'<{tag}[^>]*>(.*?)</{tag}>',block,re.S)[1])
            oracle[k]=(ident,role)
            stamp[k]=hashlib.sha256(label+tag.encode()).hexdigest()
    assert len(shown)==len(stored)==40
    captures.append(stamp)
    return stored,shown,oracle

def replay(values,order,kind):
    with app.app_context():
        init_db()
        db=get_db()
        db.execute("insert into user values (1,'writer','-')")
        db.executemany("insert into post(author_id,title,body) values (1,?,?)",[('Twin','Twin')]*5)
        db.commit()
    prefix=str(root/'flaskr')
    def ids():
        with app.app_context():return {r[0] for r in get_db().execute('select id from post')}
    locals_seen,truth={},{}
    old=ids()
    for j,i in enumerate(order):
        def capture(frame,event,arg):
            if event=='return' and frame.f_code.co_filename.startswith(prefix):
                for k,v in frame.f_locals.items():
                    if type(v)==str:
                        locals_seen[j,Path(frame.f_code.co_filename).name,frame.f_code.co_name,frame.f_lineno,k]=v
        sys.setprofile(capture)
        try:r=client.post('/create',data={k:values[i,k] for k in ('title','body')})
        finally:sys.setprofile(None)
        assert r.status_code==302
        new=ids()
        ident,=new-old
        old=new
        truth[i]=ident
    return locals_seen,*read(),truth

def diff(base,current,keys):
    assert base.keys()==current.keys()
    return [base[k]!=current[k] for k in keys]

def passive(values,observation,coords):
    rev={}
    for j,k in enumerate(coords):rev.setdefault(observation[k],[]).append(j)
    return {i:rev[v][0] for i,v in enumerate(values) if len(rev.get(v,[]))==1 and values.count(v)==1}

def trial(n):
    anchors.clear()
    captures.clear()
    kind=['distinct','repeated','identical'][n//2]
    order=shuffle(range(15))
    inputs=shuffle((i,k) for i in range(15) for k in ('title','body'))
    values={k:(f'Item & <{j}>' if kind=='distinct' else f'Group {j%3}' if kind=='repeated' else 'Twin') for j,k in enumerate(inputs)}
    L,S,V,visible,truth=replay(values,order,kind)
    a,b,c=map(shuffle,[L,S,V])
    def matches(ans):
        def right(i,v):
            idx,role=inputs[i]
            u,j,k=v
            return (b[j]==(truth[idx],role)==visible[c[k]] and a[u][:3]==(order.index(idx),'blog.py','create') and a[u][-1]==role)
        return sum(right(i,v) for i,v in ans.items())
    def plain(vals,raw):
        links=[passive([vals[i] for i in inputs],obs,coord) for obs,coord in zip(raw,(a,b,c))]
        return {i:tuple(d[i] for d in links) for i in set.intersection(*map(set,links))}
    text=plain(values,(L,S,V))
    tags={k:f'tag-{j}' for j,k in enumerate(inputs)}
    tagged=plain(tags,replay(tags,order,kind)[:3])
    actions=probes(30)
    local,store,view=[],[],[]
    for row in actions:
        edited={k:'Alternate' if flag else values[k] for k,flag in zip(inputs,row)}
        l,s,v,_,_=replay(edited,order,kind)
        local.append(diff(L,l,a))
        store.append(diff(S,s,b))
        view.append(diff(V,v,c))
    # Rebuild baseline for independent storage interventions. All 40 cells are eligible.
    replay(values,order,kind)
    cell_edits=probes(len(b))
    rerender=[]
    for row in cell_edits:
        with app.app_context():
            db=get_db()
            for k,flag in zip(b,row):
                ident,col=k
                db.execute(f'update post set {col}=? where id=?',('Other' if flag else S[k],ident))
            db.commit()
        s,v,_=read()
        assert diff(S,s,b)==row
        rerender.append(diff(V,v,c))
    data=[actions,local,store,view,cell_edits,rerender]
    answer=paths(*data)
    assert matches(answer)==len(answer)==30
    print(n,kind,'correct/proposed',[(matches(x),len(x)) for x in (text,tagged,answer)],flush=True)
    if n==5:
        def evaluate(label,d):
            result=paths(*d)
            print(label,'correct',matches(result),'wrong',len(result)-matches(result),'open',30-len(result))
            return result
        erased=evaluate('erased pair',[r[2:] for r in data[:4]]+data[4:])
        assert len(erased)==matches(erased)<30
        # Swap two whole articles at observation time without supplying identity.
        k1,k2=[c[answer[i][2]][0] for i in [0,1]]
        k2=next(c[answer[i][2]][0] for i in range(1,30) if c[answer[i][2]][0]!=k1 and (i+1)%2==0)
        perm=[c.index(({k1:k2,k2:k1}.get(pos,pos),tag)) for pos,tag in c]
        def swap(rows,count):
            return [[r[j] for j in perm] if ix<count else r for ix,r in enumerate(rows)]
        def shifted(p,q):return [actions,local,store,swap(view,p),cell_edits,swap(rerender,q)]
        for label,p,q in [('one snapshot',1,0),('pair',2,0),('all request probes',10,0),('both streams',10,12)]:
            bad=evaluate(label,shifted(p,q))
            if q==0:assert matches(bad)==len(bad)
        labels=[[r[k] for k in c] for r in captures]
        stress(data,c,labels,matches)
        sample=dict(labels=labels,inputs=inputs,local=a,storage=b,display=c,truth=truth,visible=[visible[k] for k in c],data=data,paths=answer)
        (D/'checked-sample.json').write_text(json.dumps(sample,indent=1))
        print('sample',inputs[0],a[answer[0][0]],b[answer[0][1]],c[answer[0][2]])
        w=World([Node('source',param='model'),Node('tuple',(0,))],{0:tuple(answer.items())})
        w.commit(w.propose([(0,tuple(erased.items()))],'lost intervention pair'))
        assert World.load(w.dump()).values==w.values
        try:World([Node('source',param='model'),Node('gate',(0,))],{0:True})
        except Reject:pass
        else:raise AssertionError
        print('advisory model replay passed, authority refused')
    return [matches(x) for x in (text,tagged,answer)]
start=time.perf_counter()
try:
    results=[trial(5)]
    print('totals',list(map(sum,zip(*results))))
finally:
    tmp.cleanup()
    assert manifest()==base
    print('source intact, seconds',round(time.perf_counter()-start,2))
