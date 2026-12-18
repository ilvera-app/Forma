"""Supplementary equal-information text baselines. No training or label feedback."""
from data import *
from compare import *
from run import ranks
from collections import Counter
import json

def main():
    db=reader()
    rows=db.execute('select repo,instance_id,problem_statement,patch,test_patch,FAIL_TO_PASS from verified order by repo,md5(instance_id || \'4417\')').fetchall()
    db.close()
    counts=Counter()
    split={}
    for repo in sorted(set(r[0] for r in rows)):
        bank=[(k,lex(sanitize(q)),lex(sanitize(c)),lex(sanitize(t)),lex(sanitize(' '.join(json.loads(f)))))
              for r,k,q,c,t,f in rows if r==repo]
        if len(bank)<2:continue
        n=len(bank)
        goals=[r[1] for r in bank]
        split[repo]={}
        for name,ids in [('code',[2]),('outcome',[4]),('both',[2,4]),('tests',[2,3,4])]:
            text=[' '.join(r[i] for i in ids) for r in bank]
            x=views(text,goals,True)
            estimates=baseline({'code':x})
            for k,s in estimates.items():
                hit=int((ranks(s)[:,0]==np.arange(n)).sum())
                key=name+'_'+k
                counts[key]+=hit
                split[repo][key]=hit
    priors=json.loads((D/'summary.json').read_text())['methods']
    assert all(counts['code_'+k]==priors[k]['one'] for k in ('cosine','char','bm25','rank_mean'))
    (D/'controls.json').write_text(json.dumps(dict(totals=counts,projects=split),indent=2))
    print(counts)
if __name__=='__main__':main()
