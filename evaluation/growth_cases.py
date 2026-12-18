"""Create public-test tasks from previously unseen repositories. No revision enters prediction."""
from .growth_tree import *
from discovery.field_checks import claims,semantic
from intent_core.readout import arrange,repository
from intent_core.guest import validate
from intent_core.algebra import make
from collections import Counter
import ast,copy,warnings,zlib,random
def expanded(files,only):
    yield from claims(files,only)
    idx=repository(files)
    for path in only:
        if path not in files or "test"not in path.lower():continue
        try:tree=ast.parse(files[path])
        except Exception:continue
        top=[n for n in tree.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.Assign))]
        for fn in ast.walk(tree):
            if not isinstance(fn,ast.FunctionDef)or not fn.name.startswith("test"):continue
            for d in fn.decorator_list:
                if not isinstance(d,ast.Call)or getattr(d.func,"attr","")!="parametrize"or len(d.args)<2:continue
                try:
                    names=ast.literal_eval(d.args[0])
                    if isinstance(names,str):names=names.replace(" ","").split(",")
                    if not isinstance(d.args[1],(ast.List,ast.Tuple)):continue
                    for val in d.args[1].elts[:100]:
                        if isinstance(val,ast.Call)and getattr(val.func,"attr","")=="param":vs=val.args
                        elif len(names)==1:vs=[val]
                        elif isinstance(val,(ast.List,ast.Tuple)):vs=val.elts
                        else:continue
                        if len(names)!=len(vs):continue
                        for q in vs:ast.literal_eval(q)
                        lookup=dict(zip(names,vs))
                        class Sub(ast.NodeTransformer):
                            def visit_Name(self,n):return lookup.get(n.id,n)
                        st=top.copy()
                        for n in fn.body:
                            t=Sub().visit(copy.deepcopy(n))
                            if isinstance(t,ast.Assign):st.append(t)
                            if not isinstance(t,ast.Assert):continue
                            expr=ast.unparse(t.test)
                            setup=arrange(st,t.test,idx)
                            validate(setup,expr,idx[0])
                            yield dict(make(setup,expr,"predicate",True,0,90,"parameterized assertion"),path=path)
                except Exception:continue
def harvest(repo):
    warnings.simplefilter("ignore")
    meta=git(repo,["log","--no-merges","--format=ZZZ%H %P %s","--name-only","--","*.py"]).decode(errors="replace")
    found=[]
    for group in meta.split("ZZZ")[1:]:
        head,*paths=group.splitlines()
        parts=head.split(" ",2)
        if len(parts)!=3 or len(parts[1])!=40:continue
        commit,parent,subject=parts
        if not re.search(r"\b(fix\w*|bug\w*|incorrect\w*|wrong|correct\w*|avoid\w*|prevent\w*|regression|handle\w*)\b",subject,re.I):continue
        if re.search(r"\b(typo|docs?|lint|style|formatting|build|ci|mypy|tox|security|CVE|vulnerab\w*|exploit\w*|denial)\b",subject,re.I):continue
        tests={p for p in paths if "test"in p.lower()and p.endswith(".py")}
        impl={p for p in paths if p.endswith(".py")and p not in tests and not p.startswith(("docs","setup","examples"))}
        if not tests or not impl or len(impl)>4:continue
        try:
            a=snapshot(repo,parent)
            b=snapshot(repo,commit)
            before={key(semantic(x)):x for x in expanded(a,sorted(tests))}
            added={key(semantic(x)):x for x in expanded(b,sorted(tests))if key(semantic(x))not in before}
            if not added:continue
            f=P/"owner"/(commit+".bin")
            payload=dict(repo=repo,parent=parent,commit=commit,added=list(added.values())[:48],before=list(before.values())[:500],
                         impl=sorted(impl),source=a,changes={k:b[k]for k in impl if k in b})
            if not f.exists():atomic(f,zlib.compress(canonical(payload),3))
            found.append([commit,sha(f)])
            if len(found)==16:break
        except Exception:continue
    print(repo,len(found),flush=True)
    return found
def get(job):
    f=P/"owner"/(job[0]+".bin")
    require(sha(f)==job[1],"changed")
    return json.loads(zlib.decompress(f.read_bytes()))
if __name__=="__main__":
    with concurrent.futures.ThreadPoolExecutor(4)as pool:groups=list(pool.map(harvest,REPOS))
    jobs=sum(groups,[])
    random.Random(463935).shuffle(jobs)
    seal(D/"harvest.json",dict(files=[sha(__file__),sha(HOME/"evaluation/growth_tree.py")],repos=REPOS,n=list(map(len,groups)),jobs=jobs))
