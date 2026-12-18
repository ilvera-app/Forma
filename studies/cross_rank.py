"""Separate intent transfer to entire unfamiliar libraries. No held outcomes feed fitting."""
from .cross_descriptions import *
from forma import identify
from forma.apprentice import Forest,save_forest
from collections import Counter,defaultdict
import numpy as np


def data(group):
    file=CROSS/(group+".json")
    require(sha(file)==read(RESULT/"sources.json")["groups"][group]["file"],"Changed split")
    samples=read(file)
    signals=read(CROSS/(group+"-sensors.json"))
    names=[];texts=[];nemb=[];temb=[]
    for name,doc,_ in samples:
        normal,short,full=strings(snake(name),doc)
        names.append(snake(name));nemb.append(signals[key(normal)])
        for t in (short,full):
            texts.append(t);temb.append(signals[key(t)])
    return names,texts,np.array(nemb,dtype="f"),np.array(temb,dtype="f")


def fit():
    from sklearn.ensemble import ExtraTreesClassifier
    names=set()
    rows=[];labels=[];groups=[]
    for project in LEARN:
        candidates,doc,nv,tv=data(project)
        names.update(norm(s)for s in candidates)
        h,base=identify.compare(candidates,doc,nv,tv)
        rng=np.random.default_rng(328)
        for i in range(len(doc)):
            # One correct target, semantic look-alikes, common names and ordinary alternatives.
            indices=set([i//2,*rng.integers(0,len(candidates),size=10).tolist()])
            for a in base.values():indices.update(np.argsort(-a[i])[:8].tolist())
            for j in sorted(indices):
                rows.append(h[i,j]);labels.append(j==i//2);groups.append(project)
    x=np.asarray(rows); y=np.asarray(labels,dtype=int); d=np.asarray(groups)
    def learner(seed):
        return ExtraTreesClassifier(n_estimators=96,min_samples_leaf=6,max_features=.65,random_state=seed,n_jobs=1)
    w=np.ones(len(y))
    for j,k in enumerate(LEARN):
        m=d!=k
        p=learner(771+j).fit(x[m],y[m]).predict_proba(x[~m])[:,1]
        w[~m]+=.8*abs(y[~m]-p)
    model=learner(188).fit(x,y,sample_weight=w)
    f=CROSS/"intent.npz"
    save_forest(model,f)
    require(np.max(abs(Forest(f).predict_proba(x[:400])-model.predict_proba(x[:400])))<1e-6,"Serialization")
    print(seal(RESULT/"intent-training.json",dict(code=sha(__file__),runtime=sha(identify.__file__),model=sha(f),
             projects=LEARN,signals={g:sha(CROSS/(g+"-sensors.json"))for g in LEARN},
             names=sorted(names),examples=len(y),source=sha(RESULT/"sources.json"))))


def predict():
    fixed=read(RESULT/"intent-training.json")
    f=CROSS/"intent.npz"
    require(sha(f)==fixed["model"]and fixed["runtime"]==sha(identify.__file__),"Changed decision")
    require(sha(TEST/"intent.npz")==read(OUT/"intent-model.json")["model"],"Changed model")
    earlier=Forest(TEST/"intent.npz")
    model=Forest(f)
    answers={}
    for project in HELD:
        labels,texts,nv,tv=data(project)
        require(not set(fixed["names"])&{norm(n)for n in labels},"Training name crossed")
        ids=sorted(range(len(labels)),key=lambda i:key(labels[i]))
        h,z=identify.compare([labels[i]for i in ids],texts,nv[ids],tv)
        for tag,classifier in (("earlier",earlier),("retrained",model)):
            z[tag]=classifier.predict_proba(h.reshape(-1,h.shape[-1]))[:,1].reshape(h.shape[:2])
        for tag in ("retrained","blend","earlier"):
            mixed=z[tag].copy()
            mixed[1::2]=.5*(mixed[::2]+mixed[1::2])
            z[tag+"_pair"]=mixed
        answers[project]={tag:[[ids[q]for q in np.argsort(-row,kind="stable")[:5]]for row in mat]
                           for tag,mat in z.items()}
        print(project,len(labels),flush=True)
    print(seal(RESULT/"intent-answers.json",dict(model=sha(RESULT/"intent-training.json"),
        archives={g:sha(CROSS/(g+"-sensors.json"))for g in HELD},runner=sha(__file__),
        predictions=seal(CROSS/"intent-choices.json",answers))))


def grade():
    pin=read(RESULT/"intent-answers.json")
    require(pin["predictions"]==sha(CROSS/"intent-choices.json"),"Changed choices")
    total=defaultdict(Counter)
    details={}
    for project,methods in read(CROSS/"intent-choices.json").items():
        items=read(CROSS/(project+".json"));details[project]={}
        for tag,values in methods.items():
            group=Counter()
            for j,(name,doc,_)in enumerate(items):
                _,short,full=strings(snake(name),doc)
                a,b=values[2*j:2*j+2]
                group.update(n=1,full=b[0]==j,short=a[0]==j,both=a[0]==b[0]==j,top5=j in b,stable=a[0]==b[0])
                if short!=full:group.update(changed=1,consistent=a[0]==b[0],correct=a[0]==b[0]==j)
            details[project][tag]=group
            total[tag].update(group)
    print(dict(total))
    print(seal(RESULT/"intent.json",dict(predictions=sha(RESULT/"intent-answers.json"),counts=total,details=details)))

if __name__=="__main__":{"fit":fit,"predict":predict,"grade":grade}[sys.argv[1]]()
