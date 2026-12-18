import sys,os,json,hashlib,re,random,time,sqlite3
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path[:0]=[os.getcwd(),str(D.parent/'discovery')]
from search import BASE,run,essential
from flaskr import create_app
from flaskr.db import init_db,get_db
from flask import g
mode=sys.argv[1]
new=mode=='after'
app=create_app({'TESTING':True,'DATABASE':str(Path.cwd()/'test.sqlite')})
sql=[]
@app.before_request
def trace():
    get_db().set_trace_callback(sql.append)
def client(owner):
    c=app.test_client()
    with c.session_transaction() as session:session['user_id']=owner
    return c
with app.app_context():
    init_db()
    db=get_db()
    db.execute("INSERT INTO user VALUES(1,'A','-'),(2,'B','-')")
    db.commit()
def reset():
    sql.clear()
    with app.app_context():
        db=get_db()
        db.execute('DELETE FROM post')
        if new:db.execute('DELETE FROM receipt')
        for i in range(1,5):
            db.execute("INSERT INTO post(id,author_id,title,body) VALUES(?,?,'Start','Original')",(i,1+(i-1)//2))
        if new:db.execute('UPDATE post SET revision=6')
        db.commit()
def row(i):
    with app.app_context():return dict(get_db().execute('SELECT * FROM post WHERE id=?',(i,)).fetchone())
def form(c,i):
    r=c.get(f'/{i}/update')
    assert r.status_code==200
    fields=dict(re.findall('name="(revision|submission)" value="([^"]*)"',r.text))
    assert bool(fields)==new
    return dict(fields,title='Start',body='Original')
def post(c,i,f):return c.post(f'/{i}/update',data=f)
def save(c,i,**kw):
    f=form(c,i)|kw
    assert post(c,i,f).status_code==302
    return f
def digest(f):
    return hashlib.sha256(json.dumps([int(f['revision']),f['title'],f['body']]).encode()).hexdigest()
def read(c,i,f):
    r=c.get(f"/{i}/receipt/{f['submission']}?digest={digest(f)}")
    return [r.status_code,r.text]
def play(x):
    reset()
    owner,peer,extra,title,same,unchanged,after,payload=[x>>i&1 for i in range(8)]
    i=1+2*owner
    c,b=client(owner+1),client(owner+1)
    if after:f=form(c,i)
    if peer:save(b,i if same else i+1,body='Original' if unchanged else 'Peer')
    if not after:f=form(c,i)
    if extra:save(b,i+1,body='Elsewhere')
    f.update(title='Edited' if title else 'Start',body='Local two' if payload else 'Local one')
    before=row(i)
    res=post(c,i,f)
    now=row(i)
    ok=res.status_code==302 and res.location=='/'
    page=c.get('/').text
    return dict(mask=x,owner=owner+1,post=i,form=f,before=before,now=now,ok=ok,
                status=res.status_code,visible=now['body'] in page,review='Review before saving' in res.text,
                queries=sql.copy() if x in [0,82] else [])
start=time.perf_counter()
runs={}
def ask(x):
    if x not in runs:runs[x]=play(x)
    return int(runs[x]['ok'])
first,s=run(ask,BASE)
fit=s.result()[1]
assert fit is not None
order=random.Random(731).sample(range(256),80)
_,control=run(ask,order)
y=[ask(x) for x in range(256)]
assert all((fit>>x&1)==v for x,v in enumerate(y))
slots=[i for i in range(8) if any(y[x]!=y[x^(1<<i)] for x in range(256))]
assert slots==essential(fit)
for x,r in runs.items():
    stale=(x&82)==82
    block=new and stale
    assert r['visible'] and r['ok']==(not block)
    if block:
        assert r['status']==409 and r['review'] and r['before']==r['now']
    else:
        assert all(r['now'][k]==r['form'][k] for k in ('body','title'))
        if new:assert r['now']['revision']==r['before']['revision']+1
print(mode,'slots',slots,'calls',len(s.log),'exact',256,'majority',max(sum(y),256-sum(y)),'random',control.result()[0], 'redirects',sum(y),'seconds',round(time.perf_counter()-start,2))
report=dict(runs=runs,questions=list(s.log.items()),slots=slots,table=str(fit))
if new:
    reset()
    a,b=client(1),client(2)
    f=form(a,1)|dict(submission='R',body='My edit')
    assert read(a,1,f)[0]==404
    post(a,1,f) # Deliberately discard the reply.
    assert read(a,1,f)==[200,'Saved revision 7']
    assert read(b,1,f)[0]==404 and read(a,2,f)[0]==404
    save(b,3,submission='R',body='My edit')
    save(client(1),1,body='Later')
    assert read(a,1,f)==[200,'Saved revision 7'] and row(1)['revision']==8
    assert post(a,1,f).status_code==409
    other=form(a,1)|dict(submission='R',body='Different')
    assert post(a,1,other).status_code==409 and read(a,1,other)[0]==404
    assert row(1)['body']=='Later' and row(1)['revision']==8
    assert post(a,1,dict(title='Missing',body='x')).status_code==409
    with app.app_context():
        receipt=[dict(v) for v in get_db().execute('SELECT * FROM receipt ORDER BY revision,author_id')]
    report['lost']=dict(form=f,receipt=receipt,latest=row(1),response=read(a,1,f),queries=sql.copy())
    print('lost reply, cross-account, wrong post, reused ID, rollback on duplicate, peer edit, missing context passed')
(D/(mode+'.json')).write_text(json.dumps(report,default=str))
