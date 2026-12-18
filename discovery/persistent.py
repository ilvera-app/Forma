"""Persistent local research entry point. Never writes to the subject checkout."""
from .project_mind import ProjectMind
from .ambiguity import disagreement
from .field_think import simplify,tests,normalize,corpus,candidates,outcomes,update,empty
from .field_lab import execute,judge
from .field_read import calls
from .reason import identify
from forma.paths import *
import warnings,ast,math,sys,itertools,difflib,argparse,collections
from pathlib import Path

HERE=STATE/"field"/"live"
def checkpoint():
    files=sorted((STATE/"specification/pred").glob("*.json"))
    lock=HOME/"results"/"specification"/"lock.json"
    if files and lock.exists():
        tags=read(lock)
        require(len(tags)==len(files)and sha(files[-1])==tags[-1],"unsealed checkpoint")
        p=read(files[-1])
        state=p["after"]
        state["episodes"]+=state["edit"]["seen"]
        return state
    return dict(edit=empty(),library=[],prior={},episodes=0)

def material(root):
    root=root.resolve(strict=True)
    require(root.is_dir(),"expected a Python repository")
    out={}
    for path in root.rglob("*.py"):
        if path.is_symlink()or not path.resolve().is_relative_to(root):continue
        rel=path.relative_to(root)
        if any(s.startswith(".")or s in ("node_modules","venv","build","dist","site-packages")for s in rel.parts):continue
        if path.stat().st_size>1250000:continue
        try:out[rel.as_posix()]=path.read_text("utf-8-sig")
        except UnicodeError:continue
    return out

def inventory(files,issue):
    ps=list(itertools.islice(calls(issue,files),40))
    observations=execute(files,ps,track=True)if ps else []
    rows=[]
    for p,r in zip(ps,observations[0]if observations else []):
        if r.get("lines")and normalize(r)and judge(p,r)=="fail"and p["op"]!="exclude":
            rows.append((p,r))
    packet=dict(templates=corpus(files).most_common(24),sample=None)
    rows.sort(key=lambda t:(-t[0]["weight"],len(t[0]["expr"])))
    for p,r in rows[:3]:
        suite=tests(files,p)
        ret=execute(files,[p]+suite)
        if not ret or normalize(ret[0][0])!=normalize(r):continue
        good=[]
        for q,o in zip(suite,ret[0][1:]):
            if normalize(o)and o["phase"]=="value"and ("path"not in q or judge(q,o)=="pass"):
                good.append(dict(test=simplify(q),observed=normalize(o),origin="project"if "path"in q else "neighbor"))
        packet["sample"]=dict(test=simplify(p),old=normalize(r),controls=good,index=-1,derived=dict(p=p,r=r))
        break
    return packet,dict(candidates=len(ps),observable=sum(bool(q["hit"])for q in observations[0])if observations else 0,
                        contradictions=len(rows))

def scope(files,packet,edit):
    # Learn which observable path differences coincide with a changed result.
    # This cannot establish whether the new behavior is desirable.
    s=packet["sample"]
    qs=[s["test"]]+[u["test"]for u in s["controls"]]
    result=execute(files,qs,[None,edit],track=True)
    if not result:return dict(reason="no paired replay")
    pre,post=result
    paths=[set(map(tuple,r["lines"]))for r in pre]
    counts=collections.Counter(a for f in paths for a in f)
    coords=sorted([a for a,n in counts.items()if n<len(paths)],key=lambda a:(abs(2*counts[a]-len(paths)),a))[:12]
    bits=[sum(1<<j for j,f in enumerate(coords)if f in p)for p in paths]
    delta=[int(normalize(a)!=normalize(b))for a,b in zip(pre,post)]
    masks=[]
    if len(set(delta))>1 and coords:
        choices=identify([(bits,delta)])[0]
        masks=[[coords[j]for j in t]for t in choices[:5]if max(t)<len(coords)]
    return dict(changed=sum(delta),probes=len(qs),explanations=masks,unexpected_changes=sum(delta[1:]))

class Persistent:
    def __init__(self,path=HERE):
        self.home=Path(path)
        self.head=self.home/"current.json"
        self.mind=ProjectMind(read(self.head)["memory"]if self.head.exists()else checkpoint())
    def advance(self,request):
        before=key(self.mind.state)
        if "visible"in request:
            ans=self.mind.encounter(request)
            question=disagreement(request["visible"],ans["program"])
            status="ambiguous"if question else ("hypothesis"if ans["program"]else "unresolved")
            outcome=dict(kind="contract",status=status,distinguishing_case=question,**ans)
        elif "issue"in request and "files"in request:
            files=request["files"]
            packet,evidence=inventory(files,request["issue"])
            ans=self.mind.encounter(dict(episode=-1,files=files,packet=packet))
            s=packet["sample"]
            outcome=dict(kind="project",status="unresolved",evidence=evidence,check=s["test"]if s else None,
                         attempted=len(ans["trace"]))
            if ans["proposal"]:
                path,a,b,v=edit=ans["proposal"]["edit"]
                old=files[path]
                new=old[:a]+v+old[b:]
                evidence["scope"]=scope(files,packet,edit)
                outcome.update(status="unverified hypothesis",operation=ans["proposal"]["op"],
                               patch="".join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),
                                      fromfile="a/"+path,tofile="b/"+path)))
        else:raise ValueError("expected issue and files, or visible examples")
        memory=self.mind.state
        n=memory["episodes"]
        receipt=dict(before=before,after=key(memory),episode=n,evidence=key(request),result=outcome)
        seal(self.home/"events"/f"{n:06}-{key(receipt)[:12]}.json",receipt)
        save(self.head,dict(memory=memory,last=key(receipt)))
        return receipt

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--project",type=Path)
    parser.add_argument("--issue",type=Path)
    parser.add_argument("--examples",type=Path)
    args=parser.parse_args()
    warnings.simplefilter("ignore")
    if args.examples:
        rows=read(args.examples)
        request=dict(visible=[(repr(tuple(a)),repr(b))for a,b in rows])
        require(len(rows)>=3 and all(0<len(x[0])<=3 for x in rows),"at least three examples, one to three inputs each")
    elif args.project and args.issue:request=dict(issue=args.issue.read_text("utf8"),files=material(args.project))
    else:parser.error("--project and --issue, or --examples")
    print(json.dumps(Persistent().advance(request),indent=2))
if __name__=="__main__":main()
