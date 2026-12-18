"""Freeze the proposed choices without creating any human response. Do not execute third-party code."""
from supply import *
import sysconfig,shutil
import numpy as np
from collections import Counter
import code_people as learn
from scipy.linalg import solve
from machine import Local,words,unit
from frontier_inputs import P,query
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
sys.path.insert(0,str(ROOT/'participant'))
from more import STUDIES,verify_local
I=ROOT.parents[1]/'intent'
sys.path.insert(0,str(I/'review'))
import packet
TRIAL=CACHE/'pilot'
LIB=Path(sysconfig.get_paths()['stdlib'])
REFERENCE=['statistics','calendar','copy','textwrap','pathlib','fractions','heapq','difflib','dataclasses',
           'queue','enum','functools','bisect','csv','operator','string','types','contextlib']
def pin():
    files=['stimuli.py','packet_plan.md','review-plan.md','participant/cases.py','participant/more.py','code_people.py',
         'machine.py','jobs-review.json','../../intent/review/packet.py','../../intent/closure/taste.py','../../intent/relations/encoder/hashes.txt']
    values={k:sha(ROOT/k) for k in files}
    values.update({k:sha(LIB/(k+'.py')) for k in REFERENCE})
    values['stimuli']=sha(P/'unrated.json')
    values['web_sensor']=sha(P/'observations-review.json')
    values['external']=sha(P/'tables.json')
    values['code_input']=sha(learn.ZIP)
    return values
def choose(scores,a,b):
    if not np.isfinite(scores[[a,b]]).all():raise ValueError('invalid prediction')
    return int(scores[b]>scores[a])
def code_trials():
    checked=verify_local()
    ratings,(fit,dev,test),languages,stamps,features,groups,side,info=learn.catalog()
    candidates=[text for x in STUDIES for text in x['choices']]
    controls=[x['style'] for x in STUDIES]
    signatures=[learn.signature(s)for s in candidates]
    assert not {x[0]for x in signatures}.intersection(x[0]for x in stamps)
    measures=[learn.features(s)for s in candidates]
    indices=np.arange(len(stamps))
    k,_=learn.support_kernels(features+measures,stamps+signatures,indices)
    y=ratings[fit]
    masks=y>0
    rel=learn.center(y,masks).sum(0)/masks.sum(0)
    prior=k[len(stamps):,:len(stamps)]@solve(k[:len(stamps),:len(stamps)]+.35*np.eye(len(stamps)),rel,assume_a='pos')
    # Reference snippets stay outside the model. Fit the analogue of a local idiom frequency table.
    stdlib=[(LIB/(k+'.py')).read_text(encoding='utf8')for k in REFERENCE]
    ngrams=TfidfVectorizer(analyzer='char',ngram_range=(3,5),sublinear_tf=True,min_df=1)
    matrix=ngrams.fit_transform([learn.signature(s)[1] for s in stdlib])
    forms=ngrams.transform([x[1] for x in signatures])
    frequency=np.asarray((forms@matrix.T).mean(1)).reshape(-1)
    brief=ngrams.transform([learn.signature(s)[1] for s in controls for _ in range(2)])
    convention=forms.multiply(brief).sum(1).A1
    sensor=Local()
    embed=lambda text:unit(sensor.encode(words(text)).mean(0))
    fit_to=np.array([embed(x['brief'])@embed(code) for x in STUDIES for code in x['choices']])
    scale=lambda p:(p-p.mean())/max(p.std(),.00001)
    opinion=.8*scale(prior)+.2*scale(fit_to)
    result=[]
    for j,item in enumerate(STUDIES):
        a,b=j*2,j*2+1
        question=item['context']+'\n\n'+item['brief']+'\n\nA local example\n'+item['style']+'\n\nUse Python 3.12. Assume the displayed standard library names are imported.'
        result.append(dict(id=f'python-{j+1}',project='module/'+item['job'],kind='code',brief=question,
            outside_style=False,alternatives=item['choices'],model={name:choose(p,a,b) for name,p in [('craft',prior),('fit',fit_to),('liking',opinion)]},
            popularity=choose(frequency,a,b),convention=choose(convention,a,b)))
    return result,checked

def websites():
    scores=load(P/'observations-review.json')
    assert load(ROOT/'jobs-review.json')['data']==sha(P/'observations-review.json')
    table=load(P/'unrated.json')
    assert not set(scores)&set(load(P/'observations.json'))
    briefs=dict(query('select task_slug,instruction from briefs where brief_public'))
    prior=query('select model_a,model_b,winner from votes join briefs using(brief_id) where not brief_public')
    freq=Counter();won=Counter()
    for a,b,y in prior:
        assert y in (a,b)
        won[y]+=1
        freq.update([a,b])
    ranking=lambda x:(won[x]+2)/(freq[x]+4)
    output=TRIAL/'images'
    output.mkdir(exist_ok=True,parents=True)
    outcomes={}
    result=[]
    for group,models in sorted(table.items()):
        paths=['outputs/'+group+'/'+m for m in models]
        assert all(scores[p]['valid']for p in paths)
        votes=[scores[p]['signals'] for p in paths]
        def vec(key):return np.array([s[key] for s in votes])
        outside=int(np.argmin(vec('convention')))
        names=[]
        for path in paths:
            descriptor=scores[path]
            identity=hashbytes(('independent-pilot1|'+path).encode())[:20]
            names.append(identity+'.png')
            filenames=[identity+'.png',identity+'-phone.png']
            sources={}
            for key,local in zip(descriptor['views'],filenames,strict=True):
                original=P/'screens'/(key+'.png')
                assert sha(original)==load(P/'screens'/(key+'.json'))['image']
                if not (output/local).exists():shutil.copyfile(original,output/local)
                assert sha(output/local)==sha(original)
                sources[local]=sha(original)
            outcomes[names[-1]]=dict(path=path,files=sources)
        for j in range(3):
            vote=lambda k:choose(vec(k),j,j+1)
            prompt='Compare the opening screens on desktop and phone against the client direction below. Judge visible achievements only. Mark a tie or skip when the available evidence is insufficient.\n\n'+briefs[group]
            result.append(dict(id=f'preview-{len(result)+1}',project='site/'+group,kind='visual',brief=prompt,
                 outside_style=outside in (j,j+1),alternatives=names[j:j+2],
                 model=dict(craft=vote('craft'),fit=vote('fit'),liking=vote('primary')),
                 popularity=choose(np.array([ranking(x)for x in models]),j,j+1),convention=vote('convention')))
    assert len(result)==36 and len(outcomes)==48
    put(TRIAL/'assets.json',outcomes)
    return result

def freeze():
    TRIAL.mkdir(exist_ok=True,parents=True)
    put(ROOT/'pilot-model.json',pin())
    code,checks=code_trials()
    visual=websites()
    cases=code+visual
    path=TRIAL/'cohort.json'
    body=dict(model_digest=sha(ROOT/'pilot-model.json'),training_projects=['Dorn study','Lab in the Wild study'],
              cases=cases)
    put(path,body)
    ballot=TRIAL/'ballot'
    if not ballot.exists():lock=packet.freeze(path,TRIAL/'images',ballot)
    else:
        lock=sha(ballot/'receipts.json')
        assert load(ballot/'private.json')['source']==sha(path)
    assert all(sha(ballot/'public'/k)==v for k,v in load(ballot/'receipts.json')['files'].items())
    record=dict(cohort=sha(path),cases=len(cases),unique_projects=len({r['project'] for r in cases}),observed=checks,receipt=lock,
         visual=sha(TRIAL/'assets.json'),policy=sha(ROOT/'pilot-model.json'),public=sha(ballot/'public/blind.json'),
         ratings_generated=0,provenance_verified=False,eligible_for_release=False)
    put(ROOT/'pilot-lock.json',record)
    print(record,flush=True)
if __name__=='__main__':
    assert __debug__
    freeze()
