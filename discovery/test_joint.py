import tempfile,unittest
from .joint_session import Session,Core,features,np,read,P,D,key
from .joint_goals import Agenda
from .joint_python import make,run
from .joint_core import require
from evaluation.journeys import cases
from evaluation.recurrent_trial import make as problem
from evaluation.relation_trial import tasks
import torch

class Joint(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
    def test_cross_task_restart(self):
        with tempfile.TemporaryDirectory()as root:
            a=Session(root)
            n=a.agenda.core.n
            src="def f(a,b):\n    return a < b\n"
            examples=[([3,3],True),([1,3],True),([5,2],False)]
            def verify(code):
                fn=make(code)
                return [int(run(fn,pair)[0])for pair in examples],True
            answer=a.repair(src,[0,1,1],verify)
            self.assertTrue(answer["chosen"])
            b=Session(root)
            self.assertEqual(a.head,b.head)
            self.assertGreater(b.agenda.core.n,n)
            self.assertEqual(a.agenda.export(),b.agenda.export())
            cmd,obs,s,g,table,_=next(cases("hidden",636454))
            result=b.route("one",cmd,s,g,obs,lambda s,k:table[s,k],budget=12)
            self.assertLessEqual(len(result["calls"]),12)
            c=Session(root)
            self.assertEqual(b.worlds,c.worlds)
            self.assertEqual(c.index,2)
            v=problem("v1",tasks("v1")[0])[0]
            self.assertEqual(c.choose(*v),b.choose(*v))
    def test_no_incomplete_pass(self):
        with tempfile.TemporaryDirectory()as root:
            a=Session(root)
            src="def f(a):\n    return a + 1\n"
            with self.assertRaises(ValueError):a.repair(src,[1,0],lambda code:([1],True))
            self.assertFalse(a.file().exists())
            result=a.repair(src,[0,1],lambda code:([1],False),budget=2)
            self.assertEqual(len(result["trace"]),2)
            self.assertFalse(result["chosen"])
    def test_do_not_solve_with_single_unverified_claim(self):
        a=Agenda()
        actions=[dict(op="x",weight=1,line=1,text="a",lo=0,hi=1),
                 dict(op="y",weight=1,line=1,text="b",lo=2,hi=3)]
        seen=[]
        def check(pair):
            seen.append(pair)
            return [0,0],True
        result=a.solve("a+b",actions,[0,0],lambda j:([int(j==0),int(j==1)],True),check)
        self.assertEqual(len(seen),1)
        self.assertFalse(result["chosen"])
    def test_freeze(self):
        core=Core()
        old=key(core.export())
        x=features(.5,.4,.2,.6,.7,.5)
        core.predict(x)
        self.assertEqual(old,key(core.export()))
        with self.assertRaises(ValueError):core.observe(x,2.)
        self.assertEqual(old,key(core.export()))
if __name__=="__main__":unittest.main()
