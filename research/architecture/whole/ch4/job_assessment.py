"""Freeze the transfer scores first. Cross-fit a second diagnostic and the popularity control separately."""
from job_view import *
from frontier_inputs import P
from resampling import comparisons
from sklearn.linear_model import LogisticRegression

def lock():
    keys=['frontier.md','frontier_inputs.py','scripts.py','screen.cjs','screen_signals.py','job_view.py',
          'job_assessment.py','jobs.json','signals.json','../resampling.py']
    return {f:sha(ROOT/f)for f in keys}|dict(tables=sha(P/'tables.json'),tests=sha(P/'observations.json'))
def inputs(votes=False):
    suffix=', winner, rater_reported_error'if votes else ''
    result=query('select vote_id,brief_id,rater_id,task_slug,model_a,model_b,brief_public'+suffix+
                 ' from votes join briefs using(brief_id) order by vote_id')
    assert len(result)==360 and len(set(x[0]for x in result))==len(result)
    return result
def paired(a,b):
    valid=a['valid']and b['valid']
    assert a['signals'].keys()==b['signals'].keys()
    def compare(u,v):
        return {k:(u['signals'][k]-v['signals'][k]if valid else 0.) for k in u['signals']}
    pair=compare(a,b)
    reverse=compare(b,a)
    assert all(v==-reverse[k]for k,v in pair.items())
    return pair,(np.array(a['vector'])-np.array(b['vector'])).tolist() if valid else None
def transfer():
    assert load(ROOT/'fdb-lock.json')==lock()
    forecasts=load(P/'observations.json')
    work=[]
    for uid,brief,person,task,left,right,eligible in inputs():
        if not eligible:continue
        one,two=[forecasts[f'outputs/{task}/{item}']for item in (left,right)]
        values,vector=paired(one,two)
        work.append(dict(id=uid,signals=values,vector=vector))
    assert len(work)==120
    put(P/'fixed.json',work)
    put(ROOT/'job-predictions.json',dict(pledge=sha(ROOT/'fdb-lock.json'),forecasts=sha(P/'fixed.json'),n=len(work)))

def controls():
    assert load(ROOT/'fdb-lock.json')==lock()
    assert load(ROOT/'job-predictions.json')==dict(pledge=sha(ROOT/'fdb-lock.json'),forecasts=sha(P/'fixed.json'),n=120)
    fixed={r['id']:r for r in load(P/'fixed.json')}
    counter=[]
    for uid,brief,person,task,left,right,eligible in inputs():
        if not eligible:continue
        # The SQL projection contains only other clients and other people.
        import duckdb
        with duckdb.connect(':memory:',config={'threads':1,'preserve_insertion_order':True})as con:
            con.read_parquet(str(P/'votes.parquet')).create_view('votes')
            subset=con.execute('select vote_id,model_a,model_b,winner from votes where brief_id <> ? and rater_id <> ?',[brief,person]).fetchall()
        counts=defaultdict(lambda:[2.,4.])
        xx=[];yy=[]
        for code,i,j,w in subset:
            assert code!=uid
            if code not in fixed:
                for q in (i,j):
                    counts[q][0]+=int(q==w)
                    counts[q][1]+=1
            else:
                x=fixed[code]['vector']
                if x is None:continue
                xx.extend([x,(-np.array(x)).tolist()])
                yy.extend([int(w==i),int(w==j)])
        def rate(k):return counts[k][0]/counts[k][1]
        baseline=rate(left)-rate(right)
        v=fixed[uid]['vector']
        if v is not None and len(yy)>0:
            model=LogisticRegression(C=.08,fit_intercept=False,max_iter=500,tol=1.e-6).fit(np.array(xx),np.array(yy))
            z=float(model.decision_function([v])[0])
        else:z=0.
        counter.append(dict(id=uid,popular=baseline,crossfit=z,examples=len(yy)//2))
    put(P/'controls.json',counter)
    put(ROOT/'job-controls.json',dict(target=sha(ROOT/'job-predictions.json'),outputs=sha(P/'controls.json')))
def score():
    assert load(ROOT/'fdb-lock.json')==lock()
    assert load(ROOT/'job-predictions.json')==dict(pledge=sha(ROOT/'fdb-lock.json'),forecasts=sha(P/'fixed.json'),n=120)
    assert load(ROOT/'job-controls.json')==dict(target=sha(ROOT/'job-predictions.json'),outputs=sha(P/'controls.json'))
    fixed={r['id']:r for r in load(P/'fixed.json')}
    peers={r['id']:r for r in load(P/'controls.json')}
    rubric={(task,out):[full,shape,design,fit]for task,out,full,shape,design,fit in query(
       'select task_slug,model_id,overall,area_structure,area_visual_craft,area_content_use from rubric_scores')}
    fields=[];people=[];sites=[];errors=[];reality=[]
    for uid,brief,person,task,a,b,eligible,w,iserror in inputs(True):
        if not eligible:continue
        assert w in (a,b)
        row=fixed[uid]
        diag=np.array(rubric[task,a])-np.array(rubric[task,b])
        fields.append(row['signals']|dict(popularity=peers[uid]['popular'],crossfit=peers[uid]['crossfit'],
                    rubric_after=float(diag[0]),craft_after=float(diag[2]),use_after=float(diag[3])))
        people.append(person)
        sites.append(brief)
        errors.append(bool(iserror))
        reality.append(1 if w==a else -1)
    assert len(fields)==len(fixed)==120
    order=np.array(reality)
    pred={k:np.array([r[k]for r in fields])for k in fields[0]}
    assert all(np.isfinite(v).all() for v in pred.values())
    hits={k:.5*(1+np.where(abs(q)<1.e-10,0,np.sign(q))*order) for k,q in pred.items()}
    main=hits['primary']
    best=max(('popularity','convention'),key=lambda k:hits[k].mean())
    combined=dict(**hits,**{'vs_'+k:main-hits[k]for k in ('wrong_brief','craft','popularity','convention','no_brief','crossfit')})
    summaries={}
    for s in sorted(set(sites)):
        mask=np.asarray(sites)==s
        summaries[s]=dict(n=int(mask.sum()),accuracy={k:float(q[mask].mean())for k,q in hits.items()})
    report=dict(method=sha(ROOT/'fdb-lock.json'),controls=sha(ROOT/'job-controls.json'),
           scores=comparisons(combined,sites),by_person=comparisons(combined,people),by_job=summaries,
           n=len(fields),reports_of_error=sum(errors),people=len(set(people)),projects=len(set(sites)),
           best=best,ties={k:int((h==.5).sum())for k,h in hits.items()},
           changed=int((hits['wrong_brief']!=main).sum()),
           numbers=bool(main.mean()>=.70 and (main-hits[best]).mean()>=.10),
           meets_chapter=False)
    print(report['people'],report['projects'],report['reports_of_error'],report['changed'],flush=True)
    print({k:round(v['mean'],4)for k,v in report['scores'].items()},flush=True)
    put(ROOT/'job-results.json',report)
if __name__=='__main__':
    assert __debug__
    for cmd in sys.argv[1:]:
        if cmd=='freeze':put(ROOT/'fdb-lock.json',lock())
        else:{'transfer':transfer,'controls':controls,'audit':score}[cmd]()
