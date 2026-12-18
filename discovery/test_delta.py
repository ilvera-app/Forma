import tempfile,unittest
from .delta_memory import *
from .consequence_space import WIDTH
from .joint_python import make,run
from .delta_rules import Rules

class Tests(unittest.TestCase):
    def test_comparison_tie(self):
        net=Protected()
        x=np.zeros((3,WIDTH))
        x[:2,1]=1.
        x[2,2]=1.
        y=np.array([[1.,0.,1.],[0,0,0],[0,0,0]])
        net.protect(x,y)
        self.assertEqual(len(net.bound),1)
        net.observe(x,np.array([[0,1,0],[0,1,0],[1,0,1]]))
        net.consolidate()
        self.assertEqual(net.rank(x).argmax(),0)
    def test_live(self):
        src="def f(x,y):\n    return x < y\n"
        tests=[([1,1],True),([2,1],False),([2,3],True)]
        def probe(s):
            try:fn=make(s)
            except Exception:return [],False
            return [int(run(fn,p)[0])for p in tests],True
        with tempfile.TemporaryDirectory()as root:
            a=CodingSession(root)
            rec=a.propose(src,[0,1,1],[[2],[2],[2]],probe,budget=40)
            self.assertTrue(rec["edits"])
            self.assertTrue(all(probe(patch(src,rec["edits"]))[0]))
            b=CodingSession(root)
            self.assertEqual(a.head,b.head)
            np.testing.assert_array_equal(a.net.w,b.net.w)
            self.assertEqual(b.index,1)
            with self.assertRaises(ValueError):b.propose(src,[0,1],[],lambda s:([1],True))
            self.assertEqual(CodingSession(root).index,1)
            (b.home/"00000000.npz").write_bytes(b"damaged")
            with self.assertRaises(ValueError):CodingSession(root)
    def test_zero(self):
        with tempfile.TemporaryDirectory()as root:
            result=CodingSession(root).propose("def f(x):\n    return x + 1\n",[0],[],self.fail,budget=0)
            self.assertFalse(result["edits"])
    def test_transfer(self):
        rules=Rules()
        rules.learn(["return","foo","+","foo"],["return","foo","*","foo"])
        self.assertIn(["return","bar","*","bar"],[a for a,_ in rules.predict(["return","bar","+","bar"])])
if __name__=="__main__":unittest.main()
