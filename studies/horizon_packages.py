"""Repair a missing implementation inside a release, with developer examples separated by the owner."""
from .horizon_trials import *
from .horizon_sources import files
from forma.horizon_project import GuidedProject
from forma.adaptive_engine import AdaptiveEngineer, Settings
from forma.horizon_policy import Policy
from forma.history import History
from forma.project import File
import warnings,re,difflib


def contracts():
    return [t for t in population("creation")if t["group"]=="contracts"]


def source_tree(t):
    # The worker never reads the archive or sees this unmodified tree.
    contents={}
    dropped=Counter()
    for path,b in files("projects",t["package"]):
        rel=path.split("/",1)[-1]
        if "test"in rel.lower()or any(w in rel.split("/")for w in ("build","docs","examples","benchmarks")):continue
        try:
            src=b.decode("utf-8-sig")
            tree=ast.parse(src)
            if path==t["file"]:
                target,=[f for f in tree.body if isinstance(f,ast.FunctionDef)and f.name==t["name"]]
                first=(target.args.posonlyargs+target.args.args)[0].arg
                target.body=[ast.Return(value=ast.Name(id=first,ctx=ast.Load()))]
            for node in ast.walk(tree):
                if isinstance(node,(ast.Module,ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef))and ast.get_docstring(node)is not None:
                    node.body=node.body[1:]or [ast.Pass()]
            contents[rel]=ast.unparse(ast.fix_missing_locations(tree))+"\n"
        except (ValueError,SyntaxError,RecursionError,UnicodeError,TypeError,IndexError)as e:
            dropped[type(e).__name__]+=1
    dest=t["file"].split("/",1)[-1]
    require(dest in contents,"Target unavailable")
    name=t["name"]
    module=dest[:-3].replace("/",".")
    checks=["from "+module+" import "+name,"","def test_"+name+"():"]
    for x,y in visible(t):
        checks.append("    assert "+name+"("+", ".join(repr(z)for z in x)+") == "+repr(y))
    contents["test_public_evidence.py"]="\n".join(checks)+"\n"
    return contents,dropped,dest


def respond(agent,policy,packet):
    pr=GuidedProject.from_text("fixture",packet["contents"])
    pr.policy=policy
    with tempfile.TemporaryDirectory()as d:
        with History(Path(d)/"fresh.sqlite")as h:
            r=agent.work(h,pr,packet["brief"],Settings(budget=320,parallel=1,dream_steps=1,deadline_ms=18000),
                         protected=("test_public_evidence.py",))
            verdict=r.brief["decision"]
            patch=r.files.get("proposal.patch",b"").decode()
            return dict(revision=pr.revision,files=len(pr.files),status=verdict["status"],patch=patch,
                        chosen=bool(verdict.get("chosen")),audit=h.audit()["head"])


def worker():
    ready()
    policy=Policy(WEIGHTS)
    agent=AdaptiveEngineer(policy)
    for line in sys.stdin.buffer:
        try:reply=respond(agent,policy,json.loads(line))
        except Exception as e:reply=dict(status="error",error=type(e).__name__+" "+str(e)[:200])
        sys.stdout.buffer.write(canonical(reply)+b"\n")
        sys.stdout.buffer.flush()


def trial_package(j):
    ready()
    warnings.simplefilter("ignore")
    tasks=contracts()
    with subprocess.Popen([sys.executable,"-B","-u","-m","studies.horizon_packages","worker"],
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE)as p:
        for i in range(j,len(tasks),WORKERS):
            f=STORE/"packages"/f"{i:04}.json"
            if f.exists():continue
            t=tasks[i]
            start=time.perf_counter()
            try:
                contents,dropped,dest=source_tree(t)
                packet=dict(contents=contents,brief="Repair "+t["name"]+". "+t["brief"])
                p.stdin.write(canonical(packet)+b"\n")
                p.stdin.flush()
                answer=json.loads(p.stdout.readline())
                answer.update(dropped=dropped,request=key(packet),base=contents[dest],dest=dest)
            except (ValueError,SyntaxError,RecursionError,UnicodeError,TypeError,IndexError)as e:
                answer=dict(status="input error",error=str(e)[:160])
            seal(f,dict(answer,id=t["id"],lock=sha(RESULT/"lock.json"),seconds=time.perf_counter()-start))
            print(i,answer["status"],flush=True)
        p.stdin.close()
    require(p.returncode==0,"Worker failure")


def apply_patch(base,dest,patch):
    lines=patch.splitlines(keepends=True)
    require([s.rstrip()for s in lines[:2]]==["--- a/"+dest,"+++ b/"+dest],"Unexpected target")
    raw=base.splitlines(keepends=True)
    out=[]
    cursor=0
    for line in lines[2:]:
        if line.startswith("@@"):
            a,b=re.match(r"^@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@",line).groups()
            pos=int(a)-1
            require(pos>=cursor,"Overlap")
            out.extend(raw[cursor:pos])
            cursor=pos
            require(len(out)==int(b)-1,"Incorrect offset")
        else:
            require(line[0]in "+- ","Unknown diff")
            if line[0]!="+": 
                require(raw[cursor]==line[1:],"Wrong context")
                cursor+=1
            if line[0]!="-":out.append(line[1:])
    return "".join(out+raw[cursor:])


def grade_package():
    ready()
    tasks=contracts()
    fs=[STORE/"packages"/f"{i:04}.json" for i in range(len(tasks))]
    hashes=[sha(p)for p in fs]
    seal(RESULT/"packages-lock.json",hashes)
    ledger=[]
    for f,t,s in zip(fs,tasks,hashes,strict=True):
        doc=read(f)
        require(sha(f)==s and t["id"]==doc["id"]and doc["lock"]==sha(RESULT/"lock.json"),"Changed fixture")
        r=dict(id=t["id"],package=t["package"],identity=all(lab.equal(x[0],y)for x,y in t["rows"]),status=doc["status"],files=doc.get("files",0),seconds=doc["seconds"])
        if doc.get("patch"):
            try:
                updated=apply_patch(doc["base"],doc["dest"],doc["patch"])
                a,b=ast.parse(doc["base"]),ast.parse(updated)
                def extract(tree):
                    fn,=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name==t["name"]]
                    body=ast.unparse(fn)
                    fn.body=[]
                    return body
                extract(a)
                code=extract(b)
                require(ast.dump(a)==ast.dump(b),"Changes outside body")
                (batch,),_=lab.execute([code],t["name"],[x for x,y in t["rows"]],mode="exact")
                r["assessment"]="pass"if batch.matched([y for x,y in t["rows"]])else "wrong"
            except Exception as e:
                r.update(assessment="unverified",why=str(e)[:200])
        else:r["assessment"]="error"if "error"in doc["status"]else "hold"
        ledger.append(r)
    totals=Counter(x["assessment"] for x in ledger)
    seal(RESULT/"packages.json",dict(ledger=ledger,totals=totals,states=Counter(r["status"]for r in ledger)))
    print(totals)


if __name__=="__main__":
    if sys.argv[1]=="worker":worker()
    elif sys.argv[1]=="grade":grade_package()
    else:trial_package(int(sys.argv[1]))
