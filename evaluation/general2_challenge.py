"""Post-diagnosis sweep on the two repaired public reports. No credit on the blind score."""
from .general2_tree import snapshot
from .general2_read import *
from discovery.field_grade import batch
from discovery.field_think import normalize
from .growth_cases import expanded
import difflib,ast,itertools,tempfile,subprocess
def challenge(i):
    if i==7:
        setup="from marshmallow import Schema, fields\nclass Example(Schema):\n    url = fields.Url(schemes={'file'})"
        for scheme in sorted(set(map("".join,itertools.product(*zip("file","FILE"))))|{"http","https","abc"}):
            for rest in (":///path/to/a",":///Some/Case","://localhost/path","://host.example","",":///",":///a b","://",":/tmp/x"):
                yield dict(setup=setup,expr=f"Example().load({{'url':{(scheme+rest)!r}}})")
    if i==8:
        for version in ("1.2.3","1.2.3-rc.1","1.2.3+build","1.2.3-rc.1+build"):
            setup=f"from semver import Version\nv=Version.parse({version!r})"
            for j in range(-1,7):yield dict(setup=setup,expr=f"v[{j}]")
            for a,b in itertools.product(["","-1","0","1","2","3","4","5","6"],repeat=2):
                yield dict(setup=setup,expr=f"v[{a}:{b}]")
def grade(i):
    warnings.simplefilter("ignore")
    answer=read(P/"followup.json")[i]
    row=read(P/"owner.json")[i]
    files=project(row)
    fixed=snapshot(row["repo"],row["fixed"])
    path,a,b,text=answer["edit"]
    source=files[path]
    result=source[:a]+text+source[b:]
    diff="".join(difflib.unified_diff(source.splitlines(True),result.splitlines(True),fromfile="a/"+path,tofile="b/"+path))
    artifact=D/f"example-{i}.patch"
    atomic(artifact,diff.encode())
    with tempfile.TemporaryDirectory()as tmp:
        target=Path(tmp)/path
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(source.encode())
        subprocess.run(["git","-c","core.autocrlf=false","apply",str(artifact)],cwd=tmp,check=True)
        require(target.read_bytes()==result.encode(),"patch")
    pkt=read(P/f"intake/{i}.json")
    public=[answer["goal"]]+[v["test"]for v in pkt["controls"]]
    suite=public+list(challenge(i))
    def run(files,edit=None):
        out=[]
        for j in range(0,len(suite),48):
            out+=list(map(normalize,batch(files,suite[j:j+48],edit)))
        return out
    base=run(files)
    ref=run(fixed)
    new=run(files,answer["edit"])
    ids=range(len(public),len(suite))
    ok=[j for j in ids if base[j]and ref[j]]
    changes=[j for j in ok if base[j]!=ref[j]]
    return dict(uid=row["uid"],base=row["base"],fixed=row["fixed"],report=bool(ref[0]and new[0]==ref[0]!=base[0]),
         controls=len(public)-1,kept=sum(new[j]==base[j]for j in range(1,len(public))),
         n=len(ids),observed=len(ok),matches=sum(new[j]==ref[j]for j in ok),fixed_changes=sum(new[j]==ref[j]for j in changes),
         changes=len(changes),regressions=sum(new[j]!=ref[j]and base[j]==ref[j]for j in ok),
         exceptions=[suite[j]["expr"]for j in ok if new[j]!=ref[j]][:5])
if __name__=="__main__":
    require(key(read(P/"followup.json"))==read(D/"followup-lock.json")["answers"],"lock")
    with ProcessPoolExecutor(2)as pool:rows=list(pool.map(grade,[7,8]))
    print(rows)
    seal(D/"challenge.json",dict(rows=rows,diagnostic=sha(__file__)))
