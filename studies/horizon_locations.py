"""Rank each base tree using only that version of its files. Freeze before opening reference patches."""
from .horizon_assess import *
from .horizon_index import open_tree,open_db,LOCAL
from .horizon_issues import table,reference,BASE
from forma.horizon_policy import Policy
from forma.horizon_sense import lex
import torch

LIMIT=8
PARTS=3


def requests():
    rows=read(LOCAL/"requests.json")
    require(key(rows)==read(OUT/"requests.json")["request_hash"],"Different requests")
    return rows


def sample(rows):
    by_repo={}
    for row in sorted(rows,key=lambda x:key(["trial-7",x["id"]])):
        by_repo.setdefault(row["repo"],[]).append(row)
    return [v for k in range(LIMIT) for repo in sorted(by_repo) for v in by_repo[repo][k:k+1]]


def standard(z):
    return (z-z.mean())/max(.02,float(z.std()))


@torch.inference_mode()
def rank(repo,rows,policy):
    from sklearn.feature_extraction.text import CountVectorizer
    tree=open_tree(repo)
    con=open_db(repo)
    source={h:(w,s,np.frombuffer(v,dtype=np.uint16)) for h,w,s,v in con.execute("select hash,words,symbols,vector from sources")}
    con.close()
    entries=sorted({(path,h)for row in rows for path,h in tree[row["id"]]if h in source})
    slots={pair:j for j,pair in enumerate(entries)}
    mat=torch.from_numpy(np.stack([source[h][2]for p,h in entries]).astype("int32"))
    code=torch.cat([policy.model.embed(t,False)for t in mat.split(512)]).numpy()
    path_ids=sorted(set(p for p,h in entries))
    path_emb=policy.embed([(p.replace("/"," "),"")for p in path_ids],text=False)
    mapping={p:j for j,p in enumerate(path_ids)}
    path_ix=np.array([mapping[p]for p,h in entries])
    brief=policy.embed([r["brief"] for r in rows])
    cv=CountVectorizer(analyzer=str.split,dtype=np.float32)
    def terms():
        for path,h in entries:
            w,s,_=source[h]
            yield " ".join(lex(path)*8+lex(s)*3)+" "+w
    docs=cv.fit_transform(terms())
    queries=cv.transform(" ".join(lex(r["brief"],700))for r in rows)
    # The shared vocabulary only provides integer addresses. Compute rarity within the request's base tree.
    docs.data=1+np.log(docs.data)
    queries.data=1+np.log(queries.data)
    freq=docs.copy()
    freq.data[:]=1.
    squares=docs.power(2)
    result=[]
    for i,r in enumerate(rows):
        files=tree[r["id"]]
        ids=np.array([slots[p,h] for p,h in files if (p,h)in slots],dtype=np.int32)
        q=queries.getrow(i)
        wt=(1+np.log((len(ids)+1)/(1+np.asarray(freq[ids].sum(axis=0)).ravel())))**2
        a=docs[ids]@(q.multiply(wt)).T
        den=(squares[ids]@wt)*float((q.power(2)@wt)[0])
        prior=a.toarray().ravel()/np.sqrt(np.maximum(den,1e-8))
        direct=np.array([float(entries[j][0]in r["brief"])for j in ids])
        prior+=direct*.60
        learned=code[ids]@brief[i]
        paths=path_emb[path_ix[ids]]@brief[i]
        joint=.6*standard(learned)+.4*standard(paths)
        fusion=standard(prior)+.45*joint
        ranking={tag:[entries[ids[j]][0]for j in np.argsort(-score,kind="stable")[:20]]
                  for tag,score in (("lexical",prior),("learned",learned),("path",paths),("joint",joint),("fusion",fusion))}
        result.append(dict(id=r["id"],repo=repo,expected=len(files),available=len(ids),rank=ranking))
    return result


def predict():
    ready()
    policy=Policy(WEIGHTS)
    rows=requests()
    locks={}
    for repo in sorted({r["repo"]for r in rows}):
        f=STORE/"ranking"/(repo.split("/")[-1]+".json")
        if not f.exists():
            start=time.perf_counter()
            result=rank(repo,[r for r in rows if r["repo"]==repo],policy)
            seal(f,dict(evidence=sha(RESULT/"lock.json"),rows=result,seconds=time.perf_counter()-start))
        locks[repo]=sha(f)
        print(repo,flush=True)
    seal(RESULT/"ranking-lock.json",locks)


def grade():
    ready()
    rows=requests()
    reports=[]
    for repo,h in read(RESULT/"ranking-lock.json").items():
        f=STORE/"ranking"/(repo.split("/")[-1]+".json")
        require(sha(f)==h and read(f)["evidence"]==sha(RESULT/"lock.json"),"Changed ranking")
        reports+=read(f)["rows"]
    require(sorted(r["id"]for r in reports)==sorted(t["id"]for t in rows),"Missing ranking")
    full=read(RESULT/"projects-lock.json")
    require(sha(BASE/"archive.parquet")==read(OUT/"requests.json")["archive"],"Changed archive")
    refs={r["instance_id"]:set(reference(r["patch"]))for r in table("archive")}
    totals={}
    ledger=[]
    for r in reports:
        gold=refs[r["id"]]
        out=dict(id=r["id"],repo=r["repo"],n=len(gold),rank={},available=r["available"])
        for arm,paths in r["rank"].items():
            first=next((i+1 for i,p in enumerate(paths)if p in gold),0)
            out["rank"][arm]=first
            for group in ("all",r["repo"]):
                c=totals.setdefault(group,{}).setdefault(arm,Counter())
                c["n"]+=1
                c["with_python"]+=int(bool(gold))
                c["missing_files"]+=r["expected"]-r["available"]
                c["candidates"]+=r["available"]
                for k in (1,5,20):
                    c[f"hit_{k}"]+=int(0<first<=k)
                    c[f"all_{k}"]+=int(bool(gold) and gold.issubset(paths[:k]))
                c["rr20"]+=1/first if first else 0
        ledger.append(out)
    seal(RESULT/"ranking.json",dict(totals=totals,ledger=ledger,projects=key(full)))
    print(totals["all"])


if __name__=="__main__":
    if sys.argv[1]=="predict":predict()
    elif sys.argv[1]=="grade":grade()
