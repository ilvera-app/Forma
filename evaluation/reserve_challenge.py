"""Post-diagnosis, compare proposals against historical revisions over broader inputs."""
from .general2_tree import snapshot
from .general2_read import *
from discovery.field_think import normalize
from discovery.field_grade import batch
import difflib,subprocess,tempfile,itertools
def plans(i):
    versions=["0.0.0","1.2.3","1.0.0","1.2.3-a","1.2.3-alpha.9","1.2.3+build.2","2.7.0-rc.2+123"]
    for s in versions:
        setup=f"import semver\nv=semver.VersionInfo.parse({s!r})"
        if i==2:
            for op,arg in itertools.product(["==","!=","<",">","<=",">="],["0.0.0","1.2.3","2.7.0-rc.2", [1,2,3],(1,2,3),[3,4,0],(3,4,0),"3.0.0"]):
                yield dict(setup=setup,expr=f"v {op} {arg!r}")
        else:
            for arg in ["","a","b","beta","rc","0","test.1",None]:
                yield dict(setup=setup,expr=f"str(v.bump_prerelease({arg!r}))")
            yield dict(setup=setup,expr="str(v.bump_prerelease())")
            yield dict(setup=setup,expr="str(v.bump_build())")
def check(i):
    meta=read(P/"reserve-owner.json")[i]
    path=P/f"diagnosis/{i}.json"
    require(sha(path)==read(D/"diagnosis-lock.json")["predictions"][i],"locked")
    edit=read(path)["arms"]["proposal"]["edit"]
    before=project(meta)
    after=snapshot(meta["repo"],meta["fixed"])
    suite=list(plans(i))
    def run(files,patch=None):
        return [normalize(v)for j in range(0,len(suite),48)for v in batch(files,suite[j:j+48],patch)]
    a,b,p=run(before),run(after),run(before,edit)
    good=[j for j in range(len(suite))if a[j]and b[j]]
    file,l,h,text=edit
    src=before[file]
    new=src[:l]+text+src[h:]
    diff="".join(difflib.unified_diff(src.splitlines(True),new.splitlines(True),fromfile="a/"+file,tofile="b/"+file))
    dest=D/f"reserve-{i}.patch"
    atomic(dest,diff.encode())
    with tempfile.TemporaryDirectory()as root:
        f=Path(root)/file
        f.parent.mkdir(parents=True,exist_ok=True)
        f.write_bytes(src.encode())
        subprocess.run(["git","-c","core.autocrlf=false","apply",str(dest)],cwd=root,check=True)
        require(f.read_bytes()==new.encode(),"patch")
    return dict(uid=meta["uid"],base=meta["base"],n=len(suite),observed=len(good),matches=sum(p[j]==b[j]for j in good),
                losses=sum(a[j]==b[j]!=p[j]for j in good),changes=sum(a[j]!=b[j]for j in good),
                misses=[suite[j]["expr"]for j in good if p[j]!=b[j]][:4])
if __name__=="__main__":
    with ProcessPoolExecutor(2)as pool:res=list(pool.map(check,[2,27]))
    print(res)
    seal(D/"reserve-challenge.json",res)
