"""Learn a reranker on out-of-fold shortlists, never on a scored request."""
import sys,json,zlib,time,gc
from sklearn.ensemble import HistGradientBoostingClassifier
from forma.call_routes import Routes
from forma.paths import canonical


def recv():return json.loads(zlib.decompress(sys.stdin.buffer.read(int(sys.stdin.buffer.readline()))))


def send(x):
    blob=zlib.compress(canonical(x),3)
    sys.stdout.buffer.write(str(len(blob)).encode()+b"\n"+blob)
    sys.stdout.buffer.flush()


def learn(docs,train):
    X=[]
    y=[]
    for i in range(3):
        model=Routes(docs,[r for j,r in enumerate(train)if j%3!=i],"compact")
        for r in train[i::3]:
            ids,_,_=model.shortlist(r["q"])
            X.extend(model.features(r["q"],ids))
            y.extend([int(q==r["target"]) for q,_ in ids])
        del model
    clf=HistGradientBoostingClassifier(learning_rate=.09,max_iter=70,max_leaf_nodes=12,
          min_samples_leaf=15,l2_regularization=1.,early_stopping=False,random_state=318)
    clf.fit(X,y)
    return clf,len(y),sum(y)


if __name__=="__main__":
    data=recv()
    start=time.perf_counter_ns()
    method=data["method"]
    train=data["train"]+data["cal"]
    clf,n,positives=learn(data["docs"],train)
    fit=time.perf_counter_ns()-start
    model=Routes(data["docs"],train+data["late"],method)
    stats=dict(build=time.perf_counter_ns()-start,fit=fit,kept=model.kept,possible=model.total,
               count=model.n,examples=n,positives=positives)
    del data
    gc.collect()
    send(stats)
    queries=recv()
    rows=[]
    for q in queries:
        start=time.perf_counter_ns()
        ids,touched,cost=model.shortlist(q)
        if ids and method!="raw":
            scores=clf.decision_function(model.features(q,ids))
            order=sorted(range(len(ids)),key=lambda i:-scores[i])
            ids=[ids[i]for i in order]
        rows.append([[i for i,v in ids[:10]],touched,cost,time.perf_counter_ns()-start])
    send(rows)
