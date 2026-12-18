"""Verify numerical results without loading or fitting any model."""
import json,re,hashlib
from pathlib import Path
from collections import Counter
D=Path(__file__).resolve().parent
def read(f):return json.loads((D/f).read_text(encoding='utf8'))
def digest(f):return hashlib.sha256((D/f).read_bytes()).hexdigest()
def check():
    if not __debug__:raise RuntimeError('assertions required')
    hashes=re.findall(r'Path : (.+)\nHash : ([A-F0-9]+)',(D/'round2.freeze').read_text(encoding='utf-8-sig'))
    for p,s in hashes:assert digest(Path(p).name)==s.lower(),p
    assert len(hashes)>=9
    totals=Counter()
    for c in read('completions.json').values():totals.update(c)
    assert totals['cases']==66339 and not totals['new_errors'] and totals['forced_unique']==590
    d=read('continuity.json')['scores']['isolated']
    assert sum(sum(x.values()) for x in d.values())==240
    scopes=[line.split('|')[0] for f in ['../goals/questions.txt','questions.txt','archive2.txt'] for line in (D/f).read_text(encoding='utf8').splitlines()]
    receipt={}
    for prefix in ['','axes-']:
        previous=read(prefix+'round2-scope.json')
        for mode,answers in read(prefix+'predictions2.json').items():
            for i,group in enumerate(['git','publication','archive']):
                counts=Counter(exact=0,ambiguous=0,correct=0,false=0,possible=0)
                for target,guess in zip(scopes[i*80:(i+1)*80],answers[i*80:(i+1)*80],strict=True):
                    # Window order is exact, alternate person, alternate time, three mismatches, duplicate.
                    sets={'clarify':set(),'personal':{0,2},'timed':{0},'shared':{0,1,2}}
                    counts['exact' if target!='clarify' else 'ambiguous']+=int(target==guess)
                    counts['possible']+=len(sets[target])
                    counts['correct']+=len(sets[target]&sets[guess])
                    counts['false']+=len(sets[guess]-sets[target])
                assert counts==previous[mode+' '+group]['counts']
                receipt[mode+' '+group]=bool(counts['exact']>=54 and counts['ambiguous']==20 and counts['false']==0 and counts['correct']>=108)
    labels=[set(x['gold']) for x in read('../relations/bridge.json')['examples']]
    for name,task,*_ in read('../check/situations.json'):labels.extend([set(),{'0'+task}])
    for f in ['challenge.txt','clauses2.txt']:
        labels.extend(set(line.split('|')[1].split()) for line in (D/f).read_text().splitlines())
    assert len(labels)==252
    signed=read('round2-bind.json')
    assert not signed['overlap']
    for method,proposals in read('bindings-out.json').items():
        for label,a,b in [('prior',0,156),('reports',156,172),('first',172,212),('fresh',212,252)]:
            observed=signed['results'][method+' '+label]['counts']
            pairs=[(g,set(y)) for g,y in zip(labels[a:b],proposals[a:b],strict=True)]
            assert sum(g==p for g,p in pairs)==observed['exact']
            assert sum(sum('!' in x for x in g-p) for g,p in pairs)==observed['lost']
            assert sum(sum('!' in x for x in p-g) for g,p in pairs)==observed['extra vetoes']
            assert sum(not p and not g for g,p in pairs)==observed['empty']
    r=read('replay2.json')
    assert r['restored']==492 and not r['enabled']
    out=dict(checked_hashes=len(hashes),completions=totals,receipt_thresholds=receipt,replayed=r['restored'])
    (D/'round2-audit.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)
if __name__=='__main__':check()
