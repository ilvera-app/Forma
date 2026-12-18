"""Post-diagnosis transfer across report-named configurations. No access to later sources when proposing."""
from .guard_replay import *
from discovery.guard_transfer import search
from discovery.field_grade import batch
from discovery.field_checks import claims
from .general2_sources import pin
from forma.paths import *
import difflib,ast,re,tempfile,subprocess
def neighbors(brief,p):
    names=set(re.findall(r"\b[A-Z]{2,6}\b",brief.partition("\n")[0]))
    root=ast.parse(p["expr"],mode="eval")
    for n in ast.walk(root):
        if not isinstance(n,ast.Constant)or not isinstance(n.value,str)or n.value.upper()not in names:continue
        orig=n.value
        for word in sorted(names-{orig.upper()}):
            n.value=word.lower()if orig.islower()else word
            yield dict(p,expr=ast.unparse(root))
        n.value=orig
def predict():
    results=[]
    for i,t in enumerate(tasks()):
        proposal=read(LEDGER/f"{i:04}.json")["answers"]["analogy"]["proposal"]
        if not proposal:continue
        p=base(i)["sample"]["test"]
        files=project(t)
        probes=list(neighbors(t["brief"],p))
        edits=[proposal["edit"]]
        tests=[p]
        if probes:
            old=execute(files,probes,track=True)
            for q,v in zip(probes,old[0]if old else []):
                if not normalize(v)or judge(q,v)!="fail":continue
                candidate=search(files,dict(test=q,old=normalize(v),controls=[]),v["lines"])["proposal"]
                if not candidate or candidate["edit"][3]!=edits[0][3]:continue
                if candidate["edit"][0]in {a[0]for a in edits}:continue
                edits.append(candidate["edit"])
                tests.append(q)
        results.append(dict(i=i,edits=edits,tests=tests))
    seal(LEDGER/"paired.json",results)
    seal(ROOT/"paired-lock.json",dict(outputs=key(results),program=sha(__file__)))
def grade():
    from discovery.field_owner import snapshot
    results=read(LEDGER/"paired.json")
    require(key(results)==read(ROOT/"paired-lock.json")["outputs"],"lock")
    scores=[]
    for r in results:
        i=r["i"]
        meta=read(BASE/"judge/issues.json")[i]
        old=project(meta)
        fixed=snapshot(meta["repo"],meta["fixed"])
        patched=old.copy()
        diff=""
        for path,a,b,txt in r["edits"]:
            patched[path]=old[path][:a]+txt+old[path][b:]
            diff+="".join(difflib.unified_diff(old[path].splitlines(True),patched[path].splitlines(True),fromfile="a/"+path,tofile="b/"+path))
        f=ROOT/f"paired-{i}.patch"
        atomic(f,diff.encode())
        with tempfile.TemporaryDirectory()as root:
            for path,*_ in r["edits"]:
                dst=Path(root)/path
                dst.parent.mkdir(parents=True,exist_ok=True)
                dst.write_bytes(old[path].encode())
            subprocess.run(["git","-c","core.autocrlf=false","apply",str(f)],cwd=root,check=True)
            for path,*_ in r["edits"]:require((Path(root)/path).read_bytes()==patched[path].encode(),"patch")
        changed={k for k in set(old)|set(fixed)if old.get(k)!=fixed.get(k)}
        known={semantic(q)for q in claims(old)}
        extra=[q for q in claims(fixed,changed)if semantic(q)not in known][:32]
        controls=[q["test"]for q in base(i)["sample"]["controls"]]
        suite=r["tests"]+controls+extra
        a,b,y=[batch(files,suite)for files in [old,fixed,patched]]
        indices=list(range(len(suite)))
        altered=[j for j in indices if normalize(a[j])and normalize(b[j])and normalize(a[j])!=normalize(b[j])]
        same=[j for j in indices if normalize(a[j])and normalize(b[j])==normalize(a[j])]
        scores.append(dict(i=i,uid=meta["uid"],base=meta["base"],fixed=meta["fixed"],edits=len(r["edits"]),reported=len(r["tests"]),
            matched=sum(normalize(y[j])==normalize(b[j])and bool(normalize(b[j]))for j in range(len(r["tests"]))),
            changed=len(altered),repaired=sum(normalize(b[j])==normalize(y[j])for j in altered),
            controls=len(same),kept=sum(normalize(y[j])==normalize(b[j])for j in same),n=len(suite)))
    print(scores)
    seal(ROOT/"paired-scores.json",scores)
if __name__=="__main__":
    warnings.simplefilter("ignore")
    if sys.argv[1]=="run":predict()
    grade()
