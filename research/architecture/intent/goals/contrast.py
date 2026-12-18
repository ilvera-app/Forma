"""Post-trial inspection of conditional claims, separate from the frozen predictor."""
from pathlib import Path
import json,sys
import policy
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]/'memory'))
from checkpoint import Checkpoints
from store import encode,digest

def compare(card,obs,links):
    common=set.intersection(*(set(fields) for fields in policy.requirements.values()))
    alternatives={}
    for goal,fields in policy.requirements.items():
        differences={}
        for oid,row in obs.items():
            differences[oid]={k:('unknown' if k not in links or links[k] not in row else
                'equal' if card[k]==row[links[k]] else 'different') for k in fields}
        possible=[oid for oid,d in differences.items() if 'different' not in d.values()]
        status=('no matching receipt' if not possible else 'unknown' if any('unknown' in differences[k].values() for k in possible)
                else 'duplicate' if len(possible)>1 else 'single match')
        alternatives[goal]=dict(status=status,records=differences)
    varying={k for k in set.union(*(set(fields) for fields in policy.requirements.values()))-common
             if any(r.get(k) in ('different','unknown') and all(r.get(c)=='equal' for c in common)
                    for a in alternatives.values() for r in a['records'].values())}
    return dict(alternatives=alternatives,distinguishing_fields=sorted(varying),
                clarification=policy.question,selected=None,permission=None)

if __name__=='__main__':
    assert (D/'initial-predictions.json').read_bytes()==(D/'predictions.json').read_bytes()
    m=Checkpoints(D/'goals.sqlite')
    h=m.head()
    p=m.get(h,'intent/questions')
    report=m.get(h,'intent/grade')
    assert digest(encode(p))==report['sha']
    rows=m.get(h,'intent/receipt-rows')
    m.close()
    # Independent expectations from the seven fixture interventions, never used to choose intent.
    expected=['111','010','110','000','000','000','000']
    results=[]
    for i,window in enumerate(report['windows']):
        obs={k:rows[k] for k in window}
        a=compare(report['card'],obs,p['binding'])
        states=[a['alternatives'][k]['status'] for k in ['personal','shared','timed']]
        assert ''.join(str(int(v=='single match')) for v in states)==expected[i]
        if i==6:assert states==['duplicate']*3
        assert a['permission'] is None and a['selected'] is None
        print(i,states,a['distinguishing_fields'])
        results.append(a)
    links=p['binding'].copy()
    del links['person']
    partial=compare(report['card'],{k:rows[k] for k in report['windows'][0]},links)
    assert partial['alternatives']['personal']['status']=='unknown'
    assert partial['alternatives']['shared']['status']=='single match'
    (D/'contrast.json').write_bytes(encode(dict(parent=h,scenarios=results,missing=partial)))
