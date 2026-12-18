"""Hold predictions before the grader sees any withheld examples."""
from .project_mind import *
from collections import defaultdict
import sys,subprocess
ROOT=STATE/"specification"
DEST=HOME/"results/specification"
def pin():
    f=read(DEST/"data.json")
    files={s:sha(HOME/"discovery"/(s+".py"))for s in ["spec_trial","project_mind","field_think","field_edits","reason"]}
    return seal(DEST/"protocol.json",dict(files=files,public=f["public"],warm=f["warm"],prior=sha(STATE/"field/memory/0180.json"),
        criterion="all withheld examples exact, unsupported counts as failure. First 70 groups are calibration."))

def train():
    h=pin()
    public=read(ROOT/"public.json")
    pre=read(DEST/"data.json")
    require(key(public)==pre["public"],"changed data")
    online=ProjectMind()
    online.state["edit"]=read(STATE/"field/memory/0180.json")
    frozen=None
    for i,r in enumerate(public):
        if i==pre["warm"]:frozen=ProjectMind(json.loads(canonical(online.state)))
        f=ROOT/"pred"/f"{i:03}.json"
        before=key(online.state)
        if f.exists():
            packet=read(f)
            require(packet["pin"]==h and packet["before"]==before,"changed")
            online=ProjectMind(packet["after"])
            continue
        def see(mind,learn):
            return mind.encounter(dict(visible=r["visible"]),learn)
        results=dict(online=see(online,True),cold=see(ProjectMind(),False))
        if frozen:results["frozen"]=see(frozen,False)
        seal(f,dict(uid=r["uid"],before=before,after=online.state,pin=h,results=results))
        if i%10==0:print(i,len(online.state["library"]),flush=True)
    seal(DEST/"lock.json",[sha(ROOT/"pred"/f"{i:03}.json")for i in range(len(public))])

def grade():
    h=pin()
    lock=read(DEST/"lock.json")
    cases=read(ROOT/"judge.json")
    require(key(cases)==read(DEST/"data.json")["private"]and len(lock)==len(cases),"changed tests")
    totals=defaultdict(Counter)
    ledger=[]
    for i,(tag,g)in enumerate(zip(lock,cases)):
        f=ROOT/"pred"/f"{i:03}.json"
        packet=read(f)
        require(sha(f)==tag and packet["pin"]==h and packet["uid"]==g["uid"],"changed proposal")
        sample=decode(g["hidden"])
        rows=decode(g["visible"])
        results={}
        arms=packet["results"]
        for arm in [*arms,"nearest","common"]:
            p=arms.get(arm,{}).get("program")
            hits=0
            for x,y in sample:
                if arm=="common":ans=Counter(repr(v)for _,v in rows).most_common(1)[0][0]
                elif arm=="nearest":
                    import difflib
                    ans=repr(max(rows,key=lambda a:difflib.SequenceMatcher(None,repr(x),repr(a[0])).ratio())[1])
                else:ans=safe(p,x)if p else None
                hits+=int(ans==repr(y))
            c=Counter(groups=1,exact=int(hits==len(sample)),n=len(sample),hits=hits,
                      attempted=int(p is not None or arm in ("nearest","common")))
            totals[("new"if g["new"]else "calibration")+"/"+arm].update(c)
            results[arm]=c
        ledger.append(dict(i=i,repo=g["repo"],path=g["path"],rev=g["rev"],new=g["new"],results=results))
    seal(DEST/"results.json",dict(totals=totals,ledger=ledger,lock=sha(DEST/"lock.json")))
    print(totals)
if __name__=="__main__":
    if sys.argv[1]=="run":train()
    else:grade()
