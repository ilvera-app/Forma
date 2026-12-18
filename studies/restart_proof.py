"""Independent replay check. Read every saved training checkpoint after the runs stop."""
import sys
import torch
from forma.paths import read,key,sha,seal,require,component_name
from . import night as n
from .night_review import material


def verify(name):
    torch.set_num_threads(1)
    folder,state,models=material(name)
    other,baseline,reference=material(name+"-reference")
    require(state["pin"]==baseline["pin"]and state["versions"]==baseline["versions"],"Different exports")
    nets={t:n.Network(models["old"],.000055)for t in n.TRACKS}
    timeline=[]
    prior=None
    for i in range(1,state["block"]+1):
        a,b=[read(f/"blocks"/f"{i:05d}.json")for f in (folder,other)]
        for field in ("after","before","teacher","next_teacher","generated","global_steps","parent","outputs"):
            require(a[field]==b[field],"Different "+field+" at "+str(i))
        require(not prior or a["before"]==prior,"Broken chain")
        for root,row in ((name,a),(name+"-reference",b)):
            raw=(n.ROOT/root/row["file"]).read_bytes()
            c=n.restore(raw,row["checkpoint"],nets,state["pin"],i)
            require(n.signature(c)==row["after"],"Checkpoint signature mismatch")
            for t,net in nets.items():
                m=n.Joint(n.ROOT/root/row["outputs"][t]["name"])
                require(all(n.np.array_equal(m.w[k],v)for k,v in net.export().w.items()),"Different export")
        try:n.restore(raw[:-1],b["checkpoint"],nets,state["pin"],i)
        except ValueError:pass
        else:raise ValueError("Accepted truncated snapshot")
        prior=a["after"]
        timeline.append(dict(block=i,process=a["process"],reference=b["process"],steps=a["global_steps"],
                state=a["after"],parent=a["before"],teacher_changed=a["next_teacher"]!=a["teacher"],
                weights_changed=all(a["parent"][t]!=a["outputs"][t]["hash"]for t in n.TRACKS),
                matches=True,tamper_rejected=True))
    require(len({x["process"]for x in timeline})==3 and len({x["reference"]for x in timeline})==1 and
        all(x["weights_changed"] and x["teacher_changed"]for x in timeline),"Insufficient restart evidence")
    print(seal(folder/"restart-proof.json",dict(script=sha(__file__),comparison=timeline,
               student=state["versions"]["student"],updates=state["updates"],resumes=state["resumes"],
               identical=True,original=state["versions"]["old"])))
    print("All blocks match",state["block"],state["updates"],state["resumes"])


if __name__=="__main__":verify(component_name(sys.argv[1]))
