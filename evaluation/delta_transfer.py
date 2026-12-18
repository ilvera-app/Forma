from discovery.delta_rules import *
import sys,time,warnings
from discovery.joint_python import mutations,patch
from evaluation.delta_archive import tokens
def conventional(x):
    text=code(x)
    s=text+("\n    pass"if x[-1]==":"else "")
    out=[]
    try:
        for e in sorted(mutations(s),key=lambda e:-e["weight"]):
            if e["hi"]>len(text):continue
            y=tokens(patch(text,[e]))
            if y!=x and y not in out and valid(y):out.append(y)
            if len(out)==40:break
    except SyntaxError:pass
    return out
def run():
    data=read(P/"test-inputs.json")
    training=read(D/"archive.json")
    require(key(data)==training["test"]["x"],"test inputs")
    path=D/"rules-protocol.json"
    seal(path,dict(model=sha(HOME/"discovery/delta_rules.py"),evaluation=sha(__file__),archive=key(training),
                   metric="exact statement match at 1, 10 and 40, all rows and fix subjects"))
    outs={}
    elapsed={}
    for n in ["syntax",128,512,2048,training["train"]["n"]]:
        net=model(n)if n!="syntax"else None
        start=time.perf_counter()
        outs[str(n)]=[conventional(row)if net is None else [x for x,s in net.predict(row)]for row in data]
        elapsed[str(n)]=time.perf_counter()-start
    seal(P/"rule-proposals.json",outs)
    seal(D/"rules-lock.json",dict(protocol=sha(path),pred=key(outs)))
    if not (D/"rule-time.json").exists():seal(D/"rule-time.json",elapsed)
def grade():
    rows=read(P/"test-owner.json")
    require(key(rows)==read(D/"archive.json")["test"]["y"],"owner")
    outs=read(P/"rule-proposals.json")
    require(key(outs)==read(D/"rules-lock.json")["pred"],"proposal")
    result={}
    for name,pred in outs.items():
        rank=[c.index(r["after"])+1 if r["after"]in c else 999 for c,r in zip(pred,rows,strict=True)]
        result[name]={k:[sum(v<=n and (k=="all" or r["fix"])for v,r in zip(rank,rows))for n in [1,10,40]]for k in ["all","fix"]}
    print(result)
    seal(D/"rule-scores.json",result)
if __name__=="__main__":
    warnings.simplefilter("ignore")
    if sys.argv[1]=="run":run()
    grade()
