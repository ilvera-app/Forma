from loop import *
from pathlib import Path
import json,time,sys,random
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import GroupKFold
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'checkpoint-05'))
from evaluate import read,groups
def features(x,u,v):
    # Fixed scaling and no output features. Type tags are available to all readers.
    out=[]
    for z in [x,u,v]:
        out.extend([np.log1p(len(z)-1)/3,float(z.startswith('s')),float(z.startswith('n')),float(len(z)==1)])
    for a,b in [(x,u),(x,v),(u,v)]:
        out.extend([float(a==b),float(len(a)==len(b)),float(a[0]==b[0]),float(a[1:2]==b[1:2]),float(a[-1:]==b[-1:])])
    # Remove constant type bits of x and u==v by design.
    return np.delete(out,[1,2,22])
def cases(r,used,part):
    result=[]
    for c in r['calls']:
        if part=='fit' and c['i']>=32 or part=='judge' and c['i']<32:continue
        x,u=c['ctx'][:2]
        for j,(v,y) in enumerate(zip(r['pool'],c['ys'])):
            if part=='fit' and j>=8:continue
            if y is None or v==u or v in used:continue
            result.append((x,u,v,int(y!=c['y']),c['i']))
    return result
def xy(rows):
    return np.array([features(x,u,v) for x,u,v,_,_ in rows]),np.array([y for _,_,_,y,_ in rows],float)
def prepare():
    rows=read();rep=[json.loads(l) for l in (D.parent/'checkpoint-05/repeat.jsonl').read_text().splitlines()]
    later={(r['id'],r['site']):r for r in rep}
    rng=random.Random(606)
    jobs=[]
    for r,g in zip(rows,groups(rows+rep)):
        t=later.get((r['id'],r['site']))
        if not t:continue
        assert t['key']==r['key']
        pool=cases(r,set(),'fit')
        if len(pool)<16:continue
        rng.shuffle(pool);support=pool[:32];used={a[2] for a in support}
        test=cases(t,used,'test')
        if len(test)<8:continue
        judge=cases(r,used,'judge')
        a,b=xy(support);u,v=xy(test)
        te=Task(str(g),a,b,u,v,True)
        te.ids=[z[-1] for z in test]
        te.label=(r['pkg'],r['name'],r['id'],r['site'])
        val=Task(str(g),a,b,*xy(judge),True) if len(judge)>=8 else None
        jobs.append((te,val))
    return jobs
def rank(t,p):
    total=ties=points=0
    by=defaultdict(list)
    for i,y,z in zip(t.ids,t.truth,p):by[i].append((y,z))
    for group in by.values():
        pos=[z for y,z in group if y];neg=[z for y,z in group if not y]
        for a in pos:
            for b in neg:
                total+=1
                if abs(a-b)<1e-10:ties+=1;points+=.5
                elif a>b:points+=1
    return [total,ties,points]
def main():
    tick=time.perf_counter();jobs=prepare();gs=[t.group for t,_ in jobs]
    indices=[idx for _,idx in GroupKFold(5).split(gs,groups=gs)]
    print('sites families',len(gs),len(set(gs)),'changed total',sum(t.truth.sum() for t,_ in jobs),sum(len(t.truth) for t,_ in jobs),flush=True)
    records=[];logs=[]
    for fold in range(5):
        tr=[jobs[i][0] for k,idx in enumerate(indices) if k not in [fold,(fold+1)%5] for i in idx]
        val=[jobs[i][1] for i in indices[(fold+1)%5] if jobs[i][1] is not None]
        te=[jobs[i][0] for i in indices[fold]]
        assert not {t.group for t in te}.intersection(t.group for t in tr+val)
        # Proposal uses support only. No second-grid measurements enter training.
        models,h=variants(tr,val,fold+606)
        logs.append(h);print(fold,len(tr),len(val),len(te),'kept',models['learned'].shape[1],flush=True)
        for t in te:
            tree=DecisionTreeClassifier(max_depth=5,min_samples_leaf=2,random_state=606).fit(t.x,t.y)
            p={k:predict(t,w) for k,w in models.items()}
            p['tree']=tree.predict_proba(t.test)[:,-1]*tree.classes_[-1]
            p['rate']=np.full(len(t.truth),t.y.mean())
            results={k:[float(np.mean((v-t.truth)**2)),int(((v>=.5)==t.truth).sum()),*rank(t,v)] for k,v in p.items()}
            records.append(dict(site=t.label,group=t.group,fold=fold,results=results))
    macro={}
    for name in records[0]['results']:
        by=defaultdict(list)
        for r in records:by[r['group']].append(r['results'][name][0])
        score=np.array([np.mean(by[g]) for g in sorted(by)])
        macro[name]=score
        total=np.sum([r['results'][name] for r in records],axis=0)
        diff=score-macro['linear']
        print(name,round(score.mean(),7),'better worse',sum(diff< -1e-10),sum(diff>1e-10),'correct pairs ties points',total[1:])
    (D/'software.json').write_text(json.dumps(dict(history=logs,records=records),default=bool))
    print('seconds',round(time.perf_counter()-tick,2))
if __name__=='__main__':main()

