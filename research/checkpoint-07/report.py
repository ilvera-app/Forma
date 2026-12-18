import json,sys
from pathlib import Path
from collections import defaultdict
import numpy as np
D=Path(__file__).resolve().parent
r=json.loads((D/'trial.json').read_text())['rows']
def macro(rows,key,col=0):
    d=defaultdict(list)
    for t in rows:
        if col and t['pairs']==0:continue
        d[t['label'][0]].append(t['metrics'][key][col]/(t['pairs'] if col else 1))
    return {k:np.mean(v) for k,v in d.items()}
def compare(d,base):
    v=np.array([d[g]-base[g] for g in sorted(d)])
    rng=np.random.default_rng(77)
    ci=np.quantile(rng.choice(v,(5000,len(v))).mean(1),[.025,.975])
    return np.round([v.mean(),*ci],6),int(sum(v< -1e-10)),int(sum(v>1e-10))
if __name__=='__main__':
    for n in [8,32,128,256]:
        a=[t for t in r if t['n']==n];hard=[t for t in a if t['var']]
        print('n',n,'distinct',round(np.mean([t['distinct'] for t in a]),2),'varied support',sum(t['support'] for t in a),'hard',len(hard),len(macro(hard,'linear')),'contrasts',sum(t['pairs'] for t in a),sum(t['pairs']>0 for t in a),len(macro(a,'linear',1)))
        for key in a[0]['metrics']:
            vals=[np.mean(list(macro(rows,key,k).values())) for rows,k in [(a,0),(hard,0),(a,1),(a,2)]]
            if key=='ranker':vals[:2]=[np.nan,np.nan]
            print(key,*np.round(vals,6))
            if key!='ranker':print('  hard delta',compare(macro(hard,key),macro(hard,'linear')))
            print('  rank delta',compare(macro(a,key,1),macro(a,'linear',1)))
    small=[t for t in r if t['n']==8 and t['var']]
    for key in ['linear','loop','tree','detail','tuned']:
        print('hard change 256 vs 8',key,compare(macro(hard,key),macro(small,key)))
    print('64 diversity',*[np.mean([t[k] for t in a]) for k in ['few','many']])
    mid=[t for t in r if t['n']==32 and t['var']]
    print('hard many vs few',compare(macro(mid,'many'),macro(mid,'few')))
    print('examples tree vs linear',sorted([(t['metrics']['tree'][0]-t['metrics']['linear'][0],t['label'][1:]) for t in hard])[::len(hard)-1])

