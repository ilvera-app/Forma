import unittest
from .mind import Mind
from .intent_probe import infer
from .reason import plans,STATES
import numpy as np

class Checks(unittest.TestCase):
    def test_roundtrip(self):
        axes={i:(i,(i+2)%12)for i in range(12)}
        self.assertEqual(Mind.restore(Mind(axes).snapshot()).axes,axes)
        with self.assertRaises(ValueError):Mind.restore({"0":[0]})

    def test_counterfactual(self):
        # Hard bit 0, invariant bit 1, soft bit 2 and unrelated free coordinates.
        def rate(mid,end):
            if (mid|end)&2 or not (end&1):return None
            return 2 if end&4 else 0
        final=infer(0,1,[1]*6,rate,42,"active")[-1]
        self.assertEqual(final[:6],[0,3,1,2,4,4])

    def test_intermediate_violation(self):
        m=np.stack([STATES.copy()for _ in range(6)])
        m[0,0]=2
        m[1,2]=1
        m[2,0]=4
        m[3,4]=1
        q=[0,4095,1,2,0,0,[1,1,3,4,5,5]]
        self.assertEqual(plans(m,[q]),[(2,3)])
        q[3]=0
        self.assertEqual(plans(m,[q]),[(0,1)])

    def test_refusal(self):
        # No successful operator and no evidence of shared roles.
        r=Mind().episode(list(range(4096)),lambda a,x:x,
           [(0,1,[1]*6,lambda m,x:0 if x&1 else None)],11)
        self.assertEqual(r["memory"],{})
        self.assertFalse(any(r["plans"]))
        self.assertLessEqual(r["probes"],96)

if __name__=="__main__":unittest.main()
