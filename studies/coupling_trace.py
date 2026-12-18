"""Intervention audit of the actual decision paths on a local example."""
from collections import Counter
import tempfile,sys
from forma.paths import *
from forma import engine,agency,history,project,unified,carry
OUT=HOME/"results/coupling"

class Trace(history.History):
    def __init__(self,path):
        super().__init__(path)
        self.data={}
    def step(self,expected,phase,detail,**kwargs):
        self.data[phase]=detail
        return super().step(expected,phase,detail,**kwargs)

def trace(fn):
    calls=Counter()
    def probe(frame,event,arg):
        if event!="call":return
        module=frame.f_globals.get("__name__","")
        if module.startswith("forma."):calls[module+"."+frame.f_code.co_name]+=1
    old=sys.getprofile()
    try:
        sys.setprofile(probe)
        result=fn()
    finally:sys.setprofile(old)
    return result,dict(calls)

def main():
    agent=engine.Engineer()
    brief="Calculate the total charge for a wait at the given rate."
    p=project.Project.scan(HOME/"examples/ferry")
    report={}
    with tempfile.TemporaryDirectory()as root:
        for mode in ("normal","muted","enabled","enabled_muted"):
            settings=engine.Settings(budget=240,parallel=1,experimental_signals=mode.startswith("enabled"),
                      mute=tuple(agency.TENDENCIES)if mode.endswith("muted")else ())
            result=[]
            with Trace(Path(root)/(mode+".db"))as db:
                for i in range(2 if mode=="normal"else 1):
                    trial,calls=trace(lambda:agent.live(db,p,brief,settings,names=["charge"]))
                    info=trial.brief
                    controls=db.data["interpret"]["allocation"]
                    outcome=info["decision"].get("chosen")
                    terms=[t["relation"]for t in outcome["targets"]]if outcome else []
                    item=dict(totals=info["totals"],settings=controls,status=info["decision"]["status"],
                              terms=terms,neighbors=len(db.data["focus"]["similar"]),calls=calls,
                              next_allocation=info["forecast"]["next_allocation"])
                    result.append(item)
                    print(mode,i,controls["attempts"],controls["exploration"],terms,flush=True)
            report[mode]=result
    student=unified.Student()
    rows=[[[4,2],8],[[7,3],21],[[0,5],0]]
    r,calls=trace(lambda:carry.step(student,"isolated",rows,"build"))
    report["carry"]=dict(calls=calls,proposal=r["proposal"],stats=r["stats"])
    print(seal(OUT/"trace.json",dict(script=sha(__file__),engine=sha(engine.__file__),reports=report)))
if __name__=="__main__":main()
