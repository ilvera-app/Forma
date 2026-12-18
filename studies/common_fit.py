"""Four-fold teaching. A lesson cannot retrieve its own solution."""
from .common_sources import *
from forma import unified_search as u,unified_memory as m,unified_rank as rank,apprentice
from forma.mind import pack
import time,math
from collections import Counter
import numpy as np

def prepare():
    fit=read(LOCAL/"fit.json")
    trace=read(LOCAL/"trace.json")
    require(sha(LOCAL/"trace.json")==read(OUT/"teacher.json")["trace"],"Changed evidence")
    entries=[r for k,t in trace.items()if (r:=m.record(k,fit[k],t["terms"]))]
    artifact=dict(records=entries,projection=m.project(entries))
    print(seal(OUT/"memory.json",dict(script=sha(__file__),engine=sha(m.__file__),features=sha(rank.__file__),
        teacher=sha(OUT/"teacher.json"),total=len(entries),terms=sum(len(r["codes"])for r in entries),
        model=seal(LOCAL/"memory.json",artifact))))

def fold(i):
    mem=read(LOCAL/"memory.json")
    fit=read(LOCAL/"fit.json")
    tasks=sorted(fit)[i::4];blocked=set(tasks)
    group=[r for r in mem["records"]if r["id"]not in blocked]
    bank=m.Bank(group,m.project(group))
    x=[];y=[];sizes=[];ids=[];t=time.perf_counter()
    for j,k in enumerate(tasks):
        rows=fit[k];shown=sorted(rows[:2],key=canonical)
        knowledge,freq=bank.consult(shown)
        terms,stats=u.search(shown,knowledge)
        if not terms:continue
        samples=rank.describe(shown,terms,stats,knowledge[1],freq)
        hits=[int(all(u.c.same(u.eval_term(t,a),b)for a,b in rows[2:]))for t in terms]
        x.extend(samples);y.extend(hits);sizes.append(len(hits));ids.append(k)
        if j%60==0:print(i,j,len(y),round(time.perf_counter()-t,1),flush=True)
    f=LOCAL/f"rank-{i}.npz"
    pack(f,x=x,y=y,sizes=sizes)
    print(seal(OUT/f"fold-{i}.json",dict(n=len(tasks),samples=len(y),subjects=ids,excluded=key(tasks),
         model=sha(OUT/"memory.json"),training=sha(f))))

def fit():
    from sklearn.ensemble import ExtraTreesClassifier
    blocks=[LOCAL/f"rank-{i}.npz"for i in range(4)]
    for i,f in enumerate(blocks):require(sha(f)==read(OUT/f"fold-{i}.json")["training"],"Different classroom")
    x,y,sizes=[np.concatenate([np.load(f,allow_pickle=False)[k]for f in blocks])for k in ("x","y","sizes")]
    weights=[];offset=0;mixed=0
    for n in sizes:
        competitive=len(set(y[offset:offset+n]))>1
        weights.extend([(2. if competitive else 1.)/n**.65]*n)
        mixed+=competitive;offset+=n
    model=ExtraTreesClassifier(n_estimators=128,max_features=.4,min_samples_leaf=6,random_state=4412,n_jobs=4).fit(x,y,sample_weight=weights)
    f=LOCAL/"survival.npz"
    apprentice.save_forest(model,f)
    require(np.allclose(apprentice.Forest(f).predict_proba(x),model.predict_proba(x)),"Export mismatch")
    print(len(y),mixed,seal(OUT/"selector.json",dict(script=sha(__file__),memory=sha(OUT/"memory.json"),
            model=sha(f),lessons=len(sizes),competitive=mixed,samples=len(y),correct=int(sum(y)))))

if __name__=="__main__":
    cmd=sys.argv[1]
    if cmd=="prepare":prepare()
    elif cmd=="fit":fit()
    else:fold(int(cmd))
