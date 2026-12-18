from exercise import *
with tempfile.TemporaryDirectory() as work:
    folder=Path(work)
    for f in ('memory.sqlite','app.sqlite'):shutil.copyfile(D/f,folder/f)
    db=open_app(folder/'app.sqlite')
    e=attach(db,folder)
    try:
        db.execute('drop trigger watch_post_update')
        app.change(db,["update post set body='missed edit' where id=1"])
        assert result(app.render(db,'/',False))!=e.values['I']
        try:print('after removing update trigger, obsolete page publication:',e.publish('I',e.head))
        except Conflict:print('conflict')
    finally:e.close();db.close()
