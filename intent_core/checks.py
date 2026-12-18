"""Mechanism checks, deliberately separate from repository experiments."""
import unittest
from .algebra import *
from .agent import solve
from .project import *
from .guest import validate
from .hypotheses import proposals
from .conflict import conflicts


class Core(unittest.TestCase):
    def plan(self,code="from sample import Meter\nm=Meter(8)",action="m.weight(3)"):
        return make(code,action,"equal",15,1,95,"direct example")

    def test_roundtrip(self):
        for n in (1,5,50):
            plans=[self.plan(action=f"m.weight({i})")for i in range(n)]
            data=encoded(plans)
            self.assertEqual(list(map(semantic,decode(data))),list(map(semantic,plans)))
            self.assertEqual(data,encoded(decode(data)))

    def test_alpha(self):
        a,b=self.plan(),self.plan("from sample import Meter\nx = Meter(8)","x.weight(3)")
        self.assertEqual(semantic(a),semantic(b))
        self.assertNotEqual(semantic(a),semantic(self.plan(action="m.weight(4)")))

    def test_equivalent_forms(self):
        a=make("import q","q.f(2) == 'x'","predicate",True,11,100,"explicit assertion")
        b=make("import q","q.f( 2 )","equal","x",99,98,"direct example")
        self.assertEqual(semantic(a),semantic(b))
        self.assertEqual(encoded([a]),encoded([b]))
        self.assertNotEqual(a["origin"],b["origin"])

    def test_preconditions(self):
        p=make("from sample import f","(f(1)==2, f(2)==3)","implication",True,5,90,"test")
        for value,goal in [((False,False),"unknown"),((True,False),"fail"),((True,True),"pass")]:
            x=dict(phase="value",hit=[["sample.py","f"]],representation=repr(value))
            self.assertEqual(judge(p,x),goal)
            x["hit"]=[]
            self.assertEqual(judge(p,x),"unknown")

    def test_order(self):
        a=self.plan()
        b=dict(a,want="12")
        self.assertTrue(conflicts([a,b]))
        self.assertTrue(conflicts([b,a]))
        self.assertFalse(conflicts([a,a]))

    def test_typed(self):
        self.assertFalse(same(1,True))
        self.assertFalse(same([1],[True]))
        self.assertFalse(same("5",5))
        self.assertFalse(same((),[]))

    def test_sandbox(self):
        for s in ("open('x')","__import__('os')","f.__globals__","exec(x)","path.write_text('foo')"):
            with self.assertRaises(ValueError):validate("import sample",s,{"sample"})

    def test_transfer(self):
        files={"sample.py":"def render(x):\n return x.upper()\n",
               "tests/test_sample.py":"from sample import render\n\ndef test_render():\n assert render('abcd') == 'ABCD'\n"}
        text="Rendering should preserve punctuation\n\nInput:\n~~~\na-b\n~~~\nExpected output:\n~~~\nA B\n~~~"
        a=solve(text,files)
        self.assertTrue(any(x["reason"]=="test-derived guarded transfer"for x in a["audit"]),a)
        i=a["selected"]["combined"]
        self.assertIsNotNone(i)
        self.assertEqual(a["audit"][i]["verdict"],"fail")
        damaged=dict(files,**{"sample.py":"def render(x):\n return x\n"})
        altered=solve(text,damaged)
        self.assertTrue(all(x["verdict"]=="unknown"for x in altered["audit"]if x["reason"]=="test-derived guarded transfer"))

    def test_conflicting(self):
        text="~~~python\nfrom sample import render\nassert render('a')=='A'\nassert render('a')=='b'\n~~~"
        a=solve(text,{"sample.py":"def render(x):\n return x.upper()\n"})
        self.assertIsNone(a["selected"]["combined"])
        self.assertTrue(a["conflicts"])

    def test_no_invented_answer(self):
        d=solve("Make things nicer",{"x.py":"def add(x): return x+1"})
        self.assertIsNone(d["selected"]["combined"])


if __name__=="__main__":unittest.main()
