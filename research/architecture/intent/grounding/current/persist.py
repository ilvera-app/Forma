"""Link the proposals to their snapshots before adding audit data in a separate event."""
from rank import *
sys.path.insert(0,str(D.parents[2]/'memory'))
from checkpoint import Checkpoints
from review import copy_store
from store import encode
def persist():
    check_freeze()
    base=json.loads((D/'lock.json').read_text())
    assert digest((D/'predictions.json').read_bytes())==base['sha']
    proposals=json.loads((D/'predictions.json').read_text())
    grades=json.loads((D/'grades.json').read_text())
    meta={r['id']:r for path in cache.glob('*.json') for r in json.loads(path.read_text())['records']}
    assert len(meta)==len(grades)==len(proposals)==702
    with tempfile.TemporaryDirectory() as work:
        path=Path(work)/'copy'
        copy_store(D.parent/'grounding.sqlite',path)
        m=Checkpoints(path)
        root=m.head()
        records={'intent/localize/'+r['id']:dict(observation=meta[r['id']],proposal=r,active=False,permission=None)
                 for r in proposals}
        h=m.commit(root,'current-source ranked suggestions',records)
        h2=m.commit(h,'separate localization scores',{'intent/localization-audit':grades})
        m.close()
        m=Checkpoints(path)
        assert m.head()==h2 and 'intent/localization-audit' not in m.load(h)
        assert m.get(h2,'intent/localization-audit')==grades
        assert all(m.get(h,k)==v for k,v in records.items())
        assert not m.get(h2,'intent/release')['enabled']
        m.close()
        copy_store(path,D/'current.sqlite')
    print('Reloaded 702 proposals. Grade isolation and no permission verified.')
if __name__=='__main__':persist()
