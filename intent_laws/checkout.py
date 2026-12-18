"""Repository-only diagnosis and conditional repair preview for a single anchored fixed-point claim."""
from . import tables,relations,critic
from forma.paths import *
import sys,contextlib,zlib,ast


def inspect(text,read_file,tests):
    proposal=relations.investigate(text,read_file)
    if not proposal.get("code"):return dict(status=proposal["status"],patch=None)
    law,=relations.extract(text)
    path,source,fn=relations.resolve(law,read_file)
    require(path==proposal["path"]and key(source)==proposal["source"],"Changed checkout")
    try:
        evidence=tables.replay(text,read_file,tests,proposal["code"])
    except ValueError as ex:
        return dict(status="needs evidence",reason=str(ex),patch=None)
    if not evidence["base"]or not evidence["preview"]:
        return dict(status="needs evidence",reason="unstable baseline or regression",patch=None,evidence=evidence)
    anchors=proposal["inferred"]+[(r["x"],r["y"])for r in evidence["rows"]]
    report=critic.critic(ast.unparse(fn),proposal["code"],law,anchors)
    if report.get("conflicts")and report.get("alternatives_checked"):
        # Prefer an input the reporter has actually seen over a less realistic synthetic witness.
        observed=law.observed
        f,g=relations.evaluate([ast.unparse(fn),proposal["code"]],law.name,[observed])
        if f==[observed]and len(g)==1 and g[0]is not None and g[0]!=observed:
            report.update(input=observed,previous=observed,candidate=g[0],alternative=observed,
                  question=f"Should {law.name}({observed!r}) preserve {observed!r} or normalize it to {g[0]!r}?")
    ok=report["status"]=="bounded only"and proposal["status"]=="bounded preview"
    return dict(status="bounded preview"if ok else "needs evidence",law=proposal["law"],before=proposal["before"],
                evidence=evidence,review=report,patch=proposal["patch"]if ok else None)


def demo():
    from .induction import LOCAL,OUT,DEV
    from studies.horizon_index import open_tree,open_db
    import warnings
    warnings.simplefilter("ignore")
    task=next(t for t in read(LOCAL/"requests.json")if t["id"]==DEV)
    paths=dict(open_tree(task["repo"])[DEV])
    with contextlib.closing(open_db(task["repo"]))as con:
        def load(path):
            if path not in paths:return
            f=con.execute("select code from sources where hash=?",(paths[path],)).fetchone()
            return zlib.decompress(f[0]).decode()if f else None
        tests=((p,s)for p in paths if "test"in p and (s:=load(p)))
        r=inspect(task["brief"],load,tests)
    print(r["status"],r.get("reason"),r.get("evidence",{}).get("count"),r.get("review"))
    require(r["status"]=="needs evidence"and r["patch"]is None and r["evidence"]["count"]>0 and r["review"]["question"],"Missing challenge")
    seal(OUT/"checkout.json",dict(posthoc=True,id=DEV,revision=task["commit"],result=r,source=sha(__file__),compiler=sha(tables.__file__)))


def local(root,text):
    root=Path(root).resolve(strict=True)
    def load(name):
        p=(root/name).resolve()
        require(p.is_relative_to(root),"Invalid source")
        if p.is_file():return p.read_text(encoding="utf-8")
    tests=((p.relative_to(root).as_posix(),body)for p in root.rglob("*.py")if "test"in p.relative_to(root).as_posix()
           and not p.is_symlink()and p.stat().st_size<=512000 and (body:=load(p)))
    return inspect(text,load,tests)


if __name__=="__main__":
    if sys.argv[1]=="--demo":demo()
    else:print(json.dumps(local(sys.argv[1],Path(sys.argv[2]).read_text(encoding="utf-8")),indent=2))
