"""Independent of scored trials. Every episode opens a new connection to a temporary History."""
import tempfile
from forma import history,knowledge_session as ks,dynamics as d
from forma.paths import *

def observe(path):
    a=b=0
    for move in path:
        a=(a+int(move==0))%3
        b=(b+int(move==1))%4
        if move==2:a=b=0
    return int(a==2)+2*int(b==3)

def main():
    report=[]
    with tempfile.TemporaryDirectory() as temp:
        file=Path(temp)/"history.db"
        def run(start,target,n=0,source=observe,ver="v1"):
            with history.History(file) as h:
                calls=[]
                def measured(x):
                    calls.append(x)
                    return source(x)
                needs=[d.Need("now",(),(target,)),d.Need("after reset",(2,),(0,))]
                entry=ks.run(h,"counter",ver,measured,start,needs,budget=n)
                require(len(calls)==entry["queries"]+entry["replay"],"Uncounted observation")
                entry["audit"]=h.audit()["depth"]
                report.append(entry)
                print(entry["status"],entry["queries"],entry["path"],entry["refutations"])
                return entry
        first=run((),3,320)
        second=run((0,0),2)
        require(first["status"]==second["status"]=="checked replay" and second["model"]==first["model"]
                and second["queries"]==0 and first["path"]!=second["path"],"Recall failed")
        try:run((),1,ver="v2")
        except ValueError as ex:require("No usable knowledge" in str(ex),"Unexpected error")
        else:raise AssertionError("Reused across versions")
        # A consequence unseen during acquisition. It contradicts the forecast but not an earlier reading.
        prefix=(2,)*27
        def exception(x):
            return observe(x)^int(x==prefix)
        failure=run(prefix,1,source=exception)
        require(failure["refutations"] and failure["status"]=="hold","Did not withdraw")
        blocked=run((),3,source=exception)
        require(blocked["replay"]==0 and blocked["status"]=="hold","Ignored counterexample")
        new=run((),3,320,ver="v2")
        require(not new["from_memory"] and new["status"]=="checked replay","Revision not isolated")
        with history.History(file) as h:
            require(h.audit()["depth"]==new["audit"],"Lost checkpoint")
    seal(HOME/"results/coupling/restart.json",dict(script=sha(__file__),bridge=sha(ks.__file__),
           entries=report,cross_revision_blocked=True))

if __name__=="__main__":main()
