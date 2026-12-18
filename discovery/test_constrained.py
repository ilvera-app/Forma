import tempfile,unittest
from .constrained_session import Learner,Constrained,np,UTILITY
from .joint_python import make,run
from forma.paths import read,save
from threadpoolctl import threadpool_limits

class Tests(unittest.TestCase):
    def test_projection_is_not_stuck(self):
        net=Constrained()
        n=len(net.w)
        d=np.zeros((1,n))
        d[0,1]=1.
        net.constraints=d
        net.bound=np.array([.01])
        net.b[1,:]=-UTILITY
        net.b[2,:]=UTILITY
        with threadpool_limits(limits=1):net.consolidate()
        value=net.w@UTILITY
        self.assertAlmostEqual(value[1],.01,places=7)
        self.assertGreater(value[2],.1)
    def test_restart(self):
        with tempfile.TemporaryDirectory()as root:
            a=Learner(root)
            src="def f(a,b):\n    return a < b\n"
            def verify(s):
                try:f=make(s)
                except (ValueError,SyntaxError):return [],False
                return [int(run(f,p)[0])for p in [([1,1],True),([2,3],True),([3,1],False)]],True
            r=a.propose(src,[0,1,1],[[2],[2],[2]],verify,10)
            self.assertLessEqual(len(r["log"]),10)
            b=Learner(root)
            self.assertEqual(b.count,1)
            rec=b.consolidate()
            self.assertGreater(rec["movement"],0)
            c=Learner(root)
            np.testing.assert_array_equal(b.policy.w,c.policy.w)
            self.assertIsNone(c.consolidate())
            self.assertEqual(c.version,1)
    def test_rerank(self):
        with tempfile.TemporaryDirectory()as root:
            a=Learner(root)
            src="def f(x):\n    return x+1\n"
            entries=[dict(lo=23,hi=24,text=v,op="constant",weight=1,line=2)for v in ["0","2"]]
            self.assertEqual(sorted(a.rerank(src,[0],[[2]],entries)),[0,1])
            a.rerank(src,[0],[[2]],entries)
            self.assertEqual(len(a.replay.items),1)
            a.rerank(src,[1],[[2]],entries)
            self.assertEqual(len(a.replay.items),2)
    def test_refuse_incomplete(self):
        with tempfile.TemporaryDirectory()as root:
            a=Learner(root)
            with self.assertRaises(ValueError):a.propose("def f(x):\n    return x + 1\n",[0,1],[],lambda _:([1],True))
            self.assertEqual(a.count,0)
    def test_changed_evidence(self):
        with tempfile.TemporaryDirectory()as root:
            a=Learner(root)
            a.propose("def f(x):\n    return x + 1\n",[0],[],lambda _:([0],True),1)
            f=a.probe_path(0)
            r=read(f)
            r["data"]["y"][0][2]=1
            save(f,r)
            with self.assertRaises(ValueError):a.consolidate()

if __name__=="__main__":unittest.main()
