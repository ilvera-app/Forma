"""Development regressions and evidence-reversal tests. No held-out project scores."""
from .horizon_assess import *
from .horizon_smoke import run
from .horizon_packages import apply_patch
from forma.horizon_policy import Policy
from forma.horizon_project import GuidedProject
from forma.adaptive_engine import AdaptiveEngineer,Settings
from forma.history import History
from forma import lab


def changed(weights):
    result=[]
    with tempfile.TemporaryDirectory()as d:
        db=Path(d)/"events.sqlite"
        last=None
        for j,(scale,lock,conflict)in enumerate(((2,False,False),(3,False,False),(3,True,False),
                                                 (3,False,True),(2,False,False))):
            policy=Policy(weights)
            agent=AdaptiveEngineer(policy)
            body="def total(amount):\n    return amount+1\n"
            tests="from fees import total\n\ndef test_total():\n"
            for x in (3,-1,10,7):tests+=f"    assert total({x})=={x*scale}\n"
            if conflict:tests+="    assert total(3)==23\n"
            proj=GuidedProject.from_text("same-project",{"fees.py":body,"test_fees.py":tests})
            proj.policy=policy
            with History(db)as h:
                restored=h.audit()["head"]
                r=agent.work(h,proj,"Update total to match the current billing examples.",Settings(budget=320,parallel=1),
                             protected=("fees.py",) if lock else ())
                patch=r.files.get("proposal.patch",b"").decode()
                outcome="held"
                if patch:
                    try:
                        new=apply_patch(body,"fees.py",patch)
                        xs=[-29,-3,0,1,6,9,13,31]
                        (batch,),_=lab.execute([new],"total",[[x]for x in xs],mode="exact")
                        outcome="correct" if batch.matched([x*scale for x in xs])else "wrong"
                    except Exception as e:outcome="invalid "+str(e)[:100]
                after=h.audit()["head"]
                result.append(dict(turn=j+1,scale=scale,protected=lock,conflict=conflict,patch=patch,
                                   restored=(last is None or last==restored),decision=r.brief["decision"]["status"],
                                   outcome=outcome,passed=outcome==("held" if lock or conflict else "correct"),
                                   head=after,revision=proj.revision))
                last=after
    return result


if __name__=="__main__":
    ready()
    evidence=changed(WEIGHTS)
    controls=run(Policy(WEIGHTS))
    seal(RESULT/"controls.json",dict(revisions=evidence,smoke=controls))
    print([(r["decision"],r["outcome"],r["restored"])for r in evidence])
