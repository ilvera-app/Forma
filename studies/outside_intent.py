from collections import defaultdict, Counter
import sys
import numpy as np
from forma import identify
from forma.apprentice import Forest,save_forest
from forma.paths import *
from .outside_words import strings
from .outside import TEST,OUT


def descriptors(part):
    record=read(OUT/("words-"+part+".json"))
    def measure(t):
        f=TEST/"sensors"/(key(t)+".json")
        require(sha(f)==record["signals"][key(t)],"Different sensor output")
        return read(f)
    return measure


def table(rows,part):
    f=descriptors(part)
    names=[];texts=[];nemb=[];temb=[];indices=[]
    for i,(name,desc)in enumerate(rows):
        normal,short,full=strings(name,desc)
        names.append(name);nemb.append(f(normal))
        for t in (short,full):
            texts.append(t);temb.append(f(t));indices.append(i)
    return names,texts,np.asarray(nemb,dtype="f"),np.asarray(temb,dtype="f"),np.array(indices)


def fit():
    from sklearn.ensemble import ExtraTreesClassifier
    require(sha(TEST/"learn.json")==read(OUT/"data.json")["train"],"Fit group changed")
    rows=[(a,b)for a,b,c in read(TEST/"learn.json")]
    names,texts,nv,tv,idx=table(rows,"learn")
    h,scores=identify.compare(names,texts,nv,tv)
    rng=np.random.default_rng(3491)
    x=[];y=[];group=[]
    for i,j in enumerate(idx):
        pool=set([int(j),*rng.integers(0,len(names),size=10).tolist()])
        for s in scores.values():pool.update(np.argsort(-s[i])[:7].tolist())
        for loc in sorted(pool):
            x.append(h[i,loc]);y.append(names[loc]==names[j]);group.append(i)
    x=np.array(x);y=np.array(y,dtype=int);group=np.asarray(group)
    def model(seed):return ExtraTreesClassifier(n_estimators=96,min_samples_leaf=6,max_features=.65,
                                                  random_state=seed,n_jobs=1)
    # Challenge a student on different groups and place extra weight on confusable negatives.
    w=np.ones(len(x))
    for j in range(3):
        reserved=group//2%3==j
        m=model(337+j).fit(x[~reserved],y[~reserved])
        miss=np.abs(y[reserved]-m.predict_proba(x[reserved])[:,1])
        w[reserved]+=.8*miss
    predictor=model(22).fit(x,y,sample_weight=w)
    f=TEST/"intent.npz"
    save_forest(predictor,f)
    require(np.max(abs(Forest(f).predict_proba(x[:300])-predictor.predict_proba(x[:300])))<1e-6,"Export changed")
    print(seal(OUT/"intent-model.json",dict(code=sha(__file__),runtime=sha(identify.__file__),
        model=sha(f),fit_count=len(names),examples=len(y),source=sha(TEST/"learn.json"))))


def predict():
    fixed=read(OUT/"intent-model.json")
    f=TEST/"intent.npz"
    require(sha(f)==fixed["model"]and fixed["runtime"]==sha(identify.__file__),"Frozen learner changed")
    model=Forest(f)
    require(sha(TEST/"roles.json")==read(OUT/"data.json")["roles"],"Changed evidence")
    groups=defaultdict(list)
    for project,a,b in read(TEST/"roles.json"):groups[project].append((a,b))
    results={}
    for project,source in groups.items():
        labels,texts,nv,tv,idx=table(source,"roles")
        order=sorted(range(len(labels)),key=lambda i:key(labels[i]))
        names=[labels[i]for i in order]
        guesses=identify.rank(names,texts,nv[order],tv,model)
        results[project]={}
        for tag,z in guesses.items():
            results[project][tag]=[[names[k]for k in np.argsort(-v,kind="stable")[:5]]for v in z]
        print(project,len(labels),flush=True)
    print(seal(OUT/"intent-sealed.json",dict(predictions=seal(TEST/"guesses.json",results),
       sensor=sha(OUT/"words-roles.json"),code=sha(__file__),frozen=sha(OUT/"intent-model.json"))))


def grade():
    pin=read(OUT/"intent-sealed.json")
    require(pin["predictions"]==sha(TEST/"guesses.json"),"Changed choices")
    results=read(TEST/"guesses.json")
    groups=defaultdict(list)
    for project,a,b in read(TEST/"roles.json"):groups[project].append((a,b))
    counts=defaultdict(Counter)
    details={}
    for project,items in groups.items():
        details[project]={}
        for method,choices in results[project].items():
            total=Counter()
            for j,(label,desc)in enumerate(items):
                _,short,full=strings(label,desc)
                x,y=choices[j*2:j*2+2]
                joint=x[0]==y[0]==label
                total.update(n=1,full=y[0]==label,short=x[0]==label,top5=label in y,both=joint,stable=x[0]==y[0])
                if short!=full:total.update(changed=1,consistent=x[0]==y[0],correct=joint)
            details[project][method]=total
            counts[method].update(total)
    print(dict(counts))
    print(seal(OUT/"intent.json",dict(policy=sha(OUT/"intent-sealed.json"),counts=counts,projects=details)))


if __name__=="__main__":{"fit":fit,"predict":predict,"grade":grade}[sys.argv[1]]()
