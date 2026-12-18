import shutil,tempfile,types,time
from observe import *
import observe
D=Path(__file__).resolve().parent
SOURCE=D.parents[1]/'upstream/examples/tutorial'
assert __debug__ and digest((D/'protocol.md').read_bytes()).upper()==(D/'protocol.sha256').read_text().strip()
def original():
    return {p.relative_to(SOURCE).as_posix():p.read_bytes() for p in SOURCE.rglob('*') if p.is_file()}
base=original()
assert {k:digest(v) for k,v in base.items()}==json.loads((D.parents[1]/'manifest.json').read_text())['base']
service=types.ModuleType('temporary_preview_service')
sys.modules[service.__name__]=service
def external():
    if observe.active:observe.active.unsupported.add('unversioned service')
    return service.value
service.read=external
ENV='FORMA_TEST_PREFIX'
CONFIG='instance/config.py'
TEMPLATE='flaskr/templates/'
INDEX=TEMPLATE+'blog/index.html'
HELPER=TEMPLATE+'base.html'
RULE=b"""import os
from pathlib import Path
d=Path(__file__).parent
APPLICATION_ROOT=os.environ.get('FORMA_TEST_PREFIX','/default')
if (d/'feature.flag').exists():
    APPLICATION_ROOT='/feature'
if 'active' in os.listdir(d/'plugins'):
    APPLICATION_ROOT='/plugin'
"""
def write(db,key,content):
    if content is None:db.execute('delete from inputs where name=?',(key,))
    else:db.execute('insert or replace into inputs values(?,?)',(key,content))
def sql(db,s):db.execute(s)
def setup(db,style):
    db.executescript((SOURCE/'flaskr/schema.sql').read_text())
    db.executescript("""
    drop table if exists inputs;
    drop table if exists previews;
    create table inputs(name text primary key,content blob);
    create table previews(route,status,body);
    insert into user values(1,'A','-'),(2,'B','-'),(3,'C','-');
    """)
    if style!='empty':
        db.executemany("insert into post(id,author_id,title,body,created) values(?,?,?,?,?)",[(1,1,'First','Draft','2025-01-02 00:00:00'),(2,2,'Other','Two','2025-01-01 00:00:00')])
    db.executemany('insert into inputs values(?,?)',base.items())
    if style=='settings':
        write(db,CONFIG,RULE)
        write(db,'instance/plugins/keep',b'')
    if style in ('service','hidden'):
        service.value='/initial'
        write(db,CONFIG,b'import temporary_preview_service as s\nAPPLICATION_ROOT=s.'+(b'read()' if style=='service' else b'value'))
    if style=='fallback':
        write(db,INDEX,base[INDEX]+b"\n{% include ['banner.html', 'alt.html'] %}\n")
        write(db,TEMPLATE+'alt.html',b'Fallback')
    db.commit()

def render(db,route,collect,seal=False):
    # Materialize a clean, private view of the managed resources on every request.
    db.execute('begin immediate')
    try:
        data=resources(db)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for k,v in data.items():
                if k.startswith('@'):continue
                p=root/k
                assert root in p.parents and '..' not in p.parts
                p.parent.mkdir(exist_ok=True,parents=True)
                p.write_bytes(v)
            for k in list(sys.modules):
                if k=='flaskr' or k.startswith('flaskr.'):sys.modules.pop(k)
            obs=Observe(root)
            sys.path.insert(0,tmp)
            try:
                with patch.dict(os.environ):
                    for key in list(os.environ):
                        if key.startswith('FORMA_TEST_'):os.environ.pop(key,None)
                    for key,raw in data.items():
                        if key.startswith('@FORMA_TEST_'):os.environ[key[1:]]=raw.decode()
                    with obs.capture() if collect else contextlib.nullcontext():
                        from flaskr import create_app
                        from flaskr.db import get_db
                        app=create_app()
                        app.config.update(TESTING=True,DATABASE=DBPATH)
                        assert Path(app.instance_path)==root/'instance'
                        def trace():get_db().set_trace_callback(obs.sql)
                        if collect:app.before_request_funcs.setdefault(None,[]).insert(0,trace)
                        client=app.test_client()
                        if route!='/':
                            with client.session_transaction() as s:s['user_id']=1
                        result=client.get(route)
                        body=result.data
            finally:
                sys.path.pop(0)
                sys.path_importer_cache.pop(tmp,None)
        return dict(route=route,status=result.status_code,body=body,seal=snapshot(db) if seal else None,reads={k:state(db,k) for k in sorted(obs.keys)},unsupported=sorted(obs.unsupported))
    finally:db.rollback()

def snapshot(db):
    return revision(resources(db)),[db.execute('select * from '+name+' order by id').fetchall() for name in ['post','user']]
insert="insert into post values (5,1,'2025-01-03 00:00:00','Five','More')"
edits=[
('absent config','plain','/',[(CONFIG,b"APPLICATION_ROOT='/changed'")]),
('insert into empty','empty','/',[insert]),
('insert into populated','plain','/',[insert]),
('edit page ignores new post','plain','/1/update',[insert]),
('changed owner name','plain','/',["update user set username='Z' where id=2"]),
('indirect account rename','plain','/1/update',["update user set username='Z' where id=1"]),
('unrelated account','plain','/1/update',["update user set username='Z' where id=3"]),
('target removed','plain','/1/update',['delete from post where id=1']),
('target changed','plain','/1/update',["update post set body='Changed' where id=1"]),
('other post','plain','/1/update',["update post set body='Changed' where id=2"]),
('unseen post field','plain','/1/update',["update post set created='2025-01-05 00:00:00' where id=1"]),
('base template','plain','/',[(HELPER,base[HELPER]+b'Footer')]),
('unused template','plain','/',[(TEMPLATE+'blog/create.html',b'Changed')]),
('client stylesheet','plain','/',[('flaskr/static/style.css',b'h1{}')]),
('unused docs','plain','/',[('README.rst',b'Changed')]),
('loader preference','fallback','/',[(TEMPLATE+'banner.html',b'Priority')]),
('fallback changed','fallback','/',[(TEMPLATE+'alt.html',b'Changed')]),
('same output template','plain','/',[(HELPER,b'{# comment #}'+base[HELPER])]),
('env appears','settings','/',[('@'+ENV,b'/one')]),
('optional flag','settings','/',[('instance/feature.flag',b'')]),
('new plugin','settings','/',[('instance/plugins/active',b'')]),
('irrelevant plugin','settings','/',[('instance/plugins/inert',b'')]),
('other setting','settings','/',[('@OTHER',b'x')]),
('two changes','settings','/',[('@'+ENV,b'/one'),('instance/feature.flag',b'')]),
('combined database','plain','/',["delete from post where id=2","update user set username='Now' where id=1"]),
('code becomes different','plain','/',[('flaskr/blog.py',base['flaskr/blog.py'].replace(b'created DESC',b'created ASC'))]),
('known outside','service','/',['external']),
('hidden outside','hidden','/',['external'])]
def change(db,ops):
    for op in ops:
        if op=='external':service.value='/new'
        elif isinstance(op,str):sql(db,op)
        else:write(db,*op)
    db.commit()

def score(db):
    records=[]
    for label,style,route,ops in edits:
        setup(db,style)
        old=snapshot(db)
        plan=render(db,route,True)
        assert plan['status']==200
        change(db,ops)
        after=snapshot(db)
        status,why=publish(db,plan)
        actual=render(db,route,False)
        changed=(plan['status'],plan['body'])!=(actual['status'],actual['body'])
        point=lambda rows:next((r for r in rows[0] if r[0]==1),None) if route!='/' else None
        single=point(old[1])!=point(after[1])
        success=single or any(k.startswith('file|') and v and state(db,k)!=v for k,v in plan['reads'].items())
        checks=dict(point=single,opened=success,global_revision=old!=after,observed=status!='saved')
        committed=db.execute('select status,body from previews').fetchall()
        assert committed==([] if checks['observed'] else [(plan['status'],plan['body'])])
        row=dict(case=label,style=style,route=route,changed=changed,blocked=checks,reason=why,status=status,reads=plan['reads'],before=digest(plan['body']),after=digest(actual['body']))
        records.append(row)
        print(label,changed,status,why[:1],flush=True)
        (D/'traces.json').write_text(json.dumps(records,indent=1))
    normal=records[:-2]
    for key in normal[0]['blocked']:
        c=Counter(('changed' if x['changed'] else 'same','held' if x['blocked'][key] else 'saved') for x in normal)
        print(key,c)
    print('unsupported flags',[(r['case'],r['reason']) for r in records if r['status']=='unknown'][:4])
    assert not any(x['changed'] and x['status']=='saved' for x in normal)
    assert records[-2]['status']=='unknown' and records[-1]['changed'] and records[-1]['status']=='unknown'
    assert all(records[i]['status']=='saved' for i in [3,6,9,12,13,14,22])
    return records

def race(db):
    setup(db,'empty')
    plan=render(db,'/',True)
    peer=sqlite3.connect(DBPATH,timeout=.025)
    def contender():
        try:peer.execute(insert)
        except sqlite3.OperationalError as e:
            assert e.sqlite_errorcode==sqlite3.SQLITE_BUSY
            peer.rollback()
            return
        raise AssertionError
    assert publish(db,plan,contender)[0]=='saved'
    change(peer,[insert])
    assert publish(db,plan)[0]=='review'
    assert db.execute('select count(*) from previews').fetchone()[0]==1
    print('writer blocked inside transaction, post-commit retry invalidated the old plan')
    peer.close()
if __name__=='__main__':
    sys.dont_write_bytecode=True
    with tempfile.TemporaryDirectory() as tmp:
        DBPATH=str(Path(tmp)/'app.sqlite')
        db=sqlite3.connect(DBPATH)
        try:score(db);race(db)
        finally:db.close()
    assert original()==base
    print('source unchanged')
