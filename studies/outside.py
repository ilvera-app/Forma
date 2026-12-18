"""Build the frozen human evidence roster. No imports from the test projects."""
from .unfamiliar import *
import keyword, warnings
from forma.experience import tasks
from forma.concepts import same
from forma.python_edge import identifier
from forma.paths import HOME,STATE
TEST=STATE/"unfamiliar"
OUT=HOME/"results"/"unfamiliar"


def code(s):
    try:return ast.parse(s)
    except SyntaxError:return ast.parse("")


def literal(x):
    return value(ast.literal_eval(x))


def dataset(repo):
    rows=collections.defaultdict(dict)
    broken=set();defs={}
    examples=collections.Counter()
    def add(name,args,result,mode):
        if not identifier(name)or name.startswith("_")or name not in defs:return
        args=[value(v)for v in args]
        y=value(result)
        if not 1<=len(args)<=4 or len(canonical([args,y]))>1800:return
        token=name,len(args)
        h=key(args)
        if h in rows[token]and not same(rows[token][h][1],y):broken.add(token);return
        rows[token][h]=(args,y)
        examples[mode]+=1
    files=list(texts(repo))
    for path,body in files:
        if not path.startswith(repo.split("/")[-1]+"/") and not path.startswith(("src/pydash/","more_itertools/")):continue
        if "test"in path:continue
        for node in code(body).body:
            if not isinstance(node,ast.FunctionDef)or node.name.startswith("_"):continue
            doc=ast.get_docstring(node)or""
            if node.name in defs:continue
            defs[node.name]=(path,doc)
    safe=(ValueError,TypeError,SyntaxError,KeyError,IndexError,AttributeError,OverflowError)
    for name,(path,doc)in defs.items():
        for x,y in re.findall(r">>> ([^\n]+)\n\s*([^\n]+)",doc):
            try:
                expr=ast.parse(x.strip(),mode="eval").body
                if isinstance(expr,ast.Call)and ast.unparse(expr.func).split(".")[-1]==name and not expr.keywords:
                    add(name,[literal(v)for v in expr.args],ast.literal_eval(y.strip()),"doc")
            except safe:pass
    for path,body in files:
        if "test"not in path:continue
        tree=code(body)
        for test in ast.walk(tree):
            if not isinstance(test,ast.FunctionDef)or not test.name.startswith("test_"):continue
            for check in test.body:
                if not isinstance(check,ast.Assert):continue
                expr=check.test
                if not isinstance(expr,ast.Compare)or len(expr.ops)!=1 or not isinstance(expr.ops[0],ast.Eq):continue
                call=expr.left
                if not isinstance(call,ast.Call)or call.keywords:continue
                func=ast.unparse(call.func)
                if "."in func and not func.startswith(("_." ,"pydash.","toolz.","funcy.")):continue
                name=func.split(".")[-1]
                if name not in defs:continue
                rhs=expr.comparators[0]
                try:add(name,[literal(v)for v in call.args],literal(rhs),"assert")
                except safe:pass
                if ast.unparse(rhs)!="expected"or len(call.args)!=1 or len(test.decorator_list)!=1:continue
                arg=ast.unparse(call.args[0])
                dec=test.decorator_list[0]
                try:
                    if arg not in ("*case","case")or not ast.unparse(dec.func).endswith("parametrize"):continue
                    if ast.literal_eval(dec.args[0]).replace(" ","")!="case,expected":continue
                    cases=dec.args[1].elts
                except safe:continue
                for item in cases:
                    try:
                        data,y=ast.literal_eval(item)
                        if arg=="*case"and not isinstance(data,(list,tuple)):continue
                        add(name,list(data)if arg=="*case"else[data],y,"params")
                    except safe:pass
    return defs,rows,broken,examples


def main():
    warnings.filterwarnings("ignore")
    fit=[v for v in tasks()if v["split"]=="fit"and v["eligible"]]
    exclude={v["name"].lower()for v in fit}
    seen={key(sorted(key([x,y])for x,y in v["rows"]))for v in fit}
    questions={};answers={};language=[];summary={};dupes=set()
    for repo in list(PINS)[:5]:
        defs,rows,broken,examples=dataset(repo)
        stats=collections.Counter()
        stats["definitions"]=len(defs)
        for name,(path,doc)in defs.items():
            if name.lower()in exclude:stats["train_name"]+=1;continue
            text=doc.split(">>>")[0].split("\n\n")[0]
            text=re.sub(re.escape(name), "operation", text, flags=re.I)
            text=" ".join(text.split())[:400]
            if len(text)>=36 and len(text.split())>=6 and text not in dupes and identifier(name):
                dupes.add(text)
                language.append([repo,name,text])
                stats["intent"]+=1
            buckets=[(len(v),-k)for (n,k),v in rows.items()if n==name and(n,k)not in broken]
            if not buckets or max(buckets)[0]<3:continue
            count,m=max(buckets)
            table=rows[name,-m]
            sig=key(sorted(key(row)for row in table.values()))
            if sig in seen:stats["duplicate"]+=1;continue
            seen.add(sig)
            ordered=sorted(table.values(),key=lambda z:key(["held-v1",repo,name,z[0]]))
            boundary=max(2,min(10,count*2//3))
            token=key([repo,name,path])
            questions[token]=ordered[:boundary]
            answers[token]=dict(repo=repo,name=name,rows=ordered[boundary:])
            stats["eligible"]+=1
        print(repo,stats,examples)
        summary[repo]=stats
    # Training descriptions are entirely from the earlier fit groups.
    train=seal(TEST/"learn.json",[[v["name"],v["prompt"],v["rows"]]for v in fit])
    print(seal(OUT/"data.json",dict(train=train,protocol=sha(HOME/"studies/TRANSFER_RUN.md"),script=sha(__file__),
        projects={k:dict(version=PINS[k],source=sha(get(k)))for k in summary},counts=summary,
        observations=seal(TEST/"visible.json",questions),hidden=seal(TEST/"reserved.json",answers),
        roles=seal(TEST/"roles.json",language))))
if __name__=="__main__":main()
