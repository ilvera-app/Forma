"""Assisted follow-up for a previously scored case. Not part of blind results."""
from discovery.growth_intervene import improve
from .growth_source import *
import zlib,difflib
def main():
    i=90
    f=P/f"proposals/{i}.json"
    require(sha(f)==read(D/"lock.json")["outputs"][read(D/"public.json")["jobs"].index(i)],"old lock")
    plan=read(f)["results"]["updated"]["edit"]
    data=json.loads(zlib.decompress((P/f"public/{i}.bin").read_bytes()))
    result=improve(data["source"],plan,data["test"]["expr"])
    print({k:v for k,v in (result or {}).items()if k!="inputs"})
    if result:
        path,l,h,text=plan
        src=data["source"][path]
        revised=src[:l]+text+src[h:]
        revised=revised[:result["start"]]+result["expression"]+revised[result["end"]:]
        diff="".join(difflib.unified_diff(src.splitlines(True),revised.splitlines(True),fromfile="a/"+path,tofile="b/"+path))
        atomic(D/"followup.patch",diff.encode())
        seal(D/"followup.json",dict(result=result,source=key(revised),original=sha(f),model=sha(HOME/"discovery/growth_intervene.py")))
if __name__=="__main__":main()
