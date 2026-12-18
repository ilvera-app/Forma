from exercise import *
from tracker import Missing
def audit():
    with tempfile.TemporaryDirectory() as work:
        folder=Path(work)
        for f in ('memory.sqlite','app.sqlite'):shutil.copyfile(D/f,folder/f)
        db=open_app(folder/'app.sqlite')
        peer=sqlite3.connect(folder/'app.sqlite',timeout=.025)
        e=attach(db,folder)
        try:
            def assert_matches():
                for k,v in routes.items():
                    assert e.values[k]==result(app.render(db,v,False)),k
            assert_matches()
            old=e.head
            app.change(db,[(edit,app.base[edit].replace(b'Edit "',b'Revise "')),(new,app.base[new].replace(b'New Post',b'Draft'))])
            r=e.refresh()
            assert set(r['dirty'])=={'A','C'} and set(r['changed'])&set(routes)=={'A','C'}
            assert_matches()
            print('changes inside inherited blocks updated A and C only; B and F still missing')
            app.change(peer,["update post set body='miss' where id=1"])
            with peer:peer.execute('delete from updates where n=(select max(n) from updates)')
            assert e.publish('I',e.head)=='stale'
            r=e.refresh()
            assert r['gap'] and len(r['dirty'])==5
            assert_matches()
            print('missing final log entry: old result refused and all five rebuilt')
            prior=e.head
            try:e.refresh(lambda:app.change(peer,["update post set body='late writer' where id=1"]))
            except Conflict:pass
            else:raise AssertionError
            assert e.head==prior and e.publish('A',prior)=='stale'
            e.refresh()
            assert_matches()
            print('peer during verification: discarded stale result and recomputed')
            def try_other():
                try:peer.execute("update post set body='blocked' where id=1")
                except sqlite3.OperationalError as ex:
                    assert ex.sqlite_errorcode==sqlite3.SQLITE_BUSY
                    peer.rollback()
                    return
                raise AssertionError
            assert e.publish('I',e.head,try_other)=='saved'
            rival=sqlite3.connect(folder/'memory.sqlite',timeout=.025)
            def try_memory():
                try:rival.execute('begin immediate')
                except sqlite3.OperationalError as ex:
                    assert ex.sqlite_errorcode==sqlite3.SQLITE_BUSY
                    return
                raise AssertionError
            assert e.publish('A',e.head,try_memory)=='saved'
            rival.close()
            assert e.publish('I',old)=='stale'
            print('writer blocked by publication transaction; prior ticket refused')
            assert e.memory.get(e.head,'claim/save')['requires'][0]=='requester'
            assert e.memory.inspect(e.head,'save')['permission'] is None
            previous=e.memory.head('imagination')
            assert not e.memory.inspect(previous,'save')['eligible']
            print('earlier obligations and branch isolation retained')
            # An unsupported external input has no right to reuse a previous result.
            app.service.value='/custom'
            app.change(peer,[(app.CONFIG,b'import temporary_preview_service as service\nAPPLICATION_ROOT=service.value')])
            e.refresh()
            assert all(e.publish(k,e.head)=='unknown' for k in routes)
            assert all(e.values[k] is None for k in groups)
            print('unknown input withheld five results and all dependent groups')
            app.change(peer,[(app.CONFIG,app.RULE)])
            e.refresh()
            assert_matches()
            standby=Checkpoints(folder/'memory.sqlite')
            standby.commit(e.head,'intervening memory change',{'note':'peer'})
            standby.close()
            assert e.publish('A',e.head)=='stale'
            try:e.refresh()
            except Conflict:pass
            else:raise AssertionError
            print('outdated memory writer refused after other commit')
            e.close()
            e=attach(db,folder)
            assert e.publish('I',e.head)=='saved'
            with db:db.execute('drop trigger watch_post_update')
            app.change(db,["update post set body='unreported' where id=1"])
            assert e.publish('I',e.head)=='stale'
            try:e.refresh()
            except Conflict:pass
            else:raise AssertionError
            print('missing observation trigger blocked publication and refresh')
        finally:e.close();db.close();peer.close()
    assert app.original()==app.base
if __name__=='__main__':audit()
