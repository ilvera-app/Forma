"""Post-lock structural review. No feedback or changes to primary grading."""
from .growth_score import *
import ast
def syntax(s):
    try:return ast.dump(ast.parse(s),include_attributes=False)
    except (ValueError,SyntaxError,RecursionError):return None
def statements(s):
    try:
        tree=ast.parse(s)
        return {(fn.name,fn.lineno,fn.end_lineno):ast.dump(fn,include_attributes=False)
          for fn in ast.walk(tree)if isinstance(fn,(ast.FunctionDef,ast.AsyncFunctionDef))}
    except (ValueError,SyntaxError,RecursionError):return {}
def main():
    warnings.simplefilter("ignore")
    p=design()
    lock=read(D/"lock.json")
    jobs=read(D/"harvest.json")["jobs"]
    rows=[]
    for i,digest in zip(p["jobs"],lock["outputs"],strict=True):
        f=P/"proposals"/f"{i}.json"
        require(sha(f)==digest,"lock")
        r=read(f)
        original=get(jobs[i])
        row=dict(i=i,repo=original["repo"],commit=original["commit"])
        for arm,o in r["results"].items():
            stats=dict(same_function=False,same_file=False)
            if o["edit"]:
                path,lo,hi,text=o["edit"]
                before=original["source"][path]
                candidate=before[:lo]+text+before[hi:]
                after=original["changes"].get(path,"")
                line=before.count("\n",0,lo)+1
                fixed=set(statements(after).values())
                bug=set(statements(before).values())
                changes=[(name,body)for (name,a,b),body in statements(candidate).items()
                         if a<=line<=b and body not in bug]
                stats.update(same_function=any(body in fixed for _,body in changes),
                   same_file=bool(syntax(after)and syntax(after)==syntax(candidate)and syntax(candidate)!=syntax(before)),
                   path=path,line=line,op=o["op"])
            row[arm]=stats
        rows.append(row)
    summary={a:{k:sum(r[a][k]for r in rows)for k in ["same_function","same_file"]}for a in ARMS}
    print(summary)
    seal(D/"equivalence.json",dict(summary=summary,rows=rows))
if __name__=="__main__":main()
