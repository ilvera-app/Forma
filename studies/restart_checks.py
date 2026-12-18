"""Boundary checks for identity, source changes, rejection and rehearing."""
from __future__ import annotations

import json
from pathlib import Path
import tempfile

from .restart import *
from forma.contracts import Collection
from forma.survey import Readings
from forma.history import Conflict,Missing


def base(name="assembly",factor=2,target=6,suffix="",guard=False):
    assertion=f"    assert charge(3) == {target}\n"
    if guard:assertion="    if 1:\n    "+assertion
    return Project.from_text(name,{"values.py":f"def rate(n):\n    return n * {factor}\n"
                "def charge(n):\n    return rate(n)\n"+suffix,
                "test_values.py":"from values import charge\n\ndef test_amount():\n"+assertion,
                "stable.py":"def twice(v):\n    return v+v\n\nassert twice(7)==14\n"})


def bad(task):
    try:task()
    except (ValueError,TypeError,KeyError,IndexError,Missing,Conflict):return
    raise AssertionError("Corruption accepted")


def small():
    engine=Engineer()
    x=base()
    limits=SearchLimits(parallel=1,checks_only=True)
    records={}
    with tempfile.TemporaryDirectory(dir=STATE)as f:
        store=Path(f)/"sample.sqlite"
        def inspect(k,p=x,person="owner",same=0,fresh=False):
            with History.workspace(store,separate=True)as db:
                t=engine.sweep(db,p,person=person,limits=SearchLimits(parallel=1,checks_only=True,fresh=fresh))
                facts=t.brief["observed"]["performance"]
                require(facts.get("reused",0)==same,"Wrong prior "+k+" "+str(facts))
                db.confirm(t)
                records[k]=dict(invoked=facts.get("invoked",0),restored=same,
                      answers=t.brief["observed"]["states"],changed=t.brief["coverage"]["conflicts"])
                return db.tip,json.loads(t.files["inspection.json"])
        version,before=inspect("first")
        require(len(before["observations"])==2,"Supported callers")
        warm,after=inspect("same",same=2)
        require(key(observations(before))==key(observations(after)),"Changed after reopen")
        inspect("changed_person",person="others")
        inspect("original_person")
        inspect("different_workspace",base(name="different"))
        inspect("unchanged_original",same=2)
        inspect("changed_helper",base(factor=3),same=1)
        require(records["changed_helper"]["answers"].get("different")==1,"Stale helper value")
        inspect("new_result",base(factor=3,target=9),same=1)
        inspect("different_comment",base(factor=3,target=9,suffix="\n# New explanation\n"),same=1)
        inspect("changed_guard",base(factor=3,target=9,guard=True),same=1)
        inspect("forced",fresh=True)
        with History.workspace(store)as db:
            prior=db.recall(x.name,"measurements")
            db.rollback(warm)
            active=db.recall(x.name,"measurements")
            require(prior!=active and not db.present(prior["when"])and db.present(active["when"]),"Detached rollback")
            audit=db.audit()
        inspect("rolled_back",same=2)
        reader=Readings()
        graph=Collection(x)
        ident=next(iter(graph.contracts))
        job=graph.contracts[ident]
        value=before["observations"][ident]
        require(restart.verified(value,job),"Missing success")
        from copy import deepcopy
        attempts=0
        for line in (("subject",),("correct",),("requested",),("observed",),
                     ("reading","input"),("reading","target"),("reading","observed",0,"value"),
                     ("reading","producer","interpreter"),("reading","producer","mode"),
                     ("reading","producer","executed"),("reading","producer","state")):
            saved=deepcopy(value)
            part=saved
            for field in line[:-1]:part=part[field]
            part[line[-1]]="counterfeit"
            bad(lambda:restart.verified(saved,job))
            attempts+=1
        require(not restart.verified(dict(value,source="other"),job)and
                not restart.verified(dict(value,claim="other"),job),"Wrong origin")
        with History.workspace(store)as db:
            marker=db.recall(x.name,"measurements")
            class Mock:
                def __init__(self,test):self.test=test
                def present(self,when):return db.present(when)
                def recall(self,p,k):return self.test
                def get(self,*a,**kw):return db.get(*a,**kw)
                def read_blob(self,ref):return b"{}"
            for altered in (dict(marker,asset="no"),marker,dict(marker,when=prior["when"]),
                            dict(marker,episode="other"),dict(marker,project="other")):
                bad(lambda:restart.from_history(Mock(altered),marker["person"],reader,graph))
                attempts+=1
            require(not reader.seen,"Rejected entries retained")
        print(records,attempts,flush=True)
        return dict(cases=records,corrupt_receipts=attempts,additional_wrong_scopes=2,
           audit=audit["depth"],engine=sha(restart.__file__),testing=sha(__file__))


if __name__=="__main__":save(O/"boundary.json",small())
