"""Fit from training briefs and Arena only. Save predictions, models, comparator definitions and hashes."""
from inputs import D,RAW,read,sha
from preference import array,fit,margin,structural,vector,distance,code_signals
import numpy as np
from collections import Counter
import json,warnings
warnings.filterwarnings('ignore', category=SyntaxWarning)
FILES=['protocol.md','partition.py','inputs.py','sites.py','preference.py','fit.py','score.py','partition.json',
       'sources.json','model.json','forecasts.json','raw/site-features.json','raw/learn.json','raw/unmarked.json',
       'raw/sealed.json','raw/rubric_scores.parquet']
def locks():
    return {f:sha(D/f) for f in FILES}


def load_values():
    hashes=json.loads((D/'partition.json').read_text())['partition']
    for name in ('learn.json','unmarked.json'):
        assert hashes[name]==sha(RAW/name)
    training,released=[json.loads((RAW/file).read_text()) for file in ('learn.json','unmarked.json')]
    assert all('label' not in r and 'winner' not in r for r in released)
    raw={(r['task'],r['model']):r['features'] for r in json.loads((RAW/'site-features.json').read_text())}
    rubric={(r['task_slug'],r['model_id']):r for r in read('rubric_scores')}
    assert set(raw)==set(rubric)
    return training,released,raw,rubric


def visual(site,key,raw,rubric):
    r=rubric[site,key]
    dimensions={k:v/100 for k,v in r.items() if k.startswith('dim_')}
    assert len(dimensions)==9
    return vector(raw[site,key]),vector(dimensions),r


def learn(training,raw,rubric):
    # No prompt, project ID, provider name, code, rater ID or label at prediction time
    # beyond the candidate and the brief. Popularity alone receives builder identity.
    code=training['code']
    a=[structural(r['a'],r['prompt']) for r in code]
    b=[structural(r['b'],r['prompt']) for r in code]
    lang=fit(array(a),array(b),[r['label'] for r in code])
    vis=training['visual']
    left=[visual(r['project'],r['a'],raw,rubric) for r in vis]
    right=[visual(r['project'],r['b'],raw,rubric) for r in vis]
    site_models=[fit(np.stack([z[k] for z in left]),np.stack([z[k] for z in right]),
                     [r['label'] for r in vis],reg=.025) for k in (0,1)]
    wins=Counter(r['a'] if r['label'] else r['b'] for r in vis)
    total=Counter(model for r in vis for model in (r['a'],r['b']))
    popularity={name:(wins[name]+2)/(n+4) for name,n in total.items()}
    return dict(code=lang,style=site_models[0],assisted=site_models[1],popularity=popularity,
                code_keys=sorted(a[0]),visual_keys=sorted(next(iter(raw.values()))),
                training_sites=sorted(set(r['project'] for r in vis)))


def code_values(m,r):
    a=structural(r['a'],r['prompt'])
    b=structural(r['b'],r['prompt'])
    left,right=vector(a),vector(b)
    lang=m['code']
    popularity=distance(lang,right,lang['winner'])-distance(lang,left,lang['winner'])
    convention=distance(lang,right,lang['norm'])-distance(lang,left,lang['norm'])
    return dict(model=margin(lang,left,right),popularity=popularity,convention=convention,
                length=a['length']-b['length'],parse=a['parse']-b['parse'],**code_signals(a,b))


def web_values(m,r,raw,rubric):
    project=r['project']
    assert project not in m['training_sites']
    a,d,x=visual(project,r['a'],raw,rubric)
    b,e,y=visual(project,r['b'],raw,rubric)
    peers=[vector(v) for (p,_),v in raw.items() if p==project]
    craft=[v['area_visual_craft'] for (p,_),v in rubric.items() if p==project]
    center=np.median(np.stack(peers),axis=0)
    distances=[distance(m['style'],row,center) for row in peers]
    da=distance(m['style'],a,center)
    db=distance(m['style'],b,center)
    outside=any(s>np.median(distances) and v['area_visual_craft']>np.median(craft) for s,v in ((da,x),(db,y)))
    return dict(model=margin(m['style'],a,b),
                popularity=m['popularity'].get(r['a'],.5)-m['popularity'].get(r['b'],.5),
                convention=db-da,assisted=margin(m['assisted'],d,e),
                rubric=(x['overall']-y['overall'])/100,craft=(x['area_visual_craft']-y['area_visual_craft'])/100,
                fit=(x['area_content_use']-y['area_content_use'])/100),bool(outside)


def run():
    assert __debug__
    training,released,raw,rubric=load_values()
    m=learn(training,raw,rubric)
    pred=[]
    for r in released:
        flipped={**r,'a':r['b'],'b':r['a']}
        if r['kind']=='code':
            scores=code_values(m,r)
            reverse=code_values(m,flipped)
            outside=False
        else:
            scores,outside=web_values(m,r,raw,rubric)
            reverse,other=web_values(m,flipped,raw,rubric)
            assert outside==other
        assert all(abs(v+reverse[k])<1.e-9 and np.isfinite(v) for k,v in scores.items())
        pred.append(dict(id=r['id'],kind=r['kind'],project=r['project'],outside=outside,scores=scores))
    assert len(set(r['id'] for r in pred))==len(pred)==205
    with (D/'model.json').open('x') as out:json.dump(m,out,sort_keys=True,indent=2)
    with (D/'forecasts.json').open('x') as out:json.dump(pred,out,sort_keys=True,indent=1)
    with (D/'locked.json').open('x') as out:json.dump(locks(),out,indent=2)
    print('Locked',len(pred),'predictions. Swapping the pair reversed every directional score.')
    print('Strong atypical comparisons, proxy',sum(r['outside'] for r in pred))


if __name__=='__main__':run()
