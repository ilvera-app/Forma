"""Post-trial error analysis, not a learned guarantee. No grades enter consensus."""
from pathlib import Path
import json
from collections import Counter
D=Path(__file__).parent
def read(name):return json.loads((D/name).read_text())
def as_set(edges):
    return {str(i)+('!' if v==2 else '')+task for i,task,v,*_ in edges}
def conflict(values):
    return any('!' in edge and edge.replace('!','') in values for edge in values)

def review(variants):
    # No utterance can authorize anything. Omitted restrictions remain possible.
    certain=set.intersection(*variants)
    candidates=set.union(*variants)
    return dict(shared=sorted(certain),disputed=sorted(candidates-certain),
                conflict=conflict(candidates),agreement=certain==candidates and not conflict(candidates),
                active=False,permission=None)

if __name__=='__main__':
    bridge=read('bridge.json')['examples']
    masked=read('mask-edges.json')
    summary={};out=[]
    for k in ('whole','boundary','masked','all'):
        c=Counter()
        for row in bridge:
            cohort={'mask.txt':'fresh','trial.txt':'initial','transfer.txt':'follow'}[row['file']]
            first=set(row['before'])
            seg=set(row['after'])
            other=as_set(masked[cohort]['masked'][row['index']])
            variants=dict(whole=[first],boundary=[first,seg],masked=[first,other],all=[first,seg,other])
            decision=review(variants[k])
            if k=='all':out.append(dict(file=row['file'],index=row['index'],**decision))
            gold=set(row['gold'])
            c['review']+=int(not decision['agreement'])
            if decision['agreement']:
                c['agreement']+=1
                c['exact']+=int(first==gold)
                c['lost']+=sum(e.endswith('!edit') and e not in first for e in gold)
                c['reversed']+=sum(e.endswith('!edit') and e.replace('!','') in first for e in gold)
        summary[k]=dict(c)
    print(summary)
    (D/'review.json').write_text(json.dumps(dict(summary=summary,records=out),indent=2))
