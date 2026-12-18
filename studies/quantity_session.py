"""Short live integration replay for the numerical experiment."""
import itertools,random,sys
from forma import partner,lab
from forma.history import History
from forma.engine import Engineer,Settings
from forma.project import Project
from forma.paths import STATE,HOME,read,sha,key,require,seal,component_name

def trial(label):
    account=STATE/"sessions"/(component_name(label)+"-formula.sqlite")
    require(not account.exists(),"Fresh account")
    folder=HOME/"results/sessions"/label/"formula"
    rng=random.Random(92678)
    samples=rng.sample(list(itertools.product(range(-5,8),repeat=3)),16)
    def world(factor,conflict=False):
        code="def value(x: int, y: int, z: int) -> int:\n    return 0\n"
        tests="from cost import value\n\ndef test_sum():\n"
        for x,y,z in samples+([samples[0]]if conflict else []):
            answer=factor*x*y-4*abs(z)+332
            tests+=f"    assert value({x}, {y}, {z}) == {answer}\n"
        if conflict:
            tests=tests.rstrip().rsplit(" ",1)[0]+" 0\n"
        return Project.from_text("Prices",{"cost.py":code,"tests/test_cost.py":tests})
    a=Engineer()
    proof=[]
    with History.workspace(account,separate=True)as h:
        def run(tag,k=7,blocked=False,wrong=False):
            p=world(k,wrong)
            protected=["tests/test_cost.py"]+(["cost.py"]if blocked else [])
            r=a.pursue(h,p,"Fix value.",Settings(quantities=True),protected=tuple(protected))
            h.confirm(r)
            c=partner.offer(r)
            u=dict(tag=tag,status=r.brief["decision"]["status"],actual=False,commit=h.tip)
            if c:
                q=partner.reconstruct(p,r,protected)
                values=[[rng.randrange(-80,80)for _ in range(3)]for _ in range(128)]
                (observed,),e=lab.execute([q.source("cost.py")],"value",values,mode="exact")
                u["actual"]=observed.matched([k*x*y-4*abs(z)+332 for x,y,z in values])
                u["inputs"]=key(values)
                u["patch"]=key(q.source("cost.py"))
            proof.append(u)
            print(tag,u["status"],u["actual"],flush=True)
            require(not c if blocked or wrong else u["actual"],"Unexpected release")
            r.export(folder/tag)
            return r
        first=run("initial")
        start=h.tip
        run("changed",19)
        h.rollback(start)
        second=run("restore")
        require(first.files["proposal.patch"]==second.files["proposal.patch"],"Earlier proposal no longer reproducible")
        run("protected",blocked=True)
        run("conflict",wrong=True)
        h.audit()
    print(seal(folder/"outcome.json",dict(script=sha(__file__),trials=proof)))

if __name__=="__main__":trial(sys.argv[1])
