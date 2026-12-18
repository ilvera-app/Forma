from verify import *
from learn import *
import random,sys,re,html,time
root=Path.cwd()
sys.path.insert(0,str(root))
from flaskr import create_app
from flaskr.db import init_db,get_db
from flask import request
n=int(sys.argv[1])
work=root.parent
version=revision(root)
roots=json.loads((work/'roots.json').read_text())
assert sha((work/'roots.json').read_bytes())==sys.argv[3]
assert version==sys.argv[2]
assert sha((D/'model.json').read_bytes())==(D/'model.sha256').read_text()
policy=json.loads((D/'model.json').read_text())['policy']
dbpath=work/'posts.db'
app=create_app(dict(TESTING=True,DATABASE=str(dbpath)))
writer=app.test_client()
public=app.test_client()
with writer.session_transaction() as session:session['user_id']=1
intent=[]
@app.before_request
def bind():
    get_db().create_function('source_rev',0,lambda:version)
    if request.method=='POST':
        intent.append((version,request.view_args['id'],request.form['title'],request.form['body']))
if n==0:
    with app.app_context():
        init_db()
        con=get_db()
        con.execute("insert into user values (1,'writer','-')")
        con.executemany('insert into post(author_id,title,body) values(1,?,?)',[(str(i%4),str(i%3)) for i in range(16)])
        setup(con)
db=sqlite3.connect(dbpath)
resume=work/'intent.json'
if n:
    init,ops=json.loads(resume.read_text())
    requests=Evidence({int(i):tuple(v) for i,v in init.items()},ops)
else:requests=Evidence(read(db))
assert len(requests)==40*n and validate(db,requests,root,version,anchor=roots[len(requests)])=='VERIFIED'
def observe():
    text=public.get('/').text
    blocks=re.findall(r'<article.*?>(.*?)</article>',text,re.S)
    assert len(blocks)==16 and '/update' not in text
    return [tuple(html.unescape(re.search(fr'<{tag}[^>]*>(.*?)</{tag}>',b,re.S)[1]) for tag in ('h1','p')) for b in blocks]

r=random.Random(131226+n)
truth=read(db)
assert Counter(observe())==Counter(truth.values())
logs=[]
for step in range(40):
    k=r.randrange(1,17)
    size=[1,2,3,5,9,25,2][n]
    pair=[str(r.randrange(size)),str(r.randrange(size))]
    if step%7==0:pair=truth[k]
    if step%9==1:pair=['Alpha & beta','<note>']
    response=writer.post(f'/{k}/update',data=dict(title=pair[0],body=pair[1]))
    assert response.status_code==302 and len(intent)==step+1
    requests.append(intent[-1])
    page=observe()
    opts=features(truth.values(),page)
    ask=predict(policy,opts)
    ident=db.execute('select ident from journal where seq=?',(len(requests),)).fetchone()[0] if ask else None
    states=possibilities(truth,page,ident)
    blank=possibilities(truth,page)
    proposal=states[0] if len(states)==1 else None
    verdict=validate(db,requests,root,version,proposal,anchor=roots[len(requests)])
    assert verdict=='VERIFIED'
    actual=read(db)
    oracle=truth[k]!=actual[k] and Counter(truth.values())[truth[k]]>1
    assert proposal is None or proposal==actual
    assert actual==truth|{k:tuple(pair)}
    assert possibilities(truth,page,k)==[actual]
    logs.append(dict(seq=len(requests),asked=ask,rule=oracle,blank=len(blank),complete=proposal==actual,checked=verdict))
    truth=actual
resume.write_text(json.dumps([requests.initial,requests]))
(D/f'events-{n}.json').write_text(json.dumps(logs,indent=1))
print('restart',n,'replayed',40*n,'detail',sum(x['asked'] for x in logs),'resolved',sum(x['complete'] for x in logs))
db.close()
