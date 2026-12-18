"""Audit that only public proposal outcomes fed persistent memory, before grading."""
from .field_trial import *
from .project_mind import ProjectMind
from .persistent import Persistent
import tempfile

def verify():
    protocol()
    records=read(OUT/"lock.json")
    mind=ProjectMind()
    changed=0
    for i,r in enumerate(records):
        f=BASE/"proposals"/f"{i:04}.json"
        p=read(f)
        require(sha(f)==r["prediction"] and p["before"]==key(mind.state["edit"]),"memory or evidence changed")
        packet=base(i)
        if packet["sample"]:
            files=project(tasks()[i])
            ranked=rank_edits(i,files,packet,mind.state["edit"])
            traces=p["answers"]["online"]["trace"]
            require([key(t["edit"])for t in ranked[:len(traces)]]==[t["digest"]for t in traces],"candidate order")
        mind.state["edit"]=update(mind.state["edit"],packet,p["answers"]["online"]["trace"])
        require(key(mind.state["edit"])==r["memory"],"unreproducible state")
        changed+=int(p["answers"]["online"]["trace"]!=p["answers"]["cold"]["trace"])
    print("history",len(records),"changed searches",changed)
    with tempfile.TemporaryDirectory()as d:
        m=Persistent(d)
        before=m.mind.state["episodes"]
        a=m.advance(dict(visible=[(repr((x,)),repr(x.upper()))for x in ["ab","cd","ef","gh"]]))
        require(a["result"]["program"]is not None,"failed contract")
        later=Persistent(d)
        b=later.advance(dict(issue="Unclear behavior.",files={"sample.py":"def f(x): return x\n"}))
        require(a["after"]==b["before"]and b["episode"]==before+2 and b["result"]["status"]=="unresolved","resume failed")
        print("reopened at episode",before,"and advanced twice")

if __name__=="__main__":
    warnings.simplefilter("ignore")
    verify()
