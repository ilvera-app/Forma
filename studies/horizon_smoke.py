"""Development integration controls, not scored tasks."""
from forma.project import Project
from forma.adaptive_engine import AdaptiveEngineer,Settings
from forma.history import History
from forma.paths import *
from .horizon_sources import OUT
import tempfile


def run(policy=None):
    a=AdaptiveEngineer(policy)
    report=[]
    for j in range(4):
        body="def total(amount):\n    return amount+1\n"
        tests="from fees import total\n\ndef test_total():\n    assert total(3)==6\n    assert total(-1)==-2\n    assert total(10)==20\n"
        if j==2:tests+="    assert total(3)==7\n"
        project=Project.from_text("control"+str(j),{"fees.py":body,"test_fees.py":tests})
        with tempfile.TemporaryDirectory() as d:
            with History(Path(d)/"history.sqlite")as h:
                if j==3:
                    project=Project.scan(HOME/"examples"/"ferry")
                    result=a.work(h,project,"Fix billable and charge to calculate the correct cost.",Settings(budget=520))
                else:result=a.work(h,project,"Repair total to return twice the input.",Settings(budget=320),
                                   protected=("fees.py",) if j==1 else ())
                audit=h.audit()
                chosen=result.brief["decision"].get("chosen")
                preview=result.files.get("proposal.patch",b"").decode()
                if j in (1,2):require(not chosen and not preview,"Guard failed")
                report.append(dict(test=("single","protected","conflict","combined")[j],
                    status=result.brief["decision"]["status"],patch=preview,
                    tried=result.brief.get("additional_programs_evaluated",0)))
    return report


if __name__=="__main__":
    r=run()
    print([(v["test"],v["status"])for v in r])
    seal(OUT/"wiring.json",r)
