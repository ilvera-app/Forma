"""HumanEvalPack adapter. Learning only sees public results of proposed edits."""
from .joint_bank import catalogue,F,R,design,read,sha,key,require,seal,P,D,HOME,test_many,patch
from discovery.joint_goals import Agenda
from discovery.joint_guest import restricted,passed
from concurrent.futures import ProcessPoolExecutor
import ast,sys,textwrap,json
arms=["scratch","frozen","general","reset","flat","joint"]
def pin():
    p=design()
    require(read(R/"public-lock.json")["spec"]==key(p),"prototype")
    files=[sha(path)for path in [__file__,HOME/"discovery/joint_core.py",HOME/"discovery/joint_goals.py",
                                  P/"model4.json",P/"bugs/joint/30.json",R/"public-lock.json"]]
    seal(R/"protocol.json",dict(files=files,arms=arms,budget=40,
        primary="all 164. Original fails, distinct failing input outside examples, submitted program passes raw and instrumented suite. Publicly passing baselines abstain."))
    return p
def run(part):
    p=pin()
    public=read(F/"public.json")
    bank=read(R/"public-lock.json")["bank"]
    base=read(P/"model4.json")["state"]
    pretrained=read(P/"bugs/joint/30.json")["after"]
    require(key(read(P/"bugs/joint/30.json"))==read(D/"bugs/joint-lock.json")["outputs"][-1],"training")
    parent=sha(R/"protocol.json")if part==0 else read(R/"lock0.json")["head"]
    for t in range(part*82,(part+1)*82):
        i=p["jobs"][t]
        v=public[i]
        f=F/"bank2"/f"{i}.json"
        require(sha(f)==bank[i],"changed")
        data=read(f)
        src,actions=catalogue(v)
        require(key(actions)==data["actions"],"changed options")
        previous=read(F/"proposals"/f"{t-1}.json") if t else None
        if previous:require(key(previous)==parent,"journal")
        rec=dict(parent=parent,index=i,answers={},state={})
        cache={}
        for arm in arms:
            state={"core":None if arm=="scratch"else base if arm=="general"else pretrained}
            if previous and arm in ["flat","joint"]:state=previous["state"][arm]
            model=Agenda(state)
            paid=set()
            def probe(j):
                require(j not in paid,"duplicate probe")
                paid.add(j)
                require(len(paid)<=40,"probe limit")
                return data["answers"][j]
            def pair_probe(ij):
                tag=tuple(sorted(ij))
                require(tag not in paid,"duplicate pair")
                paid.add(tag)
                require(len(paid)<=40,"pair limit")
                if tag not in cache:
                    pred=patch(src,[actions[j]for j in ij])
                    r=test_many([pred],v["example_test"],v["entry_point"])[0]
                    cache[tag]=None if not r else [r[0],r[2]]
                return cache[tag]
            if not data["answers"]:out=dict(chosen=[],trace=[],reason="public baseline or unavailable")
            else:out=model.solve(src,actions,data["baseline"][0],probe,pair_probe,learn=arm!="frozen",hierarchy=arm!="flat")
            require(len(paid)==len(out["trace"]),"cost")
            rec["answers"][arm]=out
            if arm in ["flat","joint"]:rec["state"][arm]=model.export()
        parent=seal(F/"proposals"/f"{t}.json",rec)
    seal(R/f"lock{part}.json",dict(head=parent,protocol=sha(R/"protocol.json")))
    print("sealed",part,flush=True)

def raw(sources,tests,entry):
    # Independent rerun without transforming assertions or wrapping candidate inputs.
    txt=textwrap.dedent(tests)
    try:tree=ast.parse(txt)
    except SyntaxError:return [False]*len(sources)
    if not any(isinstance(n,ast.Expr)and isinstance(n.value,ast.Call)and getattr(n.value.func,"id","")=="check"for n in tree.body):
        txt+=f"\ncheck({entry})"
    source='import json,random\nout=[]\nfor src in '+repr(sources)+''':
    try:
        g={}
        random.seed(421)
        exec(src,g)
        exec('''+repr(txt)+''',g)
        out.append(True)
    except BaseException:out.append(False)
print("RAW"+json.dumps(out))'''
    result=restricted(source)
    if result:
        try:
            r=json.loads(result.split(b"RAW")[-1])
            if len(r)==len(sources):return r
        except ValueError:pass
    if len(sources)<2:return [None]
    return [raw([s],tests,entry)[0]for s in sources]

def score(t):
    rec=read(F/"proposals"/f"{t}.json")
    i=rec["index"]
    v=read(F/"public.json")[i]
    tests=read(F/"private.json")[i]
    src,actions=catalogue(v)
    baseline=read(F/"bank2"/f"{i}.json")["baseline"]
    exposed=set(k for group in baseline[1]for k in group)if baseline else set()
    variants=[src]
    for a in arms:
        cand=patch(src,[actions[j]for j in rec["answers"][a]["chosen"]])
        if cand not in variants:variants.append(cand)
    row=dict(i=i,public_fail=bool(baseline and not passed(baseline)),available=bool(baseline),distinct=False)
    if len(variants)>1:
        evidence=test_many(variants,tests,v["entry_point"])
        public=raw(variants,v["example_test"],v["entry_point"])
        hidden=raw(variants,tests,v["entry_point"])
        first=evidence[0]
        row["distinct"]=bool(first and hidden[0]is False and any(not ok and calls and set(calls).isdisjoint(exposed)
            for ok,calls in zip(first[0],first[1])))
    for a,info in rec["answers"].items():
        idx=variants.index(patch(src,[actions[j]for j in info["chosen"]]))
        full=bool(idx and public[idx]and hidden[idx]and passed(evidence[idx]))
        row[a]=dict(probes=len(info["trace"]),proposed=int(bool(idx)),complete=int(full),strict=int(full and row["distinct"]),
                    pairs=sum(len(v["actions"])>1 for v in info["trace"]),compound=int(full and row["distinct"]and len(info["chosen"])>1))
    return row

def grade():
    p=pin()
    parent=sha(R/"protocol.json")
    for t,i in enumerate(p["jobs"]):
        f=F/"proposals"/f"{t}.json"
        rec=read(f)
        require(rec["parent"]==parent and rec["index"]==i,"chain")
        parent=sha(f)
        if t in (81,163):require(read(R/f"lock{t//82}.json")==dict(head=parent,protocol=sha(R/"protocol.json")),"lock")
    with ProcessPoolExecutor(4)as pool:rows=list(pool.map(score,range(164)))
    totals={a:{k:sum(r[a][k]for r in rows)for k in rows[0][a]}for a in arms}
    print(sum(r["available"]for r in rows),sum(r["public_fail"]for r in rows),totals)
    seal(R/"scores.json",dict(rows=rows,totals=totals,head=parent))
if __name__=="__main__":
    if sys.argv[1]=="grade":grade()
    else:run(int(sys.argv[1]))
