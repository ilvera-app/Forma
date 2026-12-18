"""Match patch artifacts to evaluated sources. Recheck extractable project assertions."""
from .growth_challenge import files,D,P,read,batch,require,seal,key
from .growth_cases import expanded
from discovery.field_think import judge,normalize
from pathlib import Path
import zlib,json,tempfile,subprocess
def main():
    job,path,members=files()
    data=json.loads(zlib.decompress((P/"public/90.bin").read_bytes()))
    tests=[data["test"]]+[v["test"]for v in data["controls"]]+job["added"]+job["before"]
    tests+=list(expanded(job["source"],[path]))
    seen={}
    for t in tests:
        if "nth_combination_with_replacement"in t["expr"]or t in tests[:1+len(data["controls"])]:
            seen[key(t)]=t
    suite=list(seen.values())
    original=job["source"]
    fixed=original|job["changes"]
    reference=batch(fixed,suite)
    valid=[j for j,t in enumerate(suite)if judge(t,reference[j])=="pass"and normalize(reference[j])]
    require(0 in valid,"missing issue")
    results={}
    for i,name in enumerate(["followup","simplified"]):
        with tempfile.TemporaryDirectory()as tmp:
            target=Path(tmp)/path
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(original[path].encode())
            patch=D/(name+".patch")
            for args in [["--check"],[]]:
                subprocess.run(["git","-c","core.autocrlf=false","apply",*args,str(patch)],cwd=tmp,check=True)
            require(target.read_bytes()==members[i].encode(),"patch differs")
        observed=batch(original|{path:members[i]},suite)
        results[name]=dict(matched=sum(normalize(observed[j])==normalize(reference[j])for j in valid),total=len(valid),
            issued=normalize(observed[0])==normalize(reference[0]),extracted=len(suite),apply=True)
    print(results)
    seal(D/"patchcheck.json",results)
if __name__=="__main__":main()
