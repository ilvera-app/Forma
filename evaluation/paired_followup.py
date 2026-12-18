"""Development only. Revisit all detected paired contracts with broader input coverage."""
from evaluation.grounded_run import *
from discovery.contrast_contract import reconsider
from discovery.repo_context import context
import difflib
def work():
    warnings.simplefilter("ignore")
    selected=[]
    for f in sorted((OUT/"replay").glob("issue-*.json")):
        v=read(f)
        pkt=v["pkt"]
        if pkt.get("goal",{}).get("reason")!="paired comparison":continue
        i=int(f.stem.split("-")[1])
        files=project(read(P/"public.json")[i])
        with context():ans=reconsider(files,pkt,v["arms"]["active"])
        if not ans:continue
        print(i,ans["n"],ans["options"],flush=True)
        if ans["choice"]:
            path,a,b,txt=ans["choice"]["edit"]
            src=files[path]
            diff="".join(difflib.unified_diff(src.splitlines(True),(src[:a]+txt+src[b:]).splitlines(True),fromfile="a/"+path,tofile="b/"+path))
            from forma.paths import atomic
            atomic(ROOT/f"review-{i}.patch",diff.encode())
        selected.append(dict(i=i,**ans))
    seal(ROOT/"paired-dev.json",dict(version=sha(HOME/"discovery/contrast_contract.py"),rows=selected))
if __name__=="__main__":work()
