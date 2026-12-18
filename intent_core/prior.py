"""Learn which mentioned operations attract developer checks from other repositories."""
import re,math,ast,sys
from collections import Counter
import numpy as np
from .sources import *
from functools import lru_cache

WORDS=re.compile(r"\b[A-Za-z_]\w{1,60}\b")
CALL=re.compile(r"(?<!\w)([A-Za-z_]\w{1,60})\s*\(")
CLUES=(
 r"\b(?:expect(?:ed)?|correct|should|must|would like|supposed|instead|want)\b",
 r"\b(?:actual|current|wrong|instead|unexpected|broken|incorrect|bug|bad|crash|fails?)\b",
 r"\b(?:reproduce|example|sample|steps|repro)\b",
 r"\b(?:error|exception|raises?|traceback|exception|warning)\b|\w+(?:Error|Exception)",
 r"\b(?:assert|assertEqual|test|return|output|result)\b",
 r"\b(?:version|ubuntu|python|macos|windows|environment|pip|installed|system)\b",
 r"\b(?:same|equal|equivalent|different|match|consistent|compare|differs?|identical)\b",
 r"\b(?:fix|solution|implement|change|workaround|patch|proposal)\b",
 r"\b(?:when|if|unless|for|using|while|with|given)\b"
)
RX=[re.compile(s,re.I)for s in CLUES]


def terms(text):
    return [int(bool(p.search(text)))for p in RX]


def features(text):
    hits={}
    title=text.splitlines()[0]if text else ""
    words=Counter(WORDS.findall(text))
    calls=Counter(CALL.findall(text))
    for m in CALL.finditer(text):
        name=m[1]
        if name in hits:continue
        pos=m.start()
        x=[name in title,int(name[0].isupper()),int("_" in name),min(len(name),25)/10,
           math.log1p(calls[name]),math.log1p(words[name]),int("."+name in text),
           int(chr(96)+name in text),int("import "+name in text),int("def "+name in text),
           int("assert "+name in text),int(name in ("print","str","len","list","repr","dict","tuple","set")),
           pos/max(1,len(text)),int(len(name)<4)]
        snippets=[text[max(0,at.start()-100):at.end()+100]for at in CALL.finditer(text)if at[1]==name][:16]
        hits[name]=x+terms(title)+terms(text[max(0,pos-200):pos])+terms("\n".join(snippets))
    return hits


@lru_cache(maxsize=1)
def model():return read(STORE/"prior.json")


def predict(text):
    m=model()
    scores={}
    for name,x in features(text).items():
        z=sum(v*n for v,n in zip(x,m["symbol"],strict=True))+m["offset"]
        scores[name]=round(1/(1+math.exp(-max(-30,min(z,30)))),6)
    return scores


def fit():
    from sklearn.linear_model import LogisticRegression
    from studies.horizon_issues import BASE,pq,admissible
    data=[]
    owners=set()
    for b in pq.ParquetFile(BASE/"archive.parquet").iter_batches(250,columns=["repo","problem_statement","test_patch"]):
        for row in b.to_pylist():
            if row["repo"].lower() in {r.lower()for r in ALL}:continue
            brief=row["problem_statement"][:8192]
            if not admissible(brief):continue
            tests="\n".join(s[1:]for s in row["test_patch"].splitlines()if s.startswith("+")and not s.startswith("+++"))
            references=set(WORDS.findall(tests))
            feats=features(brief)
            if not feats:continue
            owners.add(row["repo"])
            data.append((brief,[(x,int(k in references))for k,x in feats.items()]))
    x,y=zip(*(pair for _,v in data for pair in v))
    lr=LogisticRegression(C=.55,max_iter=500,random_state=5,solver="liblinear").fit(x,y)
    result=dict(source=sha(__file__),symbol=lr.coef_[0].tolist(),offset=float(lr.intercept_[0]),
                examples=len(y),positive=sum(y),issues=len(data),repos=sorted(owners),source_data=sha(BASE/"archive.parquet"))
    seal(STORE/"prior.json",result)
    seal(OUT/"prior.json",dict(result,checksum=sha(STORE/"prior.json")))
    print(len(data),len(y),sum(y))


if __name__=="__main__":fit()
