from fixture import *
from tracker import Tracker,install,Conflict,clock
import shutil,subprocess
groups={'editing':['A','B','F'],'writing':['editing','C'],'project':['I','writing']}
def attach(db,folder):
    return Tracker(folder/'memory.sqlite',db,routes,groups,lambda path:app.render(db,path,True))
def worker(folder,begin,end):
    db=open_app(folder/'app.sqlite')
    if not begin:
        shutil.copyfile(D.parent/'scale/sample.sqlite',folder/'memory.sqlite')
        initialize(db)
        install(db)
        reports=[]
    else:reports=json.loads((folder/'events.json').read_text())
    t=start()
    engine=attach(db,folder)
    cost=ms(t)
    print('open',begin,round(cost,2),'ms',flush=True)
    try:
        for i in range(begin,end):
            name,ops=([('initial',[])]+schedule())[i]
            old=engine.head
            app.change(db,ops)
            if i:assert engine.publish('I',old)=='stale'
            t=start()
            _,all_dirty,scan,_=engine._screen(True)
            scan_time=ms(t)
            t=start()
            _,target,_,_=engine._screen(False)
            indexed=ms(t)
            t=start()
            update=engine.refresh()
            latency=ms(t)
            assert target==all_dirty==set(update['dirty']),(name,target,all_dirty)
            assert engine.publish('I',old)=='stale'
            for k in routes:
                assert engine.publish(k,engine.head)=='saved',(k,engine.views[k]['unsupported'])
                status,body=db.execute('select status,body from previews order by rowid desc limit 1').fetchone()
                assert [status,digest(body)]==engine.values[k]
            if i==7:
                assert 'file|'+preferred in engine.views['I']['reads']
                assert 'file|'+fallback not in engine.views['I']['reads']
            if i==8:assert not update['dirty']
            reports.append(dict(step=i,name=name,answers=engine.values.copy(),info=update,scan=scan_time,lookup=indexed,cost=latency,peak=peak(),open_ms=cost if i==begin else None))
            print(i,name,'rechecked',''.join(update['dirty']) or '-','changed',','.join(update['changed']) or '-',flush=True)
        (folder/'events.json').write_text(json.dumps(reports,indent=1))
    finally:engine.close();db.close()
def main():
    with tempfile.TemporaryDirectory() as work:
        folder=Path(work)
        for begin,end in [(0,8),(8,25)]:
            subprocess.run([sys.executable,'-B',__file__,work,str(begin),str(end)],check=True)
        for f in ('events.json','memory.sqlite','app.sqlite'):
            shutil.copyfile(folder/f,D/f)
    assert app.original()==app.base
if __name__=='__main__':
    if len(sys.argv)>1:worker(Path(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]))
    else:main()
