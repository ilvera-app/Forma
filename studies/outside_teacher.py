"""Train only on earlier fit decisions and new simulations, before reading new tasks."""
import sys,time,random,warnings
from collections import Counter
import numpy as np
from forma import apprentice as law
from forma.paths import *
from forma.mind import pack
from .outside import TEST,OUT


def made(seed):
    rng=random.Random(seed)
    def num():return rng.randint(-7,12)
    def string():return "".join(rng.choices("AabBc099 _.:,- /",k=rng.randrange(10)))
    def single():return rng.choice("Aa0z._ :")
    def collection():return [num() for i in range(rng.randrange(8))]
    def seq():return [string()for i in range(rng.randrange(5))]
    fields=rng.choice(((num,),(num,num),(string,),(string,single),(string,num),(string,single,single),
                       (collection,),(collection,num),(seq,),(collection,collection),(num,num,num),(string,)))
    args=[[f()for f in fields]for _ in range(13)]
    pool=law.initial(args)
    seen={canonical(col)for _,col,_ in pool}
    for depth in range(rng.choice((1,1,2,2,3))):
        available=list(law.options(pool,len(fields)if depth else 0))
        rng.shuffle(available)
        for t,ix in available:
            observed=law.simulate(t,ix,pool)
            if not observed:continue
            outcomes=observed[1]
            if canonical(outcomes) in seen or len(set(map(canonical,outcomes)))<2:continue
            seen.add(canonical(outcomes));pool.append(observed);break
        else:break
    if len(pool)==len(fields):return None
    return list(zip(args,pool[-1][1]))


def lesson(rows,n):
    visible=rows[:n]
    later=rows[n:]
    options,cost=law.search(visible)
    if len(options)<2 or not later:return
    def accept(t):
        try:return all(law.same(t.call(x),y)for x,y in later)
        except law.ERRORS:return False
    y=[int(accept(t))for t in options]
    return law.represent(options,visible),y


def gather(ix):
    require(sha(TEST/"learn.json")==read(OUT/"data.json")["train"],"Fit pool changed")
    fit=read(TEST/"learn.json")
    x=[];y=[];records=[]
    for j in range(ix,len(fit)+1800,3):
        natural=j<len(fit)
        rows=fit[j][2]if natural else made(880325+j)
        if not rows:continue
        n=2 if natural else 2+j%5
        a=lesson(rows,n)
        if not a:continue
        xx,yy=a
        x.extend(xx);y.extend(yy)
        records.append(dict(j=j,natural=natural,choices=len(yy),positives=sum(yy),source=key(rows)))
    dest=TEST/f"experience-{ix}.npz"
    pack(dest,x=x,y=y)
    print(ix,len(records),len(y),seal(OUT/f"experience-{ix}.json",dict(teacher=sha(__file__),runtime=sha(law.__file__),
                data=sha(dest),lessons=records)),flush=True)


def fit():
    from sklearn.ensemble import ExtraTreesClassifier
    xs=[];ys=[];mass=[];starts=[];files=[];logs=Counter()
    for i in range(3):
        path=TEST/f"experience-{i}.npz"
        meta=read(OUT/f"experience-{i}.json")
        require(sha(path)==meta["data"]and sha(law.__file__)==meta["runtime"]and meta["teacher"]==sha(__file__),"Fit changed")
        files.append(sha(path))
        with np.load(path,allow_pickle=False)as data:
            xs.append(data["x"]);ys.append(data["y"])
        for r in meta["lessons"]:
            starts.append(len(mass));k=r["choices"]
            mass.extend([(4 if r["natural"]else 1)/k]*k)
            logs["actual"if r["natural"]else"generated"]+=1
    x=np.vstack(xs);y=np.concatenate(ys)
    require(len(y)==len(mass),"Different labels")
    weights=np.array(mass)
    # Group-held predictions determine which errors deserve another look.
    oof=np.zeros(len(y))
    groups=np.repeat(np.arange(len(starts)),np.diff(starts+[len(y)]))
    for j in range(4):
        m=groups%4!=j
        first=ExtraTreesClassifier(n_estimators=48,min_samples_leaf=4,random_state=945+j,n_jobs=1)
        first.fit(x[m],y[m],sample_weight=weights[m])
        oof[~m]=first.predict_proba(x[~m])[:,1]
    hard=0
    for a,b in zip(starts,starts[1:]+[len(y)]):
        if y[a:b].max()>y[a+np.argmax(oof[a:b])]:
            weights[a:b]*=1.6;hard+=1
    model=ExtraTreesClassifier(n_estimators=140,min_samples_leaf=3,max_features=.4,random_state=711,n_jobs=1)
    model.fit(x,y,sample_weight=weights)
    f=TEST/"rank.npz"
    law.save_forest(model,f)
    test=law.Forest(f).predict_proba(x)
    require(np.max(abs(test-model.predict_proba(x)))<1e-6,"Invalid export")
    print(logs,hard,seal(OUT/"ranking.json",dict(files=files,teacher=sha(__file__),runtime=sha(law.__file__),
                 counts=logs,examples=len(y),revisited=hard,model=sha(f))))


if __name__=="__main__":
    warnings.simplefilter("ignore")
    if sys.argv[1]=="fit":fit()
    else:gather(int(sys.argv[1]))
