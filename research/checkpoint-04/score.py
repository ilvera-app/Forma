"""Input values keep their archive type tags. No name or output is a feature."""
from pathlib import Path
import collections,json,random,time,sys,os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
from sklearn.tree import DecisionTreeClassifier
D=Path(__file__).resolve().parent
def read(folder):
    return [json.loads(l) for l in (folder/'observations.jsonl').read_text().splitlines()]
def records(r,cs):
    return [(v,c['ctx'],y) for c in cs for v,y in zip(r['pool'],c['ys'])]
def fit(data,cols,branch=True):
    # Candidate outputs are literals, copies and constant affixes around a single field.
    votes=collections.Counter()
    for v,x,y in data:
        if y is None:continue
        for j in cols:
            z=v if j==-1 else x[j]
            if z is None:continue
            if z==y:votes[j,'','',False]+=1
            elif len(z)>1 and z[1:] in y[1:]:
                a,_,b=y[1:].partition(z[1:])
                votes[j,y[0]+a,b,True]+=1
        votes[-2,y,'',False]+=1
    rule=max(votes,key=lambda k:(votes[k],k[0]!=-2,not k[3]),default=(-2,None,'',False))
    j,a,b,strip=rule
    branches={}
    if branch and -1 in cols and votes[rule]<sum(y is not None for v,x,y in data):
        for val in dict.fromkeys(v for v,x,y in data):
            branches[val]=fit([t for t in data if t[0]==val],cols,False)
    def predict(v,x):
        if v in branches:return branches[v](v,x)
        if j==-2:return a
        z=v if j==-1 else x[j]
        return None if z is None else a+z[int(strip):]+b
    return predict
def choose(data,cols):
    n=2*(len(data)//3)
    def score(j):
        f=fit(data[:n],[-1,j])
        hits=sum(y is not None and f(v,x)==y for v,x,y in data[n:])
        groups=collections.defaultdict(collections.Counter)
        for v,x,y in data:
            if y is not None:groups[v,x[j]][y]+=1
        return hits,sum(max(c.values()) for c in groups.values())
    return max(cols,key=score)
def features(v,x,cols):
    out=[]
    for a in [v]+[x[j] for j in cols]:
        out.extend([int(a is None),len(a or ''),int(a==v),int(a and a.startswith('s') or 0)])
    return out
def main():
    rows=read(D);old=read(D.parent/'checkpoint-02')
    # Connected families through package, scope or normalized function body.
    sys.path.insert(0,str(D.parent/'checkpoint-02'))
    import importlib.util
    spec=importlib.util.spec_from_file_location('cp2',sys.path[0]+'/score.py')
    cp2=importlib.util.module_from_spec(spec);spec.loader.exec_module(cp2)
    groups=cp2.groups(rows+old);known=set(groups[len(rows):])
    rng=random.Random(920)
    stats=collections.defaultdict(collections.Counter);choices=collections.Counter()
    costs=collections.Counter(); examples={}; macro=collections.defaultdict(lambda:collections.defaultdict(list))
    for r,g in zip(rows,groups):
        tr=[c for c in r['calls'] if c['i']<24];te=[c for c in r['calls'] if c['i']>=24]
        if not te:continue
        data=records(r,tr);known_y={y for v,x,y in data}
        cols=[j for j in range(len(tr[0]['ctx'])) if len({c['ctx'][j] for c in tr})>1] or [0]
        t=time.perf_counter();sel=choose(data,cols);costs['selection']+=time.perf_counter()-t
        choices['sites']+=1;choices['multiple']+=len(cols)>1;choices['prior' if sel>1 else str(sel)]+=1
        choices['fresh']+=int(g not in known)
        perm=list(range(len(te)));rng.shuffle(perm)
        models={'replacement':[-1],'input':[0],'both':[-1,0],'all':[-1]+cols,'chosen':[-1,sel],'random':[-1,rng.choice(cols)],'shuffled':[-1,sel]}
        t=time.perf_counter()
        train=[(features(v,c['ctx'],cols),int(y!=c['y'])) for c in tr for v,y in zip(r['pool'],c['ys']) if y is not None]
        tree=DecisionTreeClassifier(max_depth=5,min_samples_leaf=2,random_state=8)
        if train:
            tree.fit(*zip(*train))
            probs=tree.predict_proba([features(v,x,cols) for v,x,y in records(r,te)])
            pred=(probs[:,-1]*tree.classes_[-1]).reshape(len(te),-1)
        costs['tree']+=time.perf_counter()-t
        costs['reference']+=sum(c['ns'] for c in te)*1e-9
        forecasts={}
        for name,fields in models.items():
            t=time.perf_counter()
            f=fit(data,fields)
            forecasts[name]=[[f(v,te[perm[i]]['ctx'] if name=='shuffled' else c['ctx']) for v in r['pool']] for i,c in enumerate(te)]
            costs[name]+=time.perf_counter()-t
        for i,c in enumerate(te):
            for start in range(0,len(r['pool']),2):
                yy=c['ys'][start:start+2];vs=r['pool'][start:start+2]
                if len(yy)<2:continue
                regime='fresh' if start else 'seen'
                # The tree predictions are indexed separately below.
                flags=[y!=c['y'] for y in yy]
                valid=None not in yy
                scopes=[regime]
                if len(cols)>1:scopes.append(regime+'-multi')
                if g not in known:scopes.append(regime+'-family')
                if c['ctx'][1] not in vs:scopes.append(regime+'-double')
                for name in list(models)+['tree']:
                    if name=='tree':
                        pp=[None,None]
                        scores=pred[i,start:start+2] if train else [.5,.5]
                    else:
                        pp=forecasts[name][i][start:start+2]
                        scores=[.5 if p is None else float(p!=c['y']) for p in pp]
                    hit=sum(y is not None and p==y for p,y in zip(pp,yy))
                    change=sum(y is not None and s!=.5 and (s>.5)==b for s,b,y in zip(scores,flags,yy))
                    contrast=valid and flags[0]!=flags[1]
                    delta=(scores[0]-scores[1])*(int(flags[0])-int(flags[1]))
                    rank=(1 if delta>0 else 0 if delta<0 else .5) if contrast else 0
                    if contrast:macro[regime,name][g].append(rank)
                    for tag in scopes:
                        stats[tag,name].update(n=2,hit=hit,change=change,missing=yy.count(None),contrast=int(contrast),rank=rank,ties=int(contrast and not delta),answered=sum(s!=.5 for s in scores),novel=sum(y is not None and y not in known_y for y in yy),novelhit=sum(y is not None and y not in known_y and p==y for p,y in zip(pp,yy)))
                if valid and start and len(cols)>1:
                    a,b=[forecasts[m][i][start:start+2] for m in ['chosen','both']]
                    key='gain' if a==yy and b!=yy else 'loss' if a!=yy and b==yy else 'miss' if a!=yy and contrast else None
                    if key and key not in examples:examples[key]=(r['pkg'],r['name'],r['id'],sel,c['ctx'],vs,yy,a,b)
    print('choices',choices,'timing',costs)
    for k,s in sorted(stats.items()):
        m=macro.get(k,{})
        print(*k, 'exact',s['hit'],s['n'],'change',s['change'],'answered',s['answered'],'unsupported',s['missing'],'novel',s['novelhit'],s['novel'],'rank',s['rank'],s['contrast'],'ties',s['ties'],'family',len(m),round(sum(sum(z)/len(z) for z in m.values())/len(m),4) if m else '-')
    print(ascii(examples))
if __name__=='__main__':main()

