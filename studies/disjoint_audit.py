"""Post-selection stricter novelty checks. No fitting and no revision of predictions."""
from studies.horizon_assess import *
from studies.horizon_fitdata import load_corpus
from collections import Counter


def shared(train,test):
    # Only keep complete test vectors to bound memory.
    counts=Counter(b.tobytes()for b in test)
    dup={b.tobytes() for b in train if b.tobytes()in counts}
    seen=np.array([b.tobytes()in dup for b in test])
    unique=np.array([counts[b.tobytes()]==1 for b in test])
    return seen,unique


def run():
    ready()
    train=load_corpus("train")
    test=load_corpus("test")
    q,uq=shared(train["text"],test["text"])
    c,uc=shared(train["code"],test["code"])
    sites,us=shared(train["site"],test["site"])
    targets=np.arange(len(q))
    with np.load(STORE/"semantic.npz",allow_pickle=False)as data:
        rankings={k:data[k]for k in data.files}
    rankings["search_catalog"]=np.array([(r["ranking"]+[-1]*10)[:10]for r in read(STORE/"catalog.json")])
    result={}
    for tag,mask in [("all",q|~q),("training_text",q),("training_code",c),("unseen_unique",~q&~c&uq&uc)]:
        if np.any(mask):
            result[tag]={k:metrics(p[mask],targets[mask])for k,p in rankings.items()if k.startswith("search")}
    y=test["label"]
    for tag,mask in [("site_known",sites),("site_novel",~sites),("site_novel_unique",~sites&us&(~q&~c&uq&uc)[test["owner"]])]:
        if np.any(mask):
            result[tag]={k:metrics(p[mask],y[mask])for k,p in rankings.items()if k.startswith("site")}
    seal(RESULT/"supplement-novelty.json",dict(source=sha(__file__),posthoc=True,scores=result))
    for k,v in result.items():
        print(k,next(iter(v.values()))["n"],[m["top1"]for m in v.values()])


if __name__=="__main__":run()
