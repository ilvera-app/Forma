"""Exercise the same partner across decisions, process boundaries and revoked assumptions."""
from __future__ import annotations

from dataclasses import replace
import copy,itertools,json,sys,time

from forma import lab,partner,tour
from forma.engine import Engineer,Settings,Outcome
from forma.concepts import Term,execute,Outside,arg,literal,same
from forma.python_edge import definition
from forma.history import History,version,Conflict
from forma.intent import new_imports
from forma.project import Project
from forma.service import select
from forma.paths import HOME,STATE,key,sha,read,seal,require,component_name,canonical,digest
from forma.world import Scene

FERRY=tour.PROTECTED
BRIEF=tour.BRIEF
ASK="Implement stock_days"
LIMITS=("tests/test_charges.py","tests/test_reports.py","warehouse/invoices.py","warehouse/__init__.py")


def name(project):
    return key({path:(v.status,v.digest if hasattr(v,"digest")else project.manifest.get(path))
                for path,v in project.files.items()})


def trial(label):
    output=HOME/"results"/"sessions"/component_name(label)
    state=STATE/"sessions"/component_name(label)
    state.mkdir(parents=True,exist_ok=False)
    output.mkdir(parents=True,exist_ok=False)
    start=time.monotonic()
    checks=[]
    saved={}
    def test(description,ok,details=None):
        row=dict(description=description,ok=bool(ok),details=details)
        checks.append(row)
        print("PASS"if ok else "FAILED",description,flush=True)
    def denied(description,call):
        try:call()
        except (ValueError,TypeError,KeyError,IndexError,Conflict,Outside)as e:
            test(description,True,type(e).__name__)
        else:test(description,False)
    agent=Engineer()
    def story(title,h,p,request,settings=Settings(),**kwargs):
        original=name(p)
        outcome=agent.pursue(h,p,request,settings,**kwargs)
        verdict=outcome.brief["decision"]
        mark=h.confirm(outcome)
        graph=Scene.verify(json.loads(outcome.files["world.json"]))
        outcome.export(output/title)
        actual=bool(verdict["chosen"])
        test(title+" records the decision and leaves the input intact",original==name(p)and
             verdict["external_changes"]==0 and not verdict["authorization"]and
             mark["revision"]==p.revision and bool(graph))
        test(title+" releases a complete preview or withholds it",actual==("proposal.patch"in outcome.files)
              and actual==("inverse.patch"in outcome.files)and
              (actual or not any(k.startswith("preview/")for k in outcome.files)))
        saved[title]=dict(receipt=mark,choice=verdict["status"],why=verdict["reasons"],
             stages=[s["stage"]for s in outcome.brief["attempts"]],elapsed=outcome.times["total"])
        return outcome

    # A two-function change has an unchanged customer, a separate written
    # example and two possible accounts of a negative duration.
    p=tour.specimen("Dock")
    file=state/"process.sqlite"
    def restore(h,x):
        info=h.confirm(x)
        return bool(info and h.present(info["checkpoint"]))
    with History.workspace(file,separate=True)as h:
        first=story("conflict",h,p,BRIEF,protected=FERRY)
        d=first.brief["decision"]
        test("Contradictory guide triggers review without a promoted procedure",d["status"]=="review needed"and
             bool(d["conflicts"])and not h.recall(p.name,"procedure",[]),d["status"])
        boundary=h.tip
        h.begin(p.name,p.revision,BRIEF,agent.mind.identity,{},dict(attempts=1))
        abandoned=h.tip
    with History.workspace(file)as h:
        denied("An incomplete session cannot be silently extended",lambda:h.begin(p.name,p.revision,BRIEF,agent.mind.identity,{},{}))
        h.recover()
        test("Restart restores the last whole review",h.present(boundary)and not h.present(abandoned)and restore(h,first))
        adjusted=Settings(documents=(tour.DOCUMENT,))
        second=story("reconsider",h,p,BRIEF,adjusted,protected=FERRY)
        choice=partner.offer(second)
        test("A named document resolves the conflict",bool(choice)and second.brief["documents"]==4 and not
             second.brief["decision"]["conflicts"],second.brief["decision"]["status"])
        if choice:
            branch=partner.reconstruct(p,second,FERRY)
            test("The preview changes only the two named definitions",len(partner.roles(second))==2 and
                  {k for k in branch.files if branch.manifest[k]!=p.manifest.get(k)}=={"ferry/wait.py","ferry/fees.py"})
            test("Every independent obligation is satisfied",all(v is True for n,v in second.brief["conditions"]))
            tally=roundtrip(p,branch,second,state/"ferry-patch")
            test("Apply and inverse restore the complete original billing project",tally["ok"],tally)
            altered=copy.deepcopy(second)
            altered.files["proposal.patch"]+=b"\n"
            denied("A different patch cannot borrow the real receipt",lambda:h.confirm(altered))
            denied("Export checks content against the receipt",lambda:altered.export(output/"changed"))
            altered=copy.deepcopy(second)
            altered.brief["decision"]["status"]="different"
            denied("A different decision cannot borrow the receipt",lambda:h.confirm(altered))
            denied("Review refuses a stale reconstruction",lambda:partner.reconstruct(p.imagine(
                       p.revision,[("other.txt",None,"new")]),second,FERRY))
            held=story("protection",h,p,BRIEF,adjusted,protected=(*FERRY,"ferry/wait.py"))
            test("A protected dependency cannot be edited to pass the final check",not partner.offer(held))
            h.rollback(boundary)
            denied("Withdrawing a proposal revokes its active evidence",lambda:h.confirm(second))
            test("Earlier uncertainty survives rollback",restore(h,first)and not h.recall(p.name,"procedure",[]))
        other=p.imagine(p.revision,[("readme-extra.md",None,"after review")])
        gone=story("changed",h,p,BRIEF,adjusted,protected=FERRY,rescan=lambda:other)
        test("A concurrent project change prevents delivery",not partner.offer(gone))
        late=story("late",h,p,BRIEF,replace(adjusted,deadline_ms=1),protected=FERRY)
        test("An exhausted deadline provides no authority",not partner.offer(late))
        no=story("unowned",h,p,"Fix both things.\nassert x(1+2) == 3",Settings(new=True))
        test("Missing evidence keeps work pending",not partner.offer(no))
        h.audit()

    direct=HOME/"examples/depot"
    warehouse=Project.scan(direct,"Depot")
    orders=Settings(new=True)
    file=state/"stock.sqlite"
    entry="tests/test_reports.py"
    source=warehouse.source(entry)
    def varied(body,extras=()):
        return warehouse.imagine(warehouse.revision,[(entry,warehouse.manifest[entry],body),*extras])
    variants=dict(alias=varied(source.replace("import stock_days","import stock_days as stock_days")),
           hidden=varied(source.replace("def test_stock_days():","def test_stock_days(stock_days):")),
           collision=varied(source,[("warehouse/reports.py",None,"# reserved\n")]),
           duplicate=varied(source,[("tests/test_other.py",None,source.replace("warehouse.reports","warehouse.further"))]),
           star=varied("from warehouse import *\n"+source),
           unresolved=varied(source.replace("warehouse.reports","external.reports")))
    for kind,other in variants.items():
        proposals,missing=select(other,ASK,(),allow_new=True)
        test("No unambiguous binding in "+kind,bool(missing)or not proposals,
                  dict(proposed=len(proposals),missing=len(missing)))
    with History.workspace(file,separate=True)as h:
        basic=story("needs-scope",h,warehouse,ASK,Settings(),protected=LIMITS)
        test("A missing function requires creation scope",not partner.offer(basic))
        start_of_study=h.tip
        initial=story("create",h,warehouse,ASK,orders,protected=LIMITS)
        task=partner.offer(initial)
        test("A cold attempt leads to independent investigation and an actual program",bool(task)and
              initial.brief["learning"]>0 and "inspect"in saved["create"]["stages"]and
              "reconsider"in saved["create"]["stages"]and not initial.brief["attempts"][0]["verified"]["artifacts"].get("proposal.patch"))
        if task:
            branch=partner.reconstruct(warehouse,initial,LIMITS)
            test("A new module has the sole imported owner",
                 set(branch.files)-set(warehouse.files)=={"warehouse/reports.py"})
            tally=roundtrip(warehouse,branch,initial,state/"warehouse-patch")
            test("Applying the inverse also removes a newly created file",tally["ok"],tally)
            code=branch.source("warehouse/reports.py")
            rows=[[[a,b,c,d]]for a,b,c,d in itertools.product((-8,-1,0,3),repeat=4)]
            (observed,),e=lab.execute([code],"stock_days",rows,mode="exact")
            expected=[sum(itertools.accumulate(x))for x, in rows]
            test("The actual loop agrees on 256 new signed histories",observed.matched(expected),
                 dict(n=len(rows),code=key(code),answers=key(expected)))
    with History.workspace(file)as h:
        if task:
            repeat=story("recall",h,warehouse,ASK,orders,protected=LIMITS,study_limit=0)
            test("Recall after restart avoids repeating source exploration",bool(partner.offer(repeat))and
                 initial.files["proposal.patch"]==repeat.files["proposal.patch"]and "inspect"not in saved["recall"]["stages"])
            separate=story("other-reader",h,warehouse,ASK,orders,protected=LIMITS,person="other",study_limit=0)
            test("Another reader does not inherit the procedure",not partner.offer(separate))
            h.rollback(start_of_study)
            denied("After rollback, the recorded warm answer is inactive",lambda:h.confirm(repeat))
            lost=story("withdrawn",h,warehouse,ASK,orders,protected=LIMITS,study_limit=0)
            test("Withdrawal removes the local skill",not partner.offer(lost))
        test("The depot source remains byte identical",warehouse.revision==Project.scan(direct,"Depot").revision)
        h.audit()

    # A new owner is only offered a preview. Both questions use the identical
    # source tree and caller tests. One permitted operation is explicitly banned.
    practice=Project.from_text("Caps",{"test_labels.py":
        "from labels import tidy\n\n"
        "def test_labels():\n"
        "    assert tidy(['TEAM', 'roOm']) == ['team', 'room']\n"
        "    assert tidy(['New', 'York']) == ['new', 'york']\n"
        "    assert tidy([]) == []\n"
        "    assert tidy(['LO', 'YES', 'I']) == ['lo', 'yes', 'i']\n"})
    with History.workspace(state/"new.sqlite",separate=True)as h:
        repeated=story("fresh",h,practice,"Implement tidy",Settings(new=True,patterns="effects",budget=1200),protected=("test_labels.py",))
        if partner.offer(repeated):
            code=partner.reconstruct(practice,repeated,("test_labels.py",)).source("labels.py")
            rows=[[["A b","aBc","f2"]],[["Week One"]],[[]]]
            (observed,),e=lab.execute([code],"tidy",rows,mode="exact")
            test("Newly composed action reaches the same external calls",observed.matched([[v.lower()for v in x]for x, in rows]))
        else:test("Support a new sequence transformation",False)
        banned=story("forbidden",h,practice,"Implement tidy",Settings(new=True,patterns="effects",budget=1200,forbid_ops=("lower",)),
                    protected=("test_labels.py",))
        test("A later bound prohibition applies to recalled actions",not partner.offer(banned)or
             all(b".lower("not in body for k,body in banned.files.items()if k.startswith("preview/")))
        h.audit()

    version.cache_clear()
    overview=dict(passed=sum(v["ok"]for v in checks),tests=len(checks),stories=len(saved),source=sha(__file__),
              engine=version()["local"],details=checks,sessions=saved,seconds=round(time.monotonic()-start,3))
    print("Summary",overview["passed"],len(checks),len(saved),seal(output/"summary.json",overview))
    require(all(v["ok"]for v in checks),"One or more integrated checks failed")


def roundtrip(p,branch,proposal,folder):
    """Use a separate copy of the bundled source fixture. No user project is an application target."""
    import subprocess
    folder.mkdir(parents=True,exist_ok=False)
    for k in p.files:
        dest=folder/k
        require(dest.resolve().is_relative_to(folder.resolve()),"Invalid path in fixture")
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(p.source(k).encode())
    before=Project.scan(folder,p.name)
    details=[]
    for path,goal in (("proposal.patch",branch),("inverse.patch",p)):
        src=proposal.files[path]
        cmd=["git","-c","apply.whitespace=nowarn","-c","core.autocrlf=false","apply","--no-index"]
        reply=subprocess.run(cmd,cwd=folder,input=src,capture_output=True,timeout=10)
        actual=Project.scan(folder,p.name)
        details.append(dict(path=path,code=reply.returncode,answer=actual.revision,target=goal.revision,
                    matches=actual.manifest==goal.manifest,err=reply.stderr.decode(errors="replace")[:200]))
    return dict(ok=before.manifest==p.manifest and all(q["code"]==0 and q["matches"]for q in details),details=details)


if __name__=="__main__":trial(sys.argv[1])
