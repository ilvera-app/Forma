from run import *
import run
def guarded(db,plan,between=None):
    verdict,reason=publish(db,plan)
    if verdict!='review':return verdict
    fresh=render(db,plan['route'],True,seal=True)
    if fresh['unsupported']:return 'unknown'
    if (plan['status'],plan['body'])!=(fresh['status'],fresh['body']):return 'different'
    if between:between()
    with db:
        db.execute('BEGIN IMMEDIATE')
        if snapshot(db)!=fresh['seal']:return 'retry'
        db.execute('insert into previews(route,status,body) values(?,?,?)',(plan['route'],plan['status'],plan['body']))
        return 'revalidated'

def extra():
    return [
      ('nested','/',[(INDEX,base[INDEX]+b"{% include 'layer.html' %}"),(TEMPLATE+'layer.html',b"{% include 'leaf.html' %}"),(TEMPLATE+'leaf.html',b'Before')],[(TEMPLATE+'leaf.html',b'After')]),
      ('indirect config','/',[(CONFIG,b"from pathlib import Path\np=Path(__file__).with_name('prefix')\nAPPLICATION_ROOT=p.read_text()"),('instance/prefix',b'/start')],[('instance/prefix',b'/next')]),
      ('joint flags','/',[(CONFIG,b"from pathlib import Path\nx=Path(__file__).parent\nif (x/'a').exists() and (x/'b').exists(): APPLICATION_ROOT='/both'")],[('instance/a',b'yes'),('instance/b',b'yes')]),
      ('new join','/',["insert into post values(4,4,'2025-01-04 00:00:00','Late','More')"],["insert into user values(4,'D','-')"]),
      ('existing environment','/1/update',[(CONFIG,b"import os\nAPPLICATION_ROOT=os.environ.get('FORMA_TEST_PREFIX','/default')"),('@'+ENV,b'/existing')],[('@'+ENV,None)]),
      ('missing environment','/1/update',[(CONFIG,b"import os\nAPPLICATION_ROOT=os.environ.get('FORMA_TEST_PREFIX','/default')")],[('@'+ENV,b'/added')]),
      ('same config output','/',[(CONFIG,b"APPLICATION_ROOT='/existing'")],[(CONFIG,b"APPLICATION_ROOT='/existing' # comment")]),
      ('untracked time','/',[(CONFIG,b"import time\nAPPLICATION_ROOT='/t'+str(time.time_ns())")],[])
    ]

def exercise(db):
    totals=Counter()
    for label,style,route,ops in edits:
        setup(db,style)
        before=render(db,route,True)
        change(db,ops)
        outcome=guarded(db,before)
        after=render(db,route,False)
        changed=(before['status'],before['body'])!=(after['status'],after['body'])
        rows=db.execute('select status,body from previews').fetchall()
        assert rows==([] if changed else [(after['status'],after['body'])]),(label,outcome)
        totals[outcome]+=1
    print('original cases',totals,flush=True)
    for label,route,initial,ops in extra():
        setup(db,'plain')
        change(db,initial)
        before=render(db,route,True)
        change(db,ops)
        outcome=guarded(db,before)
        after=render(db,route,False)
        changed=(before['status'],before['body'])!=(after['status'],after['body'])
        print(label,outcome,changed,flush=True)
        rows=db.execute('select status,body from previews').fetchall()
        assert rows==([] if changed else [(after['status'],after['body'])]),(label,outcome)
        assert outcome==('unknown' if label=='untracked time' else 'different' if changed else 'revalidated')
    for mutation in [[insert],[(CONFIG,b"APPLICATION_ROOT='/late'")],[(INDEX,b'Late')]]:
        setup(db,'plain')
        before=render(db,'/',True)
        change(db,[(HELPER,b'{# comment #}'+base[HELPER])])
        peer=sqlite3.connect(run.DBPATH)
        assert guarded(db,before,lambda:change(peer,mutation))=='retry'
        peer.close()
        assert not db.execute('select * from previews').fetchall()
        print('late change refused',str(mutation)[:40],flush=True)
    race(db)
if __name__=='__main__':
    sys.dont_write_bytecode=True
    with tempfile.TemporaryDirectory() as tmp:
        run.DBPATH=str(Path(tmp)/'app.sqlite')
        db=sqlite3.connect(run.DBPATH)
        try:exercise(db)
        finally:db.close()
    assert original()==base
    print('source unchanged')
