from run import HistGradientBoostingClassifier,threadpool_limits
from forward import *

def features(q,old,training):
    queries=[lex(sanitize(t)) for _,t,_ in q]
    texts=[lex(sanitize(t)) for _,t,*_ in old]
    files=[paths(r[3]) for r in old]
    allfiles=sorted(set(f for group in files for f in group))
    if old:
        # Fixed hashing, no fitted corpus statistics.
        s=overlap(texts,queries)
        c=overlap([lex(sanitize(r[3])) for r in old],queries)
        b=overlap([lex(sanitize(' '.join(json.loads(r[4])))) for r in old],queries)
        d=overlap([lex(f) for f in allfiles],queries)
    result=[]
    fileid={k:i for i,k in enumerate(allfiles)}
    for i,(ident,_,date) in enumerate(q):
        index=defaultdict(list)
        for j,r in enumerate(old):
            if (date-r[2]).days>=90 and texts[j]!=queries[i]:
                for f in files[j]:index[f].append(j)
        labels=sorted(index)
        gold=set(files[i]) if training else set()
        if training and not gold.intersection(labels):continue
        if not labels:
            result.append((ident,[],None,None))
            continue
        def row(f):
            ix=index[f]
            a=s[i,ix];p=c[i,ix];t=b[i,ix]
            return [d[i,fileid[f]],len(ix),a.max(),p.max(),(a+p).max(),a.mean(),p.mean(),
                    t.max(),(a+p+t).max(),(p+t).max(),t.mean()]
        x=np.array([row(f) for f in labels],dtype=np.float32)
        x=np.stack((x,x/(x.max(0,keepdims=True)+1e-6)),axis=2).reshape(len(x),-1)
        result.append((ident,labels,x,np.array([k in gold for k in labels])))
    return result

def run_fusion():
    db=reader()
    repos=[r[0] for r in db.execute('select distinct repo from verified order by repo').fetchall()]
    train={};test={}
    for repo in repos:
        q=db.execute('select instance_id,problem_statement,cast(created_at as timestamp) from verified where repo=? order by instance_id',[repo]).fetchall()
        old=db.execute("""select instance_id,problem_statement,cast(created_at as timestamp),patch,FAIL_TO_PASS
              from historical where repo=? and instance_id not in (select instance_id from verified)
              order by created_at,instance_id""",[repo]).fetchall()
        train[repo]=features([row[:3] for row in old],old,True)
        test[repo]=features(q,old,False)
    db.close()
    controls=json.loads((D/'forward-predictions.json').read_text())
    by_id={r['id']:r for r in controls}
    output=[]
    for repo in repos:
        tasks=[r for k in train if k!=repo for r in train[k]]
        x=np.vstack([r[2] for r in tasks])
        y=np.concatenate([r[3] for r in tasks])
        weights=np.concatenate([np.where(z,1/z.sum(),1/max(1,len(z)-z.sum())) for _,_,_,z in tasks])
        block=[dict(id=k,repo=repo,prior=by_id[k]['prior'],available=files,predictions={}) for k,files,_,_ in test[repo]]
        for name,w in [('path_frequency',4),('with_code',14),('combined',22)]:
            model=HistGradientBoostingClassifier(max_iter=45,max_leaf_nodes=12,max_bins=63,min_samples_leaf=18,
                learning_rate=.13,early_stopping=False,random_state=4417,l2_regularization=.3)
            model.fit(x[:,:w],y,sample_weight=weights)
            for rec,(key,labels,values,_) in zip(block,test[repo]):
                assert labels==by_id[key]['available']
                chosen=[]
                if labels:
                    scores=model.decision_function(values[:,:w])
                    chosen=[labels[j] for j in np.argsort(-scores,kind='stable')[:5]]
                rec['predictions'][name]=chosen
        output.extend(block)
        print(repo,len(tasks),flush=True)
    file=D/'fusion-predictions.json'
    file.write_text(json.dumps(output))
    sha=hashlib.sha256(file.read_bytes()).hexdigest()
    rows=json.loads(file.read_bytes())
    db=reader()
    truth={key:set(paths(diff)) for key,diff in db.execute('select instance_id,patch from verified').fetchall()}
    db.close()
    assert len(rows)==len(truth)==500 and all(truth.values())
    result={}
    for repo in repos+['all']:
        cases=[r for r in rows if r['repo']==repo or repo=='all']
        d=dict(n=len(cases),reachable=sum(bool(set(r['available'])&truth[r['id']]) for r in cases))
        for k in ['path','path_frequency','with_code','combined']:
            d[k]=[sum(bool(set((by_id[r['id']] if k=='path' else r)['predictions'][k][:n])&truth[r['id']]) for r in cases) for n in (1,5)]
        result[repo]=d
    total=result.pop('all')
    assert total['path']==[120,212] and total['reachable']==344
    macro={k:[round(float(np.mean([d[k][j]/d['n'] for d in result.values()])),4) for j in (0,1)]
           for k in rows[0]['predictions']}
    passed=total['combined'][1]>max(total[k][1] for k in ['path','path_frequency','with_code'])
    report=dict(total=total,macro=macro,projects=result,digest=sha,passed=passed)
    (D/'fusion.json').write_text(json.dumps(report,indent=2))
    print(total,macro,passed)
if __name__=='__main__':
    for line in (D/'fusion.sha256').read_text(encoding='utf-8-sig').splitlines():
        name,sha=line.split()
        assert hashlib.sha256((D/name).read_bytes()).hexdigest()==sha.lower()
    with threadpool_limits(limits=2):run_fusion()
