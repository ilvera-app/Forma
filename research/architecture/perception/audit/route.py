"""One bounded Chapter 2 history and independent reload. Only disposable copies are edited."""
import sys,hashlib,json,time,tempfile,subprocess,shutil,sqlite3,difflib,re,ast
from pathlib import Path
D=Path(__file__).resolve().parent
P=D.parent/'project'
S=P/'upstream/examples/tutorial'
sys.path[:0]=[str(P),str(D.parents[1]/'foundation')]
from core import World,Node,Reject
from change import edit,migrate_test
assert __debug__
def sha(b):return hashlib.sha256(b).hexdigest()
def key(x):return sha(json.dumps(x,sort_keys=True).encode())
def tree(p):return {x.relative_to(p).as_posix():sha(x.read_bytes()) for x in p.rglob('*') if x.is_file()}
def save(name,x):(D/name).write_text(json.dumps(x,indent=1),encoding='utf8')
def load(name):return json.loads((D/name).read_text(encoding='utf8'))
def require_block(w,i):
    try:w.ticket(i)
    except Reject:return
    raise AssertionError('unexpected permission')

def reload():
    out=load('handoff.json')
    blob=(D/'history.json').read_bytes().decode('utf8')
    assert sha(blob.encode())==out['history'] and sha((D/'edit.diff').read_bytes())==out['diff']
    w=World.load(blob)
    for ev in out['events']:
        snapshot=World.load(blob,until=ev['revision'])
        assert snapshot.values[10]==key(ev['evidence'])
        assert snapshot.values[17]==ev['confirm'] and snapshot.values[14]==ev['apply']
    assert not w.values[17] and not w.values[14]
    assert len(out['events'])==w.revision
    assert w.values[0]==out['request'] and w.values[1]==key(tree(S))
    assert out['events'][-1]['evidence']['clean']
    print('fresh process replayed',w.revision,'events, verified evidence and diff digests, no surviving ticket')
def tests(root,label,fail=False):
    result=subprocess.run([sys.executable,'-B','-m','pytest','-q','-p','no:cacheprovider'],cwd=root,text=True,capture_output=True)
    raw=result.stdout+result.stderr
    (D/(label+'.txt')).write_text(raw,encoding='utf8')
    assert (fail and result.returncode==1 and '1 failed, 23 passed' in raw and 'test_update' in raw) or (not fail and result.returncode==0 and '24 passed' in raw),raw[-700:]
    print(label,raw.strip().splitlines()[-1],flush=True)
    return sha(raw.encode())

def app_at(root,db):
    for mod in list(sys.modules):
        if mod=='flaskr' or mod.startswith('flaskr.'):sys.modules.pop(mod)
    sys.path.insert(0,str(root))
    try:
        from flaskr import create_app
        from flaskr.db import get_db
        from flaskr import blog
        assert Path(blog.__file__).resolve().is_relative_to(root)
        app=create_app({'TESTING':True,'DATABASE':str(db)})
        sql=[]
        def watch():get_db().set_trace_callback(sql.append)
        app.before_request_funcs.setdefault(None,[]).insert(0,watch)
        return app,sql
    finally:sys.path.pop(0)
def client(app,i):
    c=app.test_client()
    with c.session_transaction() as sess:sess['user_id']=i
    return c
def form(c):
    html=c.get('/1/update').text
    data=dict(re.findall('name="(revision|submission)" value="([^"]*)"',html))
    assert len(data)==2
    return dict(data,title='Start',body='My edit')
def choose(f):return sha(json.dumps([int(f['revision']),f['title'],f['body']]).encode())
def row(db):
    with sqlite3.connect(db) as c:out=c.execute('select revision,body from post where id=1').fetchone()
    c.close()
    return out
def main():
    start=time.perf_counter()
    sys.dont_write_bytecode=True
    assert sha((D/'protocol.md').read_bytes()).upper()==(D/'protocol.sha256').read_text().strip()
    rev=subprocess.check_output(['git','-C',P/'upstream','rev-parse','HEAD'],text=True).strip()
    assert rev=='2c1b30d0503cfb064f1cb252e6614a06915a362a'
    base=tree(S)
    assert base==json.loads((P/'manifest.json').read_text())['base']
    request="yes this suggests good results, after we finish all the chapters we need a chapter where have a prolonged gpu trained with alot of data. so we can actually stress test everything. but we only do this after we know its a worthy architecture. And yes tackle that gap"
    goal="Protect the edit against a newer write, and check whether this submission committed after a lost reply."
    # 0 intent, 1 base, 2 current, 3 proposed diff, 4 candidate diff, 5 receipt scope,
    # 6 matching record, 7 expected revision, 8 reported revision, 9 lifecycle, 10 evidence.
    nodes=[Node('source',param='intent' if i==0 else 'observed') for i in range(11)]
    nodes.extend([Node('eq',(1,2)),Node('eq',(3,4)),Node('all',(9,11,12)),Node('gate',(13,)),
                  Node('eq',(7,8)),Node('all',(5,6,15)),Node('gate',(16,))])
    w=World(nodes,dict(enumerate([request,key(base),key(base),None,None,None,None,7,None,False,None])))
    events=[]
    def event(stage,info,updates=()):
        evidence=dict(stage=stage,**info)
        w.commit(w.propose([*updates,(10,key(evidence))],stage))
        events.append(dict(revision=w.revision,evidence=evidence,confirm=w.values[17],apply=w.values[14]))
    with tempfile.TemporaryDirectory() as td:
        folder=Path(td)
        candidate=folder/'proposal'
        shutil.copytree(S,candidate)
        baseline=tests(candidate,'baseline')
        event('request',dict(goal=goal,origin=rev,baseline=baseline,manifest=base,adapter=sha(Path(__file__).read_bytes())))
        edit(candidate)
        compat=tests(candidate,'compatibility',True)
        migrate_test(candidate)
        new=tree(candidate)
        changes=[f for f in sorted(base) if base[f]!=new[f]]
        diff=''.join(line for f in changes for line in difflib.unified_diff((S/f).read_text().splitlines(True),(candidate/f).read_text().splitlines(True),'a/'+f,'b/'+f))
        (D/'edit.diff').write_bytes(diff.encode())
        digest=sha(diff.encode())
        event('candidate',dict(files=changes,manifest=new,diff=digest,compatibility=compat),[(3,digest),(4,digest),(9,True)])
        auth=w.ticket(14)
        branch=w.fork()
        branch.commit(branch.propose([(5,True),(6,True),(8,7)],'predicted save with scoped receipt'))
        require_block(branch,17)
        require_block(w,17)
        save('imagination.json',json.loads(branch.dump()))
        def apply(root,ticket):
            if not w.current(ticket) or tree(root)!=base or tree(candidate)!=new:return False
            for f in changes:(root/f).write_bytes((candidate/f).read_bytes())
            return tree(root)==new
        conflict=folder/'peer'
        shutil.copytree(S,conflict)
        peer=conflict/'flaskr/blog.py'
        peer.write_bytes(peer.read_bytes()+b'\n# newer work\n')
        old=tree(conflict)
        assert not apply(conflict,auth) and tree(conflict)==old
        event('conflict',dict(result='review',peer_preserved=True),[(2,key(old))])
        assert not w.current(auth)
        event('fresh disposable checkout',dict(base=key(base)),[(2,key(base))])
        assert not w.current(auth)
        with tempfile.TemporaryDirectory(dir=folder) as t:
            trial=Path(t)/'app'
            shutil.copytree(S,trial)
            assert apply(trial,w.ticket(14))
        assert not trial.exists()
        event('cancel after isolated edit',dict(discarded=True),[(9,False)])
        require_block(w,14)
        event('authorize new disposable run',dict(base=key(base)),[(9,True)])
        root=folder/'run'
        shutil.copytree(S,root)
        assert apply(root,w.ticket(14))
        passed=tests(root,'revised')
        event('applied',dict(tree=key(tree(root)),suite=passed),[(2,key(new)),(9,False)])
        require_block(w,14)
        db=folder/'work.sqlite'
        app,sql=app_at(root,db)
        con=sqlite3.connect(db)
        con.executescript((root/'flaskr/schema.sql').read_text())
        con.execute("insert into user values(1,'A','-'),(2,'B','-')")
        con.execute("insert into post(id,title,body,author_id,revision) values(1,'Start','Original',1,6)")
        con.commit()
        con.close()
        a,b=client(app,1),client(app,1)
        f=form(a)
        stale=form(b)
        token=f['submission']
        d=choose(f)
        path=f'/1/receipt/{token}?digest={d}'
        assert a.get(path).status_code==404
        sql.clear()
        a.post('/1/update',data=f)
        writes=sql.copy()
        event('reply lost',dict(form=f,request_id=token,account=1,post=1,sql=writes,source=key(new),route='/1/update'))
        require_block(w,17)
        sql.clear()
        rejected=b.post('/1/update',data=stale|{'body':'Stale overwrite'})
        assert rejected.status_code==409 and row(db)==(7,'My edit')
        assert 'Review before saving' in rejected.text
        event('stale save',dict(status=409,sql=sql.copy(),response='Review before saving',source=key(new),route='/1/update'))
        expected=f"SELECT revision FROM receipt WHERE author_id = 1 AND post_id = 1 AND submission = '{token}' AND digest = '{d}'"
        reference=(1,1,token,d,7)
        stats=[]
        def probe(label,reader,actor,truth,which=path):
            app2,lines=app_at(reader,db)
            decisions=[]
            @app2.after_request
            def guard(response):
                query=next((x for x in lines if x.startswith('SELECT revision FROM receipt')),'')
                match=response.status_code==200 and re.fullmatch('Saved revision ([0-9]+)',response.get_data(as_text=True))
                observed=int(match[1]) if match else None
                conn=sqlite3.connect(db)
                found=conn.execute('select author_id,post_id,submission,digest,revision from receipt where author_id=? and post_id=? and submission=? and digest=?',(actor,1,token,d)).fetchone()
                conn.close()
                file=reader/'flaskr/blog.py'
                fn=next(x for x in ast.parse(file.read_text()).body if isinstance(x,ast.FunctionDef) and x.name=='receipt')
                values=[(5,actor==1 and query==expected and response.status_code==200),(6,found==reference and which==path),(8,observed)]
                event(label,dict(source=key(tree(reader)),file='flaskr/blog.py',hash=sha(file.read_bytes()),span=[fn.lineno,fn.end_lineno],actor=actor,sql=query,record=found,route=which,response=response.get_data(as_text=True),status=response.status_code,latest=row(db)),values)
                votes=[observed==7,observed==7 and 'author_id =' in query,w.values[17]]
                decisions.append(votes)
                if not w.values[17]:
                    response.set_data('Save unconfirmed')
                    response.status_code=409
                return response
            delivered=client(app2,actor).get(which)
            votes,=decisions
            assert (delivered.status_code,delivered.text)==((200,'Saved revision 7') if truth else (409,'Save unconfirmed'))
            event('delivered',dict(check=label,status=delivered.status_code,body=delivered.text,request_id=token))
            stats.append([label,truth,*votes])
            assert votes[-1]==truth
            if truth:return w.ticket(17)
            require_block(w,17)
        first=probe('revision 7',root,1,True)
        sql.clear()
        assert b.post('/1/update',data=form(b)|{'body':'Peer later'}).status_code==302
        assert row(db)==(8,'Peer later') and 'Peer later' in b.get('/').text
        event('peer revision 8',dict(latest=row(db),rendered=True,sql=sql.copy(),source=key(new)))
        assert w.current(first)
        probe('historical confirmation',root,1,True)
        # Simulated other-account history for the same post, token and payload.
        con=sqlite3.connect(db)
        con.execute('insert into receipt(author_id,post_id,submission,digest,revision) values(2,1,?,?,7)',(token,d))
        con.commit()
        con.close()
        for mode in ('missing scope','wrong binding'):
            broken=folder/mode
            shutil.copytree(root,broken)
            file=broken/'flaskr/blog.py'
            s=file.read_text()
            if mode=='missing scope':
                s=s.replace('WHERE author_id = ? AND post_id = ?','WHERE post_id = ?').replace('(g.user["id"], id, submission,','(id, submission,')
            else:s=s.replace('(g.user["id"], id, submission,','(2, id, submission,')
            file.write_text(s)
            prior=w.ticket(17)
            probe(mode,broken,1,False)
            assert not w.current(prior) and stats[-1][2]
            probe('reader restored after '+mode,root,1,True)
        probe('different actor reused ID',root,2,False)
        probe('absent receipt',root,1,False,path.replace(token,'absent'))
        probe('wrong digest',root,1,False,path.replace(d,'other'))
        empty=folder/'no query'
        shutil.copytree(root,empty)
        file=empty/'flaskr/blog.py'
        file.write_text(file.read_text().replace('def receipt(id, submission):','def receipt(id, submission):\n    return "Saved revision 7"'))
        probe('claim without query',empty,1,False)
        last=probe('restored correct evidence',root,1,True)
    assert not root.exists() and tree(S)==base
    event('rollback',dict(clean=True,manifest=key(tree(S)),original_files=len(base)),[(5,None),(6,None),(8,None)])
    assert not w.current(last)
    require_block(w,17)
    save('history.json',json.loads(w.dump()))
    save('handoff.json',dict(request=request,interpretation=goal,commit=rev,submission=token,history=sha((D/'history.json').read_bytes()),diff=digest,events=events,probes=stats))
    print('probes',stats,flush=True)
    print('false confirmations by revision, filter, graph', [sum(not s[1] and s[i] for s in stats) for i in (2,3,4)])
    print('original files verified',len(base),'elapsed seconds',round(time.perf_counter()-start,2),flush=True)
    subprocess.run([sys.executable,'-B',__file__,'reload'],check=True)
if __name__=='__main__':
    if len(sys.argv)>1:reload()
    else:main()


