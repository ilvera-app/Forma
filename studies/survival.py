"""Follow-up checks for lost checks, observed disagreements, and scoped measurement reuse."""
from __future__ import annotations

from dataclasses import replace
from pathlib import Path
import tempfile

from forma import lab,repair
from forma.contracts import Collection
from forma.effects import impact
from forma.history import History
from forma.paths import HOME,STATE,read,sha,key,require,save
from forma.project import Project
from forma.survey import Readings
from forma.engine import Engineer
from forma.sweep import SearchLimits


def assertions():
    project=Project.from_text("same",{"totals.py":"def count(x):\n    return x + 1\n\n"
                     "def test_number():\n    assert count(3) == 4\n    assert count(3) == 4\n"})
    prior=project.source("totals.py")
    def check(code):
        branch=project.imagine(project.revision,[("totals.py",project.manifest["totals.py"],code)])
        return impact(project,branch,[("totals.py","count")])
    original=check("# moved\n"+prior.replace("x + 1","1 + x"))
    require(not original["lost"]and not original["regressions"] and len(original["after"]["checks"])==2,
            "Moving a test erased its meaning")
    for a,b in zip(original["before"]["checks"],original["after"]["checks"],strict=True):
        require(a["claim"]==b["claim"] and a["revision"]!=b["revision"] and a["source"]!=b["source"],
                "Reused a proof from the earlier project")
    require(len(check(prior.replace("+ 1","- 1"))["regressions"])==2,"A regression disappeared")
    require(len(check(prior.replace("== 4","== 2"))["lost"])==2,"Changed check")
    require(len(check(prior.replace("test_number","test_stale"))["lost"])==2,"Changed owner")
    require(len(check(prior.replace("    assert count(3) == 4\n","",1))["lost"])==1,"Lost duplicate")
    require(len(check(prior.replace("    assert","    if x:\n        assert",1))["lost"])==1,
            "Changed execution condition")
    return dict(reobserved=2,detected_regressions=2,changed_tests=6)


def protocols():
    source="def pairs(x):\n    return [(x+1, 4)]\n"
    probes,cost=lab.execute([source],"pairs",[[3],[4],[5]],mode="limited",expected=[[[4,4]],[[5,4]],[[6,4]]])
    require(probes[0].matched([[[4,4]],[[5,4]],[[6,4]]]),"A correct sequence was pruned")
    source="def rate(x):\n    v = 0\n    for _ in range(x):\n        v -= 1\n    return v\n"
    test=repair.investigate(source,"rate",[([2],2),([1250],1250),([9],9)],budget=64)
    require(test.statistics["longer_probes"]>0 and test.selection(),"Unprobed long case")
    return dict(JSON_tuple_list=True,longer=test.statistics["longer_probes"],edit=test.selection().action.rule)


def setup():
    files={"pkg/__init__.py":"from .counting import price\n",
           "pkg/counting.py":'def price(k):\n    return k * 2\n',
           "tests/test_counting.py":"from pkg import price as total\n"
                "def test_amount():\n    assert total(3) == 6\n    assert total(1) == 2\n",
           "examples.py":'def qualifies(n):\n    """Discovery.\\n\\n    >>> qualifies(5)\\n    1\\n    """\n    return n > 3\n',
           "readme.md":"notes"}
    return Project.from_text("example",files)


def checks():
    p=setup()
    collection=Collection(p)
    readout=Readings()
    first=readout.scan(collection)
    require(first.summary()["states"]=={"agree":1,"type difference":1},"Unexpected projection")
    again=readout.scan(collection)
    require(again.performance.get("reused")==1,"Non-conforming example became success")
    # Two distinct projects can never share the original execution receipt through this cache.
    foreign=Project("foreign",p.files)
    require(not readout.scan(Collection(foreign)).performance.get("reused"),"Other project")
    actor="pkg/counting.py"
    modified=p.imagine(p.revision,[(actor,p.manifest[actor],p.source(actor).replace("*","-"))])
    news=readout.scan(Collection(modified))
    require(news.summary()["states"]=={"different":1,"type difference":1}
            and not news.performance.get("reused"),"Stored result survived a changed definition")
    test="tests/test_counting.py"
    version=p.imagine(p.revision,[(test,p.manifest[test],p.source(test)+"    assert total(3) == 7\n")])
    require(len(Collection(version).conflicts)==1,"Contradictory claims hidden")
    shadow=p.source(test).replace("    assert","    total = int\n    assert",1)
    problem=p.imagine(p.revision,[(test,p.manifest[test],shadow)])
    require(len(Collection(problem).contracts)==1,"Shadowed function received a test")
    def printed(how):
        body=p.source("examples.py")+"\nclass TestBits:\n    def test_flag(self):\n        self.assertEqual(qualifies(5), 1)\n        assert qualifies(2) == "+how+"\n"
        manifest=p.manifest
        group=Collection(p.imagine(p.revision,[("examples.py",manifest["examples.py"],body)]))
        require(group.coverage["assertEqual"]==1 and group.coverage["assert"]==3 and
                group.coverage["doctest"]==1,"Lost mixed obligations")
        return readout.scan(group).summary()["states"]
    require(printed("0")=={"agree":1,"type difference":1},"Python equality became a repair")
    require(printed("1")=={"agree":1,"different":1},"Real mismatch disappeared")
    return dict(aliases=True,reexports=True,unrelated=False,shadow_rejected=True,doctest_disagreement=True,
                mixed_examples=True,
                stale_measurements=0)


if __name__=="__main__":
    result=dict(assertions=assertions(),execution=protocols(),evidence=checks())
    print(result)
    save(HOME/"results/workshop/survival.json",result)
