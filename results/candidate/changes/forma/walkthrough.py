"""The included fixture exercises integration. It never counts as independent evidence."""
from .engine import Engineer,Settings
from .history import History
from .project import Project
from .paths import HOME,STATE,save

EXAMPLE=HOME/"examples/ferry"
BRIEF="Fix billable and charge. Test invoice and keep its existing interface."
NAMES=("billable","charge","invoice")


def example(engine,history,settings=Settings(),folder=None,direction=None):
    project=Project.scan(EXAMPLE,"Ferry")
    result=engine.live(history,project,BRIEF,settings,names=NAMES,
              protected=("ferry/invoice.py","tests/test_billing.py"),direction=direction,
              rescan=lambda:Project.scan(EXAMPLE,"Ferry",project))
    if folder:
        result.export(folder)
    return result


if __name__=="__main__":
    import sys
    flag=0 if "practice"in sys.argv else None
    engine=Engineer()
    path=STATE/"walk.sqlite"
    with History(path,inherit=True)as h:
        h.recover()
        outcome=example(engine,h,Settings(practice=flag))
        print(outcome.export())
        print(outcome.brief["decision"]["status"],outcome.brief["decision"]["reasons"],outcome.times)
        print(outcome.files.get("proposal.patch",b"").decode())
    with History(path,inherit=True)as h:
        print(h.audit())
