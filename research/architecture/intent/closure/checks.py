"""Adversarial controls. Synthetic votes only test the grader, never count for Gate D."""
import tempfile
from pathlib import Path
from decision import *
import taste
from partner import fixture,options,recommend

def invalid(f):
    try:f()
    except ValueError:return
    raise AssertionError('malformed grade accepted')

def audit_taste():
    with tempfile.TemporaryDirectory() as td:
        folder=Path(td)/'blind'
        path=Path(td)/'source.json'
        rows=[dict(id=str(i),project=str(i%6),kind='visual' if i%2 else 'code',outside_style=i%3==0,
                   brief='synthetic unit test only',alternatives=[f'a{i}',f'b{i}'],
                   model=dict(craft=1,fit=0,liking=int(i>=42)),popularity=int(i>=36),convention=int(i>=30))
              for i in range(60)]
        sample=dict(training_projects=['prior'],model_digest='unit test',cases=rows)
        path.write_bytes(encode(sample))
        lock=taste.freeze(path,folder,123)
        public=load(folder/'blind.json')
        assert all(set(r)=={'token','kind','A','B','brief'} for r in public)
        votes=load(folder/'blank.json')
        invalid(lambda:taste.score(path,folder,votes,lock))
        votes.update(origin='human',reviewer='simulated test of scoring only')
        for v,r in zip(votes['rows'],public):
            v.update(craft='tie',fit='skip',liking='A' if r['A'].startswith('a') else 'B')
        result=taste.score(path,folder,votes,lock)
        assert result['numerical_threshold'] and result['counts']['liking']['correct']==42
        assert result['counts']['craft']['tie']==60 and result['counts']['fit']['skip']==60
        votes['rows'][0]['liking']='tie'
        assert not taste.score(path,folder,votes,lock)['numerical_threshold']
        votes['rows'][0]=votes['rows'][1]
        invalid(lambda:taste.score(path,folder,votes,lock))
        invalid(lambda:taste.score(path,folder,votes,'changed'))
        sample['training_projects']=['2']
        invalid(lambda:taste.prepare(sample,10))
        path.write_bytes(encode(sample))
        invalid(lambda:taste.score(path,folder,votes,lock))

def audit_adversarial():
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        db=root/'local'
        copy_store(M/'connected.sqlite',db)
        j=Journal(db)
        h=j.current
        trials=[
            lambda:j.add('proposal','reader','x',hard=[]),
            lambda:j.add('proposal','reader','x',permission=True),
            lambda:j.add('proposal','reader','x',chosen='other'),
            lambda:j.add('pressure','simulated operator','x',advice={}),
            lambda:j.add('pressure','simulated operator','x',observations=[]),
            lambda:j.add('probe','controlled experiment','x',chosen='other'),
            lambda:j.add('brief','reader','x',case='x',chosen=None),
            lambda:j.add('operator choice','simulated operator','x',chosen='invalid'),
            lambda:j.add('counterevidence','local inspection','x',observations=[]),
            lambda:j.authorize_preview('compact',root)]
        for t in trials:
            reject(t)
            assert j.current==h and j.db.head()==h
        shapes=fixture('code',0)
        spec=options('code',shapes)
        j.add('brief','simulated operator','x',case='x',options=spec,chosen=None,
              preference={'scope':'x'},questions=['unknown'],advice=recommend(spec,'explicit'))
        j.add('operator choice','simulated operator','x',chosen='compact')
        reject(lambda:j.authorize_preview('compact',root))
        j.add('brief','simulated operator','y',case='y',options=spec,chosen=None,
              preference={'scope':'y'},questions=[],advice=recommend(spec,'explicit'))
        reject(lambda:j.add('operator choice','simulated operator','x',chosen='compact'))
        j.add('operator choice','simulated operator','y',chosen='compact')
        cap=j.authorize_preview('compact',root)
        j.add('proposal','reader','x',questions=['unknown'])
        reject(lambda:j.preview(cap,'compact',root,shapes['compact']))
        assert not (root/'preview').exists()
        j.db.close()
if __name__=='__main__':
    audit_taste()
    audit_adversarial()
    print('Grader and state-transition controls passed. No human votes collected.')
