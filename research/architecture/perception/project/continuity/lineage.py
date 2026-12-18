"""Replay an edit after restoring every source revision. Track which code issued the SQL."""
from verify import *
import base64,sys,tempfile,subprocess,inspect,ast
D=Path(__file__).resolve().parent

def child(root):
    sys.path.insert(0,str(root))
    from flaskr import create_app
    from flaskr.db import init_db,get_db
    app=create_app({'TESTING':True,'DATABASE':str(root.parent/'check.db')})
    with app.app_context():
        init_db()
        db=get_db()
        db.execute("insert into user values(1,'writer','-')")
        db.execute("insert into post(author_id,title,body) values(1,'Old','Before')")
        db.commit()
    seen=[]
    def trace(sql):
        if 'FROM post p' not in sql and not sql.startswith('UPDATE post'):return
        locs=[]
        f=sys._getframe(1)
        while f:
            p=Path(f.f_code.co_filename)
            if p.is_relative_to(root):
                locs.append([p.relative_to(root).as_posix(),f.f_code.co_name,f.f_lineno])
            f=f.f_back
        seen.append(dict(statement=sql,frames=locs))
    @app.before_request
    def bind():get_db().set_trace_callback(trace)
    client=app.test_client()
    with client.session_transaction() as s:s['user_id']=1
    assert client.post('/1/update',data=dict(title='Check',body='Continuity')).status_code==302
    with app.app_context():
        assert tuple(get_db().execute('select title,body from post').fetchone())==('Check','Continuity')
    assert 'Continuity' in app.test_client().get('/').text
    assert len(seen)==3 and all(item['frames'] for item in seen)
    print(encode(seen))

def parent():
    memory=json.loads((D/'memory.json').read_text())
    outputs=[]
    for n,item in enumerate(memory['revs']):
        with tempfile.TemporaryDirectory() as work:
            folder=Path(work)/'app'
            for rel,h in item['mapping'].items():
                p=folder/rel
                assert folder.resolve() in p.resolve().parents
                p.parent.mkdir(parents=True,exist_ok=True)
                p.write_bytes(base64.b64decode(memory['blobs'][h]))
            assert revision(folder)==item['revision']
            traces=json.loads(subprocess.check_output([sys.executable,'-B',__file__,'child'],cwd=folder))
            sql=[t['statement'] for t in traces]
            if n:assert sql==outputs[-1]['sql']
            funcs=[t['frames'][0][:2] for t in traces]
            assert all(f in item['dependencies'] for f,_ in funcs)
            assert funcs[0][1]==('get_post' if n<2 else 'find_article')
            assert funcs[1][1]==('save_edit' if n in (4,5) else 'update')
            assert not any(f.endswith('alternative.py') for f,_ in funcs)
            print(n,funcs)
            outputs.append(dict(revision=item['revision'],sql=sql,traces=traces))
    (D/'lineage.json').write_text(json.dumps(outputs,indent=1))
if __name__=='__main__':
    if len(sys.argv)>1:child(Path.cwd())
    else:parent()
