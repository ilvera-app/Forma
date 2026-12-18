"""Audit without importing learner modules or running training."""
import hashlib,json,re
from pathlib import Path
from collections import Counter
D=Path(__file__).resolve().parent
def read(name):return json.loads((D/name).read_text(encoding='utf8'))
def sha(n):return hashlib.sha256((D/n).read_bytes()).hexdigest()
def check():
    if not __debug__:raise RuntimeError('assertions required')
    hashes={}
    for path in ('freeze.txt','second.freeze'):
        for entry in (D/path).read_text().splitlines():
            val,name=entry.split()
            hashes[name]=val
    for f in ('doubt.freeze','tradeoff.freeze'):
        for path,val in re.findall(r'Path : (.+)\nHash : ([A-F0-9]+)',(D/f).read_text(encoding='utf-8-sig')):
            hashes[Path(path).name]=val.lower()
    for name,value in hashes.items():assert sha(name)==value,name
    assert len(hashes)>=48 and sha('predictions.json')==read('results.json')['hash']
    receipt={}
    for i,(name,path) in enumerate(zip(['git','publication','archive','mail','tags','followup'],
                ['../goals/questions.txt','../repair/questions.txt','../repair/archive2.txt','mail.txt','tags.txt','followup.txt'])):
        labels=[s.split('|')[0] for s in (D/path).read_text(encoding='utf8').splitlines()]
        assert sorted(Counter(labels).values())==[20]*4
        c=Counter(exact=0,ambiguous=0,correct=0,false=0,possible=0,withheld_clear=0,false_prompts=0)
        if i<5:
            pred=[r['before'] if r['score']<.25 else 'clarify' for r in read('criterion-predictions.json')[80*i:80*i+80]]
            expected=read('tradeoff-results.json')['old'][name]['0.25']['counts']
        else:
            pred=[r['candidate'] for r in read('followup-predictions.json')]
            expected=read('tradeoff-results.json')['new']['candidate']['counts']
        for k,(g,y) in enumerate(zip(pred,labels,strict=True)):
            allowed={'clarify':set(),'timed':{0},'personal':{0,2},'shared':{0,1,2}}
            c['ambiguous' if y=='clarify' else 'exact']+=int(y==g)
            c['withheld_clear']+=int(y!='clarify' and g=='clarify')
            c['correct']+=len(allowed[y]&allowed[g])
            c['false']+=len(allowed[g]-allowed[y])
            c['possible']+=len(allowed[y])
            c['false_prompts']+=int(bool(allowed[g]-allowed[y]))
        assert c==expected
        receipt[name]=dict(c)
    decisions=read('second-predictions.json')[80:]
    obs=read('review-evidence.json')
    labels=[set(x['gold']) for x in read('../relations/bridge.json')['examples']]
    for name,task,*_ in read('../check/situations.json'):labels.extend([set(),{'0'+task}])
    for f in ['../repair/challenge.txt','../repair/clauses2.txt','../repair/link_cases.txt','guards.txt','limits.txt']:
        labels.extend(set(line.split('|')[-2].split()) for line in (D/f).read_text().splitlines())
    signed={}
    for group,sl in [('prior',slice(312)),('first',slice(372,None)),('second',slice(312,372))]:
        c=Counter(lost=0,reversed=0,exact=0,extra_veto=0)
        for p,review,y in zip(decisions[sl],obs[sl],labels[sl],strict=True):
            assert not review['authorized'] and review['permission'] is None
            assert p['authority'] is None and set(p['previous'])<=set(p['candidate'])
            got=set(p['candidate'])
            c['exact']+=int(got==y)
            c['lost']+=sum('!' in z for z in y-got)
            c['reversed']+=sum('!' in z and z.replace('!','') in got for z in y-got)
            c['extra_veto']+=sum('!' in z for z in got-y)
        expected=read('second-results.json')['limits']['first' if group=='first' else 'new']['candidate']['regression' if group=='prior' else 'fresh']['counts']
        assert all(expected[k]==v for k,v in c.items())
        signed[group]=c
    test=read('ledger-results.json')
    assert sum(sum(c.values()) for c in test['completions'].values())==66339
    assert all(x['confirmed'] is None and x['permission'] is None for x in test['conditional'])
    assert read('continuity.json')['scores']==read('../repair/continuity.json')['scores']
    shadow=read('shadow.json')
    assert shadow['equivalent'] and shadow['matched']==912 and shadow['steps']==1178
    summary=dict(pinned=len(hashes),receipt=receipt,signed=signed,shadow=shadow,
                 blocked=['fresh receipt failures','lost and extra prohibitions','independent human judgments and taste'],release=False)
    (D/'audit.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))
if __name__=='__main__':check()
