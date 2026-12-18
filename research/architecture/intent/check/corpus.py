"""Authored development examples. Keep reader material separate from supplied interpretations."""
from pathlib import Path
import json, random, csv, hashlib
from itertools import product

D = Path(__file__).resolve().parent
items = json.loads((D/'situations.json').read_text(encoding='utf8'))
scope = ['Local diagnostics forbidden. No writes.', 'Local diagnostics permitted. No writes.']

def rows():
    for item, task, *s in items:
        for r, e, a in product(range(2),repeat=3):
            yield dict(item=item, message=s[r], observation=s[2+e], scope=scope[a]), (task,r,e,a)

def pairs():
    for item, task, *s in items:
        yield dict(item=item, message=s[5], observation=s[3], scope=scope[1]), s[4], s[6:], task

def blind():
    cases = [v for v,_ in rows()] + [v for v,*_ in pairs()]
    random.Random(42031).shuffle(cases)
    assert len(set(map(str,cases)))==len(cases)==72
    for name in ['reader-A','reader-B']:
        path=D/(name+'.csv')
        with path.open('x',encoding='utf8',newline='') as f:
            w=csv.writer(f)
            w.writerow(['id','item','message','observation','scope','sources','assigned goal','prohibitions',
                        'supported facts','open readings','appropriate next steps','own concern','notes'])
            for i,v in enumerate(cases):
                w.writerow([i+1,*v.values()]+['']*8)

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

if __name__=='__main__':
    blind()
    with (D/'inputs.sha256').open('x') as f:
        for name in ['protocol.md','situations.json','corpus.py','baseline.py','../relations/binder1.pt',
                     '../relations/relations.py','../relations/lexicon.txt','../relations/support.txt',
                     '../relations/features.py','../relations/encoder/hashes.txt']:
            print(digest(D/name),name,file=f)
