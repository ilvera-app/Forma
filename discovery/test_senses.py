import unittest
from .active_sensing import explore
from .sensing import plan,pack,unpack
from .guard_transfer import schemas
from .issue_analogy import strengthen
from .active_report import fields
import numpy as np

class Senses(unittest.TestCase):
    def setUp(self):
        rng=np.random.default_rng(9541)
        v=unpack(rng.choice(4096,40,replace=False))
        self.x,self.q=v[:32],v[32:]
        self.r=rng.choice([-1,1],(32,2))
    def test_optional_api(self):
        from .observable_mind import ObservableMind
        import torch
        torch.set_num_threads(1)
        m=ObservableMind()
        inp=(self.x,self.x[:,:8],self.r,self.q)
        frozen=m.choose(*inp)
        self.assertEqual(frozen["probes"],0)
        self.assertEqual(frozen,m.choose(*inp,budget=192))
        active=m.choose(*inp,observe=lambda x:x[:,:8],budget=192)
        self.assertEqual(frozen["index"],active["prior"])
        self.assertFalse(set(active["inputs"])&set(pack(np.vstack([self.x,self.q]))))
        with self.assertRaises(ValueError):m.choose(*inp,budget=12)
    def test_blind_exclusions(self):
        for random in [False,True]:
            for n in [96,624]:
                probes=plan(self.x,self.q,n,random)
                self.assertEqual(len(set(pack(probes))),n)
                self.assertFalse(set(pack(probes))&set(pack(np.vstack([self.x,self.q]))))
    def test_adaptive_observation(self):
        for random in [False,True]:
            seen=set()
            def ask(rows):
                ids=set(pack(rows))
                self.assertFalse(ids&set(pack(np.vstack([self.x,self.q]))))
                self.assertFalse(ids&seen)
                seen.update(ids)
                return rows[:,:8]
            choice,n=explore(self.x,self.x[:,:8],self.r,self.q,np.full(8,.4),ask,random=random)
            self.assertIn(choice,range(8))
            self.assertEqual(len(seen),n)
            self.assertIn(n,[96,192,384])
    def test_confident_no_charge(self):
        result=explore(self.x,self.x[:,:8],self.r,self.q,np.array([0,1,0,0,0,0,0,0]),self.fail)
        self.assertEqual(result,(1,0))
    def test_unused_optional_role(self):
        files={"a.py":"def convert(s):\n    return s.strip()\n",
               "b.py":"def convert(x, label=None):\n    if x is None:\n        return ''\n    return x.strip()\n"}
        acts=schemas(files,[("a.py",2)])
        self.assertEqual(len(acts),1)
        self.assertIn("s is None",acts[0]["edit"][3])
        files["b.py"]=files["b.py"].replace("return ''","return label")
        self.assertFalse(schemas(files,[("a.py",2)]))
    def test_transcript_explicit(self):
        report="## Expected Result\n~~~\n{'x': 42}\n~~~"
        p=strengthen(report,dict(op="completes",want="*"))
        self.assertEqual(p["op"],"equal")
        self.assertEqual(p["want"],"{'x': 42}")
if __name__=="__main__":unittest.main()
