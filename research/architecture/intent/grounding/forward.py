"""Temporal diagnostic. No label access in prediction code."""
from data import *
from compare import lex
from sklearn.feature_extraction.text import HashingVectorizer
from collections import defaultdict,Counter
import numpy as np
from datetime import datetime
import re

def paths(diff):
    return sorted(set(re.findall(r'^diff --git a/(.+?) b/',diff,re.MULTILINE))|
                  set(re.findall(r'^diff --git a/.+? b/(.+?)\s*$',diff,re.MULTILINE)))

def overlap(texts,queries):
    out=0.
    for analyzer,ranges in [('word',(1,2)),('char_wb',(3,5))]:
        vec=HashingVectorizer(analyzer=analyzer,ngram_range=ranges,n_features=2**20,dtype=np.float32)
        out=out+(vec.transform(queries)@vec.transform(texts).T).toarray()*.5
    return out

def predict():
    db=reader()
    records=[]
    for repo, in db.execute('select distinct repo from verified order by repo').fetchall():
        q=db.execute('select instance_id,problem_statement,cast(created_at as timestamp) from verified where repo=? order by instance_id',[repo]).fetchall()
        old=db.execute("""select instance_id,problem_statement,cast(created_at as timestamp),patch,FAIL_TO_PASS
             from historical where repo=? and instance_id not in (select instance_id from verified)
             order by created_at,instance_id""",[repo]).fetchall()
        query=[lex(sanitize(t)) for _,t,_ in q]
        texts=[lex(sanitize(t)) for _,t,*_ in old]
        files=[paths(row[3]) for row in old]
        allfiles=sorted(set(f for group in files for f in group))
        if old:
            sim=overlap(texts,query)
            code=overlap([lex(sanitize(r[3])) for r in old],query)
            behavior=overlap([lex(sanitize(' '.join(json.loads(r[4])))) for r in old],query)
            lookup=overlap([lex(f) for f in allfiles],query)
        for i,(ident,_,date) in enumerate(q):
            earlier=[j for j,r in enumerate(old) if (date-r[2]).days>=90 and texts[j]!=query[i]]
            index=defaultdict(list)
            for j in earlier:
                for f in files[j]:index[f].append(j)
            rotation=dict(zip(earlier,earlier[1:]+earlier[:1]))
            scores={}
            for f,members in index.items():
                scores[f]=dict(frequency=len(members),path=lookup[i,allfiles.index(f)],
                    language=max(sim[i,j] for j in members),
                    code=max(sim[i,j]+code[i,j] for j in members),
                    linked=max(sim[i,j]+code[i,j]+behavior[i,j] for j in members),
                    rotated=max(sim[i,j]+code[i,j]+behavior[i,rotation[j]] for j in members))
            answers={k:sorted(index,key=lambda f:(-scores[f][k],f))[:5]
                    for k in ('frequency','path','language','code','linked','rotated')}
            records.append(dict(id=ident,repo=repo,prior=len(earlier),available=sorted(index),
                                predictions=answers,permission=None))
    db.close()
    assert len(records)==500
    p=D/'forward-predictions.json'
    p.write_text(json.dumps(records))
    return hashlib.sha256(p.read_bytes()).hexdigest()

def grade(sha):
    p=D/'forward-predictions.json'
    assert hashlib.sha256(p.read_bytes()).hexdigest()==sha
    rows=json.loads(p.read_bytes())
    db=reader()
    gold={key:set(paths(diff)) for key,diff in db.execute('select instance_id,patch from verified').fetchall()}
    db.close()
    assert len(gold)==500 and all(gold.values())
    report={}
    for repo in sorted(set(r['repo'] for r in rows))+['all']:
        cases=[r for r in rows if r['repo']==repo or repo=='all']
        d=dict(n=len(cases),history=sum(bool(r['prior']) for r in cases),
            reachable=sum(bool(set(r['available'])&gold[r['id']]) for r in cases))
        for k in cases[0]['predictions']:
            d[k]=[sum(bool(set(r['predictions'][k][:n])&gold[r['id']]) for r in cases) for n in (1,5)]
        report[repo]=d
    total=report.pop('all')
    macro={k:[round(float(np.mean([d[k][j]/d['n'] for d in report.values()])),4) for j in (0,1)]
           for k in rows[0]['predictions']}
    diff=Counter()
    for r in rows:
        def hit(k):return bool(set(r['predictions'][k])&gold[r['id']])
        diff['helped']+=int(hit('linked') and not hit('code'))
        diff['hurt']+=int(hit('code') and not hit('linked'))
    passed=all(total['linked'][j]>total[k][j] for j in (0,1) for k in ('code','language')) and total['linked'][1]>total['rotated'][1]
    result=dict(total=total,macro=macro,top_five_changes=diff,projects=report,digest=sha,passed=passed)
    (D/'forward.json').write_text(json.dumps(result,indent=2))
    print(total,macro,diff,passed)
if __name__=='__main__':
    for line in (D/'forward.sha256').read_text(encoding='utf-8-sig').splitlines():
        name,sha=line.split()
        assert hashlib.sha256((D/name).read_bytes()).hexdigest()==sha.lower()
    grade(predict())
