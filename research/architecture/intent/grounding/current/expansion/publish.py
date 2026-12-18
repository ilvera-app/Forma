"""Check review paths against the prior snapshot, save references, generate offline decisions."""
from graph import *
import tempfile
sys.path.insert(0,str(ROOT.parents[3]/'memory'))
from checkpoint import Checkpoints
from review import copy_store
from store import encode
def load(n):return json.loads((ROOT/n).read_text())
def build():
    assert digest((ROOT/'proposals.json').read_bytes())==load('lock.json')['sha']
    assert digest((ROOT/'hybrid-proposals.json').read_bytes())==(ROOT/'hybrid-lock.txt').read_text()
    paired=load('hybrid-proposals.json')
    assert digest((ROOT/'protect-proposals.json').read_bytes())==load('protect-results.json')['digest']
    protected=load('protect-proposals.json')
    grades={r['id']:r for r in load('../focus-grades.json')}
    current={r['id']:r for r in load('grades.json')}
    notes={};cases=[]
    for r in load('proposals.json'):
        k=r['id']
        _,names,oids,h=load_case(k)
        assert h==r['commit']
        gold=set(grades[k]['gold'])
        base=r['answers']['10']['baseline']
        assert r['seed']==base[0]
        allids=set()
        budgets={}
        for b,ans in r['answers'].items():
            for method,ids in ans.items():
                assert sum(names[j] in gold for j in ids)==current[k]['answers'][b][method]['found']
            budgets[b]=dict(ans,**{key:ids[:int(b)] for key,ids in paired[k].items()})
            if b=='10':
                assert all(ids[:5]==base[:5] for ids in protected[k].values())
                budgets[b].update(protected[k])
            for ids in budgets[b].values():
                assert len(set(ids))==len(ids)==int(b) and ids[:2]==base[:2]
                allids.update(ids)
        paths={str(i):names[i] for i in sorted(allids)}
        notes['intent/expansion/'+k]=dict(parent=h,seed=r['seed'],budgets=budgets,
                 paths=paths,oids={str(i):oids[i] for i in sorted(allids)},active=False,permission=None)
        cases.append(dict(id=k,repo=r['repo'],base=h,group=current[k]['cohort'],paths=paths,
                          plans=budgets,targets=sorted(gold),unreachable=current[k]['unreachable']))
    assert len(notes)==len(cases)==800
    with tempfile.TemporaryDirectory() as work:
        path=Path(work)/'db'
        copy_store(ROOT.parent/'focus.sqlite',path)
        m=Checkpoints(path)
        root=m.head()
        h=m.commit(root,'candidate paths from pre-fix relationships',notes)
        end=m.commit(h,'separate expansion metrics',{'intent/expansion-audit':load('report.json'),
                       'intent/query-expansion-audit':load('hybrid-report.json')})
        m.close()
        m=Checkpoints(path)
        assert all(m.get(h,k)==v for k,v in notes.items())
        assert 'intent/expansion-audit' not in m.load(h)
        assert m.head()==end and not m.get(end,'intent/release')['enabled']
        m.close()
        copy_store(path,ROOT/'expansion.sqlite')
    page=(ROOT/'viewer.html').read_text(encoding='utf8')
    (ROOT/'replay.html').write_text(page.replace('=DATA;','='+json.dumps(cases).replace('<','\\u003c')+';'),encoding='utf8')
    print('Reopened',len(notes),'candidate sets with permissions disabled.')
if __name__=='__main__':build()
