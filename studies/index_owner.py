"""Reference resolution and ranking are separate. No scores before every prediction is locked."""
from collections import Counter
import json,zlib,sys,subprocess
from statistics import median
from forma.paths import *
from .retrieval_corpus import OUT
ARMS=("compact","full","no_links","scan","arbitrary","frozen","lexical")


def sources():
    files=["forma/associative_index.py","studies/index_owner.py","studies/index_worker.py",
           "studies/retrieval_corpus.py","forma/paths.py","results/retrieval/code/corpus.json"]
    return {f:sha(HOME/f)for f in files}


def prepare():
    packet=read(OUT/"corpus.json")
    require(packet["source"]==sha(HOME/"studies/retrieval_corpus.py") and packet["packet"]==sha(OUT/"corpus.z"),"Different source")
    data=json.loads(zlib.decompress((OUT/"corpus.z").read_bytes()))
    stages=data["stages"]
    calls=set()
    files=set()
    seen=set()
    result={}
    for name in ("early","late","test"):
        rows=stages[name]
        f={r["file"] for r in rows}
        require(not f&files,"Source file overlap")
        files.update(f)
        result[name]=[]
        for r in rows:
            require(r["target"] not in r["q"]["peers"] and r["caller"] not in calls,"Target included or caller repeated")
            calls.add(r["caller"])
            h=key(r["q"])
            if h in seen:continue
            seen.add(h)
            result[name].append(r)
    train=[r for r in result["early"] if r["file"]%4!=0]
    cal=[r for r in result["early"] if r["file"]%4==0]
    require(train and cal and result["late"] and result["test"],"Empty partition")
    return data["docs"],train,cal,result["late"],result["test"]


def freeze():
    docs,train,cal,late,test=prepare()
    manifest=dict(sources=sources(),arms=ARMS,docs=len(docs),train=len(train),cal=len(cal),
        updates=len(late),test=len(test),questions=key(test),max_posts=384)
    print({k:v for k,v in manifest.items()if k!="sources"})
    seal(OUT/"before.json",manifest)


def run(arms,lock):
    docs,train,cal,late,test=prepare()
    require(key(test)==lock["questions"],"Changed test")
    def clean(rows):return [dict(target=r["target"],q=r["q"])for r in rows]
    def exchange(p,x):
        raw=zlib.compress(canonical(x),1)
        p.stdin.write(str(len(raw)).encode()+b"\n"+raw)
        p.stdin.flush()
        return json.loads(zlib.decompress(p.stdout.read(int(p.stdout.readline()))))
    for arm in arms:
        with subprocess.Popen([sys.executable,"-B","-m","studies.index_worker"],
                    stdin=subprocess.PIPE,stdout=subprocess.PIPE)as p:
            state=exchange(p,dict(method=arm,docs=docs,train=clean(train),cal=clean(cal),
                              late=clean(late)if arm!="frozen" else []))
            forecasts=exchange(p,[r["q"]for r in test])
            p.stdin.close()
        require(p.returncode==0 and len(forecasts)==len(test),"Missing prediction")
        seal(OUT/f"{arm}.json",dict(state=state,rows=forecasts,build=key(lock)))
        print(arm,state,flush=True)


def grade(lock):
    stamps={a:sha(OUT/f"{a}.json")for a in ARMS}
    seal(OUT/"lock.json",stamps)
    docs,train,cal,late,test=prepare()
    require(key(test)==lock["questions"],"Changed test")
    pairs=set()
    touched=set()
    for r in train+cal+late:
        touched.add(r["target"])
        for j in r["q"]["peers"]:pairs.add(tuple(sorted((r["target"],j))))
    for i,d in enumerate(docs):
        for j in d["links"]:pairs.add(tuple(sorted((i,j))))
    groups=[]
    for r in test:
        peers=r["q"]["peers"]
        linked=any(tuple(sorted((r["target"],j)))in pairs for j in peers)
        groups.append("known" if linked else "new" if peers else "none")
    all_scores={}
    summary={}
    for arm in ARMS:
        d=read(OUT/f"{arm}.json")
        require(d["build"]==key(lock),"Changed learner")
        rows=[]
        for r,(ids,n,cost,ns) in zip(test,d["rows"],strict=True):
            require(len(ids)==len(set(ids))<=10 and all(0<=i<len(docs)for i in ids),"Invalid retrieval")
            if arm in ("compact","arbitrary","frozen","no_links"):require(cost<=384 and n<=cost,"Search limit")
            rank=ids.index(r["target"])+1 if r["target"] in ids else 0
            rows.append([rank,n,cost,ns])
        all_scores[arm]=rows
        summary[arm]=dict(state=d["state"],mean_touched=sum(r[1]for r in rows)/len(rows),
             p95=sorted(r[1]for r in rows)[int(.95*len(rows))],max_touched=max(r[1]for r in rows),
             median_us=median(r[3]for r in rows)/1e3,total_s=sum(r[3]for r in rows)/1e9)
        for group in ("all","known","new","none","unseen"):
            ranks=[row[0]for i,row in enumerate(rows) if group=="all" or groups[i]==group or
                   (group=="unseen" and test[i]["target"]not in touched)]
            summary[arm][group]=dict(n=len(ranks),top1=ranks.count(1),top5=sum(0<r<=5 for r in ranks),
                                       top10=sum(bool(r) for r in ranks))
        print(arm,summary[arm]["all"],summary[arm]["known"]["top5"],summary[arm]["new"]["top5"],
              round(summary[arm]["mean_touched"]),round(summary[arm]["median_us"],1))
    seal(OUT/"scores.json",dict(groups=groups,arms=all_scores))
    seal(OUT/"summary.json",summary)


if __name__=="__main__":
    cmd=sys.argv[1]
    if cmd=="freeze":freeze()
    else:
        lock=read(OUT/"before.json")
        require(lock["sources"]==sources(),"Different experiment")
        if cmd=="grade":grade(lock)
        else:run(ARMS[int(cmd)::2],lock)
