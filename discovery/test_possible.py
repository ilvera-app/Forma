import itertools
import unittest
import numpy as np
import torch
from .possible_demo import recommend, load_joint
from .proof_trial import instance, judge, A
from .certify import forced
from .possible import Program, codes


class Checks(unittest.TestCase):
    def test_exhaustive_truth_tables(self):
        # Independent oracle enumerates every function, then counts its
        # essential arguments directly by flipping each bit.
        x = np.array(list(itertools.product([-1,1],repeat=3)))
        f = np.array(list(itertools.product([-1,1],repeat=8)))
        deps = sum((f != f[:,np.arange(8)^k]).any(1) for k in (1,2,4))
        for limit in (1,2,3):
            for obs in itertools.product([-1,1], repeat=5):
                keep = (deps<=limit) & (f[:,:5]==obs).all(1)
                result = forced(x[:5],np.array(obs)[:,None],x,limit)
                if keep.any():
                    wanted = (f[keep].min(0)+f[keep].max(0))//2
                    np.testing.assert_array_equal(result[:,0], wanted)
                else:
                    self.assertIsNone(result)

    def test_conflict(self):
        self.assertIsNone(forced(np.ones((2,3)),np.array([[1],[-1]]),np.ones((1,3)),3))

    def test_consistent(self):
        x = np.array(list(itertools.product([-1,1], repeat=3)))
        p = Program(x[:3],x[:3],np.full((10,3),7),np.random.default_rng(42))
        q = np.tile(codes(x),(10,1))
        np.testing.assert_array_equal(p(q), p(q[:,::-1])[:,::-1])
        np.testing.assert_array_equal(p(q)[:,:3],np.tile(x[:3],(10,1,1)))

    def test_four_only(self):
        torch.set_num_threads(1)
        model = load_joint()
        total = 0
        for seed in range(10):
            data,step,rate = instance("local",seed)
            queries = []
            def observe(ids):
                queries.extend(ids)
                mid = step(np.c_[np.tile(data[-1],(len(ids),1)),A[ids]])
                return mid,rate(mid)
            result = recommend(model,data,observe,3)
            self.assertEqual(len(queries),4)
            self.assertEqual(len(set(queries)),4)
            if result["conditional_plan"] is not None:
                i,j = result["conditional_plan"]
                self.assertIn(i,queries)
                self.assertTrue(judge((data,step,rate))[1][16*i+j])
                total += 1
        self.assertGreater(total,0)


if __name__ == "__main__":
    unittest.main()
