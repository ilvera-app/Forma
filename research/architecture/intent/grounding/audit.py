"""Check recorded ranks and compute repository-level paired intervals."""
from fetch import D
import numpy as np
import json
from collections import Counter

def metrics():
    table=json.loads((D/'projects.json').read_text())
    rows=json.loads((D/'predictions.json').read_text())
    assert len({r['id'] for r in rows})==len(rows)==499
    by_id={r['id']:r for r in rows}
    keys=list(rows[0]['predictions'])
    for row in rows:
        for name,(top,rank,tie) in row['predictions'].items():
            assert by_id[top]['repo']==row['repo']
            assert (top==row['id'])==(rank==1)
            assert 1<=rank<=table[row['repo']]['n']
    for repo,v in table.items():
        subset=[r for r in rows if r['repo']==repo]
        assert len(subset)==v['n']
        for k in keys:
            assert sum(x['predictions'][k][1]==1 for x in subset)==v['scores'][k]['one']
            assert sum(x['predictions'][k][1]<=3 for x in subset)==v['scores'][k]['three']
    sizes=np.array([v['n'] for v in table.values()])
    plans=np.random.default_rng(4417).integers(0,len(sizes),(10000,len(sizes)))
    def count(k,field='one'):return np.array([v['scores'][k][field] for v in table.values()])
    output={}
    for k in keys:
        exact=count(k)
        delta=count('grounded')-exact
        sample=delta[plans].sum(1)/sizes[plans].sum(1)
        low,high=np.quantile(sample,[.025,.975])
        output[k]=dict(one=int(exact.sum()),three=int(count(k,'three').sum()),ties=int(count(k,'ties').sum()),
            macro=round(float((exact/sizes).mean()),4),big=int(exact[sizes>=10].sum()),
            delta_points=round(100*delta.sum()/sizes.sum(),3),interval=[round(float(t*100),3) for t in (low,high)],
            wins=int((delta>0).sum()),losses=int((delta<0).sum()))
        print(k,output[k])
    pair={k:sum(v['pair'][k] for v in table.values()) for k in ('title','pooled','residual','given')}
    control=sum(r['tests']==r['control'] for r in rows)
    passed=(output['grounded']['one']>=.75*499 and all(output[k]['delta_points']>=5 and output[k]['interval'][0]>0
        for k in ('code','rotated')) and output['code']['wins']>len(table)/2)
    print(pair,'same count control',control,'gate',passed)
    data=dict(n=499,big_n=int(sizes[sizes>=10].sum()),paired=pair,methods=output,control=control,passed=bool(passed))
    (D/'summary.json').write_text(json.dumps(data,indent=2))
    return data

if __name__=='__main__':metrics()
