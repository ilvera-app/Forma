"""Check proposal provenance, preserve it in memory, and produce the second replay."""
from focus import *
sys.path.insert(0,str(D.parents[2]/'memory'))
from checkpoint import Checkpoints
from review import copy_store

def read(name):return json.loads((D/name).read_text())
def main():
    lock=read('focus-lock.json')
    assert digest((D/'focus-predictions.json').read_bytes())==lock['sha']
    grades={g['id']:g for g in read('focus-grades.json')}
    info={r['id']:r for folder in (cache,D/'unseen') for manifest in folder.glob('*.json')
          for r in json.loads(manifest.read_text())['records']}
    assert len(info)==len(grades)==800
    cohorts={r[1]:k for k,rows in [('python',requests()),('transfer',fresh()),('extra',holdout())] for r in rows}
    missed={r['id']:r['archive_miss'] for r in read('grades.json')}
    cases=[]
    notes={}
    for guess in read('focus-predictions.json'):
        key=guess['id']
        r=grades[key]
        struct=info[key]
        raw,paths,oids,sha=load_case(key)
        assert sha==guess['commit']==struct['commit']
        for k,ids in guess['ranks'].items():
            assert len(ids)==len(set(ids))<=10
            expected=next((i+1 for i,j in enumerate(ids) if paths[j] in r['gold']),11)
            assert expected==r['ranks'][k]
        top={k:[paths[j] for j in v[:5]] for k,v in guess['ranks'].items()}
        notes['intent/passage/'+key]=dict(snapshot=sha,source=struct['source'],project=guess['project'],
            index=struct['index'],ranked={k:[[paths[j],oids[j]] for j in v] for k,v in guess['ranks'].items()},
            authority=None,active=False)
        cases.append(dict(id=key,project=r['repo'],cohort=cohorts[key],archive_miss=missed.get(key),
            base=sha,size=len(paths),paths=top,gold=r['gold'],ranks=r['ranks']))
    with tempfile.TemporaryDirectory() as work:
        path=Path(work)/'copy'
        copy_store(D/'current.sqlite',path)
        m=Checkpoints(path)
        h=m.commit(m.head(),'alternative file readers',notes)
        h2=m.commit(h,'separate passage evaluation',{'intent/passage-grade':grades})
        m.close()
        m=Checkpoints(path)
        assert 'intent/passage-grade' not in m.load(h)
        assert m.head()==h2 and m.get(h2,'intent/passage-grade')==grades
        assert all(m.get(h,k)==r for k,r in notes.items()) and not m.get(h2,'intent/release')['enabled']
        m.close()
        copy_store(path,D/'focus.sqlite')
    template=(D/'replay.html').read_text(encoding='utf8')
    pre=template.split('const data=')[0]
    post=template.split('const el=id=>')[1]
    pre=pre.replace('<option value="transfer">','<option value="extra">Fresh test · 23 new repositories</option><option value="transfer">').replace('CHAPTER 4 · REPLAY','CHAPTER 4 · LOCAL EVIDENCE')
    pre=pre.replace('The learned readers train on other projects. The history control moves the same signals to different files. The date-based extension is available only in the Python cohort.',
        'The local reader examines a shortlist of files. The shortlist control uses the same candidates without the new local features. The history variant adds 31 first-parent changes where available.')
    post=post.replace("const labels={"+post.split("const labels={")[1].split('};')[0]+"};",
        "const labels={bm25:'Source BM25',source:'First learned reader',recent:'First + history',same_list:'Shortlist control',passage:'Local evidence',passage_recent:'Local + history'};")
    post=post.replace("id==='source'","id==='passage'").replace('r.ranks.source<=k,b=r.ranks.recent<=k','r.ranks.passage<=k,b=r.ranks.passage_recent<=k').replace("['bm25','source','recent']","['source','passage','passage_recent']")
    pre=pre.replace('Learned source beat BM25','Local beat BM25').replace('BM25 beat learned source','BM25 beat local')
    (D/'focus.html').write_text(pre+'const data='+json.dumps(cases).replace('<','\\u003c')+';\nconst el=id=>'+post,encoding='utf8')
    print('All 800 rankings rechecked and restored.')
if __name__=='__main__':main()
