import unittest
import numpy as np
from .role_space import Roles,roles
from .role_memory import retain
from .inquest import holes,neighborhood
from .grounded_repair import trusted,relations
from .spectrum import interactions,STATES
from .repo_context import context,field_lab
from evaluation.extra_witness import exceptions

class TestInquest(unittest.TestCase):
    def test_equivariance(self):
        a=roles("def sq(x): return x*x")
        self.assertEqual(a,roles("def renamed(y): return y*y"))
        self.assertNotEqual(a,roles("def sq(x): return x+x"))
    def test_protect(self):
        prev=Roles.restore(dict(vocab={"old":0},weights=[2.]))
        fresh=Roles.restore(dict(vocab={"new":0,"old":1},weights=[3.,-4.]))
        examples=[([{"old":1},{}],[True,False])]
        risk,moved=retain(prev,fresh,examples)
        self.assertEqual(risk,1)
        self.assertGreater(moved,0)
        self.assertGreater(fresh.weights[1],0)
        self.assertAlmostEqual(fresh.weights[0],3.)
        self.assertEqual(fresh.export(),Roles.restore(fresh.export()).export())
    def test_holdout_projection(self):
        rng=np.random.default_rng(42)
        x=rng.choice([-1.,1.],(40,12))
        z=rng.choice([-1.,1.],(32,8))
        z[:,1]=z[:,0]*x[:32,2]
        scores=interactions(x[:32],z,x[32:])
        self.assertTrue(np.all((scores@(STATES[:,0]*STATES[:,1]))*x[32:,2]>0))
    def test_guard_global(self):
        self.assertFalse(trusted(dict(reason="single stated expected value")))
        self.assertTrue(trusted(dict(reason="explicit assertion")))
    def test_print(self):
        files={"lib.py":"def f(x): return x"}
        report="~~~python\nfrom lib import f\nv = 4\nprint(v+1)\nprint(f(v))\n~~~"
        self.assertEqual(next(relations(files,report))["op"],"same")
    def test_holes(self):
        p=dict(expr="f(7)",setup="from lib import f",op="equal",want="9")
        self.assertEqual(next(holes(p))[1],(7,9))
        self.assertNotIn(p["expr"],[q["expr"]for q in neighborhood(p)])
    def test_requested_exception(self):
        from .review_repair import classify
        old=dict(phase="value",hit=[["lib.py","f"]],kind="int",representation="3")
        new=dict(phase="observe",hit=old["hit"],error="IndexError")
        self.assertEqual(classify(dict(op="raises",want="IndexError"),old,new),"boundary")
        self.assertEqual(classify(dict(op="raises",want="ValueError"),old,new),"regression")
        self.assertEqual(classify(dict(op="equal",want="1"),old,None),"unknown")
    def test_missing_data(self):
        from .contrast_contract import isolate,contrasts
        files={"mini.py":"def head(it):\n    a, b = next(it, (None, None))\n    if b is None:\n        return 0\n    return a\n"}
        p=dict(op="same",setup="pool = [4, None, 2]",expr="left(pool) == right(pool)")
        packet=dict(test=p,baseline=dict(lines=[("mini.py",3)]))
        changes=list(isolate(files,packet))
        self.assertEqual(len(changes),1)
        self.assertIn("(None, _missing_value)",changes[0]["edit"][-1])
        self.assertGreater(len(list(contrasts(p))),3)
        p["setup"]="pool = [1,2]"
        self.assertFalse(list(isolate(files,packet)))
    def test_deferred(self):
        from .shared_boundary import ungrounded
        q=dict(reason="expected transcript",want="4")
        self.assertTrue(ungrounded("~~~\n>>> del d[0]\n>>> len(d)\n4\n~~~",q))
        self.assertFalse(ungrounded("~~~\n>>> len(d)\n4\n~~~",q))
    def test_crash_is_not_a_contract(self):
        from .issue_partner import decide
        result=decide({},"",dict(goal=dict(op="completes")),dict())
        self.assertIsNone(result["edit"])
    def test_guest_restored(self):
        base=field_lab.bundle
        with self.assertRaises(RuntimeError):
            with context():raise RuntimeError()
        self.assertIs(base,field_lab.bundle)
    def test_raises(self):
        f={"t.py":"def f(x): return x","test_t.py":"from t import f\nimport pytest\ndef test_foo():\n    with pytest.raises(IndexError):\n        f(3)"}
        p=next(exceptions(f,["test_t.py"]))
        self.assertEqual((p["op"],p["want"]),("raises","IndexError"))
if __name__=="__main__":unittest.main()
