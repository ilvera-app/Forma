"""Forecast companion files from first-parent change histories. No source or code execution."""
from discovery.experience_mind import ExperienceMind,torch
from discovery.recurrent_practice import D as ROOT,P as STATE0
from forma.paths import *
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
import numpy as np,subprocess,sys
D=ROOT/"final_history"
P=STATE0/"final_history"
REPOS=STATE/"field/git"
def git(repo,*args):
    return subprocess.check_output(["git","--git-dir="+str(REPOS/repo),*args],timeout=45).decode("utf8",errors="replace")
def protocol():
    path=D/"protocol.json"
    files={f:sha(HOME/f)for f in ["evaluation/experience_history.py","discovery/experience_mind.py","discovery/transition_memory.py","state/recurrent-v1/experience/round-4.pt","discovery/recurrent_map.py","discovery/recurrent_runtime.py","discovery/order_search.py","state/recurrent-v1/active-4.pt"]}
    if not path.exists():
        seal(path,dict(files=files,heads={r.name:git(r.name,"rev-parse","HEAD").strip()for r in REPOS.glob("*.git")},
         criterion="Top one other co-changing file among 8 frequent Python files. Given one visible file at each commit, score only cases with a hidden positive. First third selects vocabulary. Minimum 32 historical examples. No future retention. Macro average per eligible repository."))
    p=read(path)
    require(p["heads"]==read(ROOT/"history/protocol.json")["heads"],"historical benchmark changed")
    require(p["files"]==files,"changed")
    return p
def examples(repo,head):
    data=git(repo,"log","--first-parent","--diff-merges=first-parent","--reverse","--no-renames","--name-only","--format=@%H",head,"--","*.py")
    entries=[]
    for block in ("\n"+data).split("\n@")[1:]:
        lines=block.splitlines()
        names=sorted({n for n in lines[1:]if n.endswith(".py")})
        if names:entries.append((lines[0],names))
    cut=len(entries)//3
    vocab=[a for a,_ in Counter(n for _,files in entries[:cut]for n in files).most_common(12)]
    if len(vocab)<8:return []
    out=[]
    for j,(commit,files)in enumerate(entries):
        visible=[vocab.index(v)for v in files if v in vocab]
        if not visible:continue
        focus=visible[int(commit[:10],16)%len(visible)]
        x=np.full(12,-1)
        x[focus]=1
        z=np.array([1 if a in visible and a!=focus else -1 for a in range(8)])
        out.append((x,z,focus,j>=cut,commit))
    return out

def init():
    global agent
    torch.set_num_threads(1)
    agent=ExperienceMind()
def trial(pair):
    history=examples(*pair)
    if len(history)>32 and len(history[0][0])!=12:raise ValueError("input length")
    records=[]
    for i,(u,t,focus,eligible,commit) in enumerate(history):
        if not eligible or i<32:continue
        traces=history[:i]
        recent=traces[-32:]

        def score(b):
            x,z=map(np.stack,zip(*[(r[0],r[1])for r in b]))
            return x,z
        # Always forecast before reading this commit's hidden response.
        a,b=score(recent)

        f,e=agent.effects(a[None],b[None],u[None,None])
        values={name:v[0,0].copy()for name,v in f.items()if name in ["adaptive","early","uniform","frozen","transition_only"]}
        
        same=[v[1]for v in traces if v[2]==focus]
        values["frequency"]=b.mean(0)
        values["cochange"]=np.stack(same).mean(0) if same else values["frequency"].copy()
        values["recent_match"]=same[-1].astype(float) if same else values["frequency"].copy()
        pred={}
        for name,value in values.items():
            if focus<8:value[focus]=-1e8
            pred[name]=int(value.argmax())
        records.append(dict(commit=commit,pred=pred))
    return records
def run(p):
    jobs=list(p["heads"].items())
    if not (P/"predictions.json").exists():
        with ProcessPoolExecutor(5,initializer=init)as pool:
            seal(P/"predictions.json",dict(zip(p["heads"],pool.map(trial,jobs),strict=True)))
    seal(D/"lock.json",dict(pin=sha(D/"protocol.json"),outputs=sha(P/"predictions.json")))
def grade(p):
    f=P/"predictions.json"
    require(read(D/"lock.json")==dict(pin=sha(D/"protocol.json"),outputs=sha(f)),"lock")
    scores={}
    for repo,rows in read(f).items():
        history=examples(repo,p["heads"][repo])
        target=[a for i,a in enumerate(history)if i>=32 and a[3]]
        hits=Counter()
        cases=0
        for obs,(_,truth,focus,_,commit)in zip(rows,target,strict=True):
            require(obs["commit"]==commit and focus not in obs["pred"].values(),"invalid")
            if max(truth)<1:continue
            cases+=1
            hits.update({k:int(truth[a]>0)for k,a in obs["pred"].items()})
        scores[repo]=dict(n=cases,total=len(rows),hits=hits)
    keep=[v for v in scores.values()if v["n"]]
    report={k:dict(hits=sum(v["hits"][k]for v in keep),macro=float(np.mean([v["hits"][k]/v["n"]for v in keep])))for k in keep[0]["hits"]}
    print(len(keep),sum(v["n"]for v in keep),sum(v["total"]for v in scores.values()),report)
    seal(D/"scores.json",dict(report=report,projects=scores,lock=sha(D/"lock.json")))
if __name__=="__main__":
    p=protocol()
    if sys.argv[1]=="run":run(p)
    grade(p)
