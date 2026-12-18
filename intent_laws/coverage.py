"""Post-lock oracle audit only. Could the current parser even read the missing developer assertions?"""
from .induction import *
from forma.intent import test_call
from studies.horizon_index import open_tree,open_db,zlib
import contextlib


def replay(src,patch):
    old=src.splitlines()
    out=[]
    positions=set()
    ptr=0
    active=False
    for s in patch.splitlines():
        if s.startswith("@@"):
            a,b=re.match(r"^@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@",s).groups()
            off=max(0,int(a)-1)
            require(ptr<=off,"overlap")
            out.extend(old[ptr:off]);ptr=off
            require(len(out)==max(0,int(b)-1),"offset")
            active=True
        elif active and not s.startswith("\\"):
            require(s and s[0]in " +-","invalid hunk")
            if s[0]!="+":
                require(ptr<len(old)and old[ptr]==s[1:],"unmatched context")
                ptr+=1
            if s[0]!="-":
                out.append(s[1:])
                if s[0]=="+"and s[1:].strip()and not s[1:].lstrip().startswith("#"):positions.add(len(out))
    require(active,"no edits")
    return ast.parse("\n".join(out+old[ptr:])),positions


def identify(tree,lines):
    found=Counter()
    for node in ast.walk(tree):
        if not isinstance(node,(ast.Assert,ast.Expr,ast.With)):continue
        end=node.end_lineno if not isinstance(node,ast.With)else node.items[-1].context_expr.end_lineno
        if not any(node.lineno<=j<=end for j in lines):continue
        if isinstance(node,ast.With):
            if any(isinstance(t,ast.Call)and re.search(r"raises|warns",ast.unparse(t.func),re.I)for it in node.items for t in ast.walk(it.context_expr)):
                found["exception_context"]+=1
            continue
        if isinstance(node,ast.Expr):
            if not isinstance(node.value,ast.Call)or "assert"not in ast.unparse(node.value.func).lower():continue
        found["assertions"]+=1
        try:
            name,parsed=test_call(node)
        except Exception:
            found["parser_error"]+=1
            continue
        if parsed:found["literal_accepted"]+=1
        else:found["unrepresented"]+=1
        pred=node.value if isinstance(node,ast.Expr)else node.test
        everything=list(ast.walk(pred))
        if any(isinstance(x,ast.Call)and isinstance(x.func,ast.Attribute)and "assert"not in x.func.attr.lower()for x in everything):found["method_or_namespace"]+=1
        if any(isinstance(x,ast.Call)and x.keywords for x in everything):found["keyword"]+=1
        if any(isinstance(x,ast.Name)and x.id=="self"for x in everything):found["instance_context"]+=1
    return found


def run():
    warnings.simplefilter("ignore")
    require(read(OUT/"lock.json")["predictions"]==sha(CACHE/"predictions.json"),"Predictions not locked")
    patches={r["instance_id"]:r["test_patch"]for r in rows("archive")}
    requests=public()
    cases=[]
    for repo in sorted({r["repo"]for r in requests}):
        tree=open_tree(repo)
        with contextlib.closing(open_db(repo))as con:
            for r in requests:
                if r["repo"]!=repo:continue
                names=dict(tree[r["id"]])
                found=Counter()
                for diff in re.split("^diff --git ",patches[r["id"]],flags=re.M):
                    match=re.search(r"^\+\+\+ b/(.+\.py)$",diff,re.M)
                    if not match:continue
                    found["python_files"]+=1
                    dest=match[1]
                    try:
                        if dest in names:
                            blob=con.execute("select code from sources where hash=?",(names[dest],)).fetchone()
                            require(bool(blob),"missing")
                            src=zlib.decompress(blob[0]).decode("utf-8-sig")
                        else:
                            require("--- /dev/null"in diff,"missing base")
                            src=""
                        parsed,positions=replay(src,diff)
                        found.update(identify(parsed,positions))
                        found["parsed_files"]+=1
                    except (ValueError,SyntaxError,RecursionError,AttributeError,IndexError,TypeError):
                        found["unavailable"]+=1
                cases.append(dict(id=r["id"],repo=repo,counts=found))
    summary=Counter()
    stats=Counter()
    for item in cases:
        c=item["counts"]
        summary.update(c.keys())
        stats.update(c)
        summary["assertions_without_accepted"]+=int(c["assertions"]>0 and not c["literal_accepted"])
    report=dict(posthoc=True,cases=len(cases),requests=summary,nodes=stats,source=sha(__file__),rows=cases)
    seal(OUT/"coverage.json",report)
    print(summary,stats)


if __name__=="__main__":run()
