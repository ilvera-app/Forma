"""Predict the shape of missing checks from public requests. No test diffs at inference."""
import re,sys,ast,warnings
from collections import Counter
import numpy as np
from studies.horizon_issues import BASE,LOCAL,pq
from forma.intent import public_examples
from forma.paths import *

OUT=HOME/"results"/"laws"
CACHE=STATE/"laws"
DEV="django__django-14164"
CLASSES=["exception","warning","equality","predicate","approximation","interaction","containment","identity"]
RULES=[
 r"rais(?:e|es|ed)|throw|exception|error|invalid",
 r"warn|deprecat",
 r"equal|expect|should return|instead|output|result|correct",
 r"true|false|should be|boolean",
 r"precision|tolerance|float|approxim",
 r"called|mock|calls?",
 r"contain|include|exclude|present",
 r"\bnone\b|identic|isinstance"
]
PATTERNS=[
 r"\b(?:assertRaises\w*|raises|assert_raises\w*|assertRaisesMessage)\s*\(|^\s*except\s+[\w.]+(?:Error|Exception)",
 r"\b(?:assertWarns\w*|warns|assert_warns|catch_warnings|deprecated_call)\s*\(",
 r"\b(?:assert\w*(?:Equal|Equals|QuerysetEqual)|assert_(?:array_)?equal)\s*\(|\bassert\s+.*(?:==|!=)",
 r"\bassert(?:True|False)\s*\(|\bassert\s+(?!.*(?:==|!=| is | in |[<>]))",
 r"\b(?:assert\w*AlmostEqual|approx|assert_allclose|allclose|isclose|assert_almost_equal)\s*\(",
 r"\b(?:assert_(?:not_)?called\w*|assert_has_calls|call_count|mock_calls)\b",
 r"\b(?:assert(?:Not)?(?:In|Contains))\s*\(|\bassert\s+.*\bin\s+",
 r"\b(?:assertIs\w*|assertNotIs\w*)\s*\(|\bassert\s+.*\bis\s+"
]


def rows(name):
    for batch in pq.ParquetFile(BASE/(name+".parquet")).iter_batches(300,
        columns=["repo","instance_id","test_patch","problem_statement"],use_threads=False):
        yield from batch.to_pylist()


def added(patch):
    return [s[1:].strip() for s in patch.splitlines()if s.startswith("+")and not s.startswith("+++")and s[1:].strip() and not s[1:].lstrip().startswith("#")]


def target(lines):
    return [int(any(re.search(pat,s)for s in lines))for pat in PATTERNS]


def public():
    old={x["id"]for x in read(HOME/"results/horizon/evaluation/projects.json")["ledger"]}
    return [r for r in read(LOCAL/"requests.json")if r["id"]not in old and r["id"]!=DEV]


def training():
    from studies.horizon_issues import admissible
    held=public()
    forbidden={t["id"]for t in held}|{DEV}
    blocked_text={key(t["brief"][:8192])for t in held}
    records=[]
    for t in rows("archive"):
        text=t["problem_statement"][:8192]
        if t["instance_id"] in forbidden or key(text)in blocked_text or not admissible(text)or not t["test_patch"]:continue
        records.append(dict(text=text,y=target(added(t["test_patch"])),diff=key(t["test_patch"]),repo=t["repo"]))
    return records


def predict():
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from scipy.sparse import hstack
    from threadpoolctl import threadpool_limits
    examples=training()
    unseen=public()
    out=[]
    for repo in sorted({r["repo"]for r in unseen}):
        fit=[r for r in examples if r["repo"]!=repo]
        targets=[r for r in unseen if r["repo"]==repo]
        out.extend(fit_one(fit,targets))
    by={r["id"]:r for r in out}
    out=[by[t["id"]]for t in unseen]
    seal(CACHE/"fit.json",dict(train=key(examples),diffs=sorted({v["diff"]for v in examples})))
    seal(CACHE/"predictions.json",out)
    seal(OUT/"lock.json",dict(script=sha(__file__),predictions=sha(CACHE/"predictions.json"),inputs=key(unseen),
          train=len(examples),repos=len({t["repo"]for t in examples}),cases=len(out),classes=CLASSES,
          archive=sha(BASE/"archive.parquet"),fit=sha(CACHE/"fit.json")))
    print("locked",len(examples),len(unseen))


def fit_one(examples,unseen):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from scipy.sparse import hstack
    from threadpoolctl import threadpool_limits
    docs=[r["text"]for r in examples]
    texts=[r["brief"][:8192]for r in unseen]
    y=np.asarray([r["y"]for r in examples])
    def features(**kw):
        vector=TfidfVectorizer(min_df=4,max_features=60000,sublinear_tf=True,dtype=np.float32,**kw)
        return vector.fit_transform(docs),vector.transform(texts)
    x,q=zip(features(ngram_range=(1,2)),features(analyzer="char_wb",ngram_range=(3,4)))
    x,q=hstack(x,format="csr"),hstack(q,format="csr")
    rates=y.mean(0)
    logits=[]
    with threadpool_limits(limits=1):
        for j in range(len(CLASSES)):
            model=LogisticRegression(C=4.,solver="liblinear",max_iter=150,random_state=45)
            if np.unique(y[:,j]).size<2:
                logits.append(np.full(len(texts),rates[j]));continue
            model.fit(x,y[:,j])
            logits.append(model.predict_proba(q)[:,1])
    learned=np.stack(logits,axis=1)
    out=[]
    for i,r in enumerate(unseen):
        literal=list(public_examples(r["brief"]))
        rule=rates+np.array([bool(re.search(pat,texts[i],re.I))for pat in RULES])
        out.append(dict(id=r["id"],repo=r["repo"],literal=len(literal),trained=learned[i].tolist(),
                        rules=rule.tolist(),frequency=rates.tolist()))
    return out


def grade():
    pin=read(OUT/"lock.json")
    require(pin["script"]==sha(__file__)and pin["predictions"]==sha(CACHE/"predictions.json")and
            pin["inputs"]==key(public())and pin["archive"]==sha(BASE/"archive.parquet")and pin["fit"]==sha(CACHE/"fit.json"),"Changed trial")
    fit=set(read(CACHE/"fit.json")["diffs"])
    truth={t["instance_id"]:t["test_patch"]for t in rows("archive")}
    totals=Counter()
    per={}
    detail=[]
    for p,r in zip(read(CACHE/"predictions.json"),public(),strict=True):
        require(p["id"]==r["id"],"Mismatch")
        delta=truth[p["id"]]
        if key(delta)in fit:
            totals["duplicate"]+=1
            continue
        lines=added(delta)
        y=target(lines)
        labels={c for c,z in zip(CLASSES,y)if z}
        metrics=Counter(n=1,recognized=int(bool(labels)),direct_brief=int(bool(p["literal"])),
                        direct_test=int(bool(list(public_examples("\n".join(lines))))),
                        member_call=int(any(re.search(r"\b\w+\.\w+\(",s)for s in lines)),
                        multiple=int(sum(y)>1))
        metrics.update({"truth_"+c:1 for c in labels})
        for a in ("trained","frequency","rules"):
            guess=np.argsort(-np.array(p[a]),kind="stable")
            for k in (1,2):
                predicted={CLASSES[j]for j in guess[:k]}
                metrics[a+"_hits"+str(k)]=int(bool(predicted&labels))
                metrics[a+"_covered"+str(k)]=int(bool(labels)and labels<=predicted)
                metrics[a+"_recall"+str(k)]=len(labels&predicted)
            metrics["top_"+a+"_"+CLASSES[guess[0]]]=1
        totals.update(metrics)
        per.setdefault(p["repo"],Counter()).update(metrics)
        detail.append(dict(id=p["id"],repo=p["repo"],labels=sorted(labels),metrics=metrics))
    seal(OUT/"shapes.json",dict(lock=sha(OUT/"lock.json"),totals=totals,by_repo=per,rows=detail))
    print({k:v for k,v in totals.items()if not k.startswith("top_")})


if __name__=="__main__":
    warnings.simplefilter("ignore")
    if sys.argv[1]=="predict":predict()
    elif sys.argv[1]=="grade":grade()
