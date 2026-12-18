"""Lossless import of the existing Chapter 3 demonstration. Keep original IDs."""
from bench import *
import shutil
def migrate(source,output):
    src=Memory(source)
    with tempfile.TemporaryDirectory() as temp:
        path=Path(temp)/'sample.sqlite'
        dst=Checkpoints(path,True,interval=128)
        artifacts=[b for k,b in src.db.execute('select * from blobs') if digest(b)==k]
        assert len(artifacts)==src.db.execute('select count(*) from blobs').fetchone()[0]
        for branch,head in src.db.execute("select * from heads order by branch='main' desc"):
            for h,b,reason,writes in src.events(head):
                if b!=branch:continue
                parent=src.db.execute('select parent from events where id=?',(h,)).fetchone()[0]
                if not dst.db.execute('select id from heads where branch=?',(branch,)).fetchone():dst.fork(branch,parent)
                data={k:json.loads(src.bytes(v)) for k,v in writes.items()}
                assert dst.commit(parent,reason,data,branch,artifacts)==h
                artifacts=[]
            assert dst.head(branch)==head
        dst.close()
        dst=Checkpoints(path)
        assert dst.interval==128
        for b,h in src.db.execute('select * from heads'):
            for event,*_ in src.events(h):
                dst.cache.clear()
                assert dst.load(event)==src.load(event,full=True)
        for k,b in src.db.execute('select * from blobs'):assert dst.bytes(k)==b
        assert dst.db.execute('pragma integrity_check').fetchone()[0]=='ok'
        print('sample',dst.db.execute('select count(*) from events').fetchone()[0],'events including imagination,',
              dst.db.execute('select count(*) from snapshots').fetchone()[0],'checkpoint,',path.stat().st_size,'bytes')
        dst.close()
        shutil.copyfile(path,output)
    src.close()
if __name__=='__main__':migrate(D.parent/'memory.sqlite',D/'sample.sqlite')

