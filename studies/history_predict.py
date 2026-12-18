"""Blind historical repair. Each trial receives either a whole old tree or a disclosed reproducer."""
from __future__ import annotations

from collections import Counter
import sys
import time

from .project_predict import ROOT,REPORT,reveal,LIMITS
from forma import repair
from forma.amend import validate
from forma.contracts import EXCEPTIONS
from forma.engine import Engineer
from forma.history import History,version
from forma.paths import read,key,digest,require,sha,seal,save,atomic,canonical,HOME,component_name

HERE=ROOT/"historical"
DEST=REPORT/"historical"


def predict(name,*,release=None,limits=LIMITS):
    title=component_name(release) if release else None
    root=DEST/title if title else DEST
    output=HERE/title if title else HERE
    name=component_name(name)
    public=HERE/name/"challenges.json"
    rules=read(DEST/name/"selection.json")
    require(sha(public)==rules["input"],"Mismatched assistance")
    if title:seal(root/name/"selection.json",rules)
    lock=seal(root/name/"prediction-policy.json",dict(version=version(),request=sha(public),
         program=sha(__file__),methods=limits.__dict__,kind="full project or recorded extra example"))
    engineer=Engineer()
    report=[]
    for i,job in enumerate(read(public)):
        token=job["id"]
        start=time.monotonic()
        folder=output/name/"submitted"/token
        record=dict(id=token,group=job["group"],input=key(job),options={},error=None)
        if job["group"]=="earlier":
            p=reveal(HERE/name/"input"/token)
            with History(folder/"operations.sqlite")as db:
                require(db.current is None,"Use a new historical replay")
                result=engineer.sweep(db,p,limits=limits)
                tree=result.export(folder/"final")
                record.update(episode=db.confirm(result),current=p.revision,
                    decision=result.brief["decision"],inspection=result.brief["observed"],
                    search=sha(tree/"search.json"),report=sha(tree/"summary.json"),audit=db.audit())
        else:
            try:
                trial=repair.investigate(job["text"],job["target"],job["public"],mind=engineer.mind,
                       panel=engineer.panel,methods=limits.methods,budget=limits.edits,shared_ops=True,
                       learn_changes=limits.learn_changes)
                if limits.discover:
                    from forma.reconsider import reopen
                    trial=reopen(trial,engineer.mind)
                for mode in limits.methods:
                    candidate=trial.selection(mode)
                    if candidate:
                        require(trial.final[candidate.id].matched(trial.expected),"Unobserved")
                        answer=candidate.action.apply(job["text"])
                        require(answer==candidate.source,"Not the tested source")
                        record["options"][mode]=dict(program=answer,action=candidate.action.brief())
                notes=trial.summary()
                record.update(reason=trial.decisions["full"]["reason"],
                          evidence=seal(folder/"search.json",notes))
            except EXCEPTIONS as err:
                record.update(error=type(err).__name__+" "+str(err)[:160])
        record["seconds"]=round(time.monotonic()-start,3)
        print(name,i,job["group"],len(record["options"]),record["seconds"],flush=True)
        report.append(record)
    require(all(sha(HOME/p)==v for p,v in version()["inventory"].items()),"Implementation changed")
    print(name,len(report),seal(root/name/"prediction.json",dict(policy=lock,records=report)))


if __name__=="__main__":
    predict(sys.argv[1])
