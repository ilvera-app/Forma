"""Exposed robustness diagnostic. Only checked standalone projections inside the restricted guest."""
from collections import Counter
import ast,sys,time,warnings
from .outside import TEST,OUT,texts,code
from .instruments import actual,generate
from forma import lab
from forma.paths import *
from forma.concepts import same

def references(repo):
    available={}
    for path,body in texts(repo):
        if not path.startswith("src/pydash/"):continue
        for node in code(body).body:
            if isinstance(node,ast.FunctionDef)and not node.decorator_list:
                available.setdefault(node.name,[]).append(node)
    return {k:v[0]for k,v in available.items()if len(v)==1}


def extract(bank,name):
    used=set()
    def visit(k):
        if k in used:return
        used.add(k)
        node=bank[k]
        for x in ast.walk(node):
            if isinstance(x,ast.Call)and isinstance(x.func,ast.Name)and x.func.id in bank:visit(x.func.id)
    visit(name)
    src="from __future__ import annotations\n"+"\n".join(ast.unparse(bank[k])for k in sorted(used))
    lab.limits(src,name)
    return src


def evaluate(worker):
    programs=read(TEST/"submissions.json")
    require(sha(TEST/"submissions.json")==read(OUT/"frozen-programs.json")["sealed"],"New submissions")
    bank=references("dgilland/pydash")
    grouped=read(TEST/"reserved.json")
    origins=read(TEST/"visible.json")
    records=[]
    for j,(k,r)in enumerate(grouped.items()):
        if j%3!=worker or r["repo"]!="dgilland/pydash":continue
        p=programs[k][0]
        record=dict(id=k,subject=r["name"],status="no submission")
        records.append(record)
        if not any(p[q] for q in ("simple","learned","prior")):continue
        try:
            record["status"]="unsupported source"
            src=extract(bank,r["name"])
            public=origins[k]+r["rows"]
            blocked=set(key(x)for x,_ in public)
            extra={}
            for args,_ in public[:5]:
                for v in generate(args):
                    if key(v)not in blocked and all(type(z)is not int or abs(z)<1024 for z in v):
                        extra[key(v)]=v
            tests=[extra[v] for v in sorted(extra)[:40]]
            record["status"]="insufficient novel calls"
            if len(tests)<12:continue
            record["status"]="reference disagrees or incomplete"
            expected,log=actual(src,r["name"],[x for x,y in public]+tests)
            if not all(key(x)in expected and same(expected[key(x)],y)for x,y in public):continue
            tests=[x for x in tests if key(x)in expected]
            record["status"]="insufficient results"
            if len(tests)<12:continue
            record.update(reference=log,n=len(tests),effects=key(expected),checks={})
            for text in sorted({p[m]for m in ("simple","learned","prior")if p[m]}):
                values,receipt=actual(text,"compute",tests)
                correct=sum(key(v)in values and same(values[key(v)],expected[key(v)])for v in tests)
                for m in ("simple","learned","prior"):
                    if p[m]==text:record["checks"][m]=dict(passed=correct==len(tests),matched=correct,receipt=receipt)
            record["status"]="scored"
        except (ValueError,TypeError,SyntaxError,KeyError,IndexError,OverflowError,RecursionError)as e:
            record["issue"]=type(e).__name__
    print(worker,Counter(r["status"]for r in records))
    print(seal(OUT/f"extra-{worker}.json",dict(script=sha(__file__),rows=records)))


def grade():
    rows=[r for i in range(3)for r in read(OUT/f"extra-{i}.json")["rows"]]
    require(len(set(r["id"]for r in rows))==len(rows)==122,"Incomplete study")
    origin={r["id"]:r["outcomes"]for r in read(OUT/"programs.json")["cases"]}
    checks=[r for r in rows if r["status"]=="scored"]
    tally={}
    for m in ("prior","simple","learned"):
        original=[r for r in checks if origin[r["id"]][m]["passed"]]
        tally[m]=dict(original=len(original),still_pass=sum(r["checks"][m]["passed"]for r in original),
                      lost=[r["subject"]for r in original if not r["checks"][m]["passed"]])
    print(len(checks),sum(r["n"]for r in checks),tally)
    print(seal(OUT/"extra.json",dict(code=sha(__file__),coverage=Counter(r["status"]for r in rows),
               measures=tally,calls=sum(r["n"]for r in checks))))


if __name__=="__main__":
    warnings.filterwarnings("ignore")
    if sys.argv[1]=="grade":grade()
    else:evaluate(int(sys.argv[1]))
