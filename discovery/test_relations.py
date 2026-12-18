import numpy as np
import unittest
from .relation_runtime import RelationMind,torch
from .relation_model import feasible,STATES,forecast
from .relation_bank import conserved

class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.m=RelationMind()
        rng=np.random.default_rng(413)
        x=rng.choice([-1,1],(2,40,12))
        z=x[:,:32,:8]
        r=z[:,:,:2]
        cls.data=x[:,:32],z,r,x[:,32:]

    def test_unchanged_under_reordering(self):
        x,z,r,q=self.data
        a=self.m.predict(x,z,r,q)
        b=self.m.predict(x,z,r,q[:,::-1].copy())
        for u,v in zip(a,b):
            np.testing.assert_allclose(u["scores"],v["scores"][::-1],atol=1e-5)
            np.testing.assert_array_equal(u["state"],v["state"][::-1])

    def test_batch_isolation(self):
        a=self.m.predict(*self.data)
        b=self.m.predict(*(t[:1]for t in self.data),controls=True)
        np.testing.assert_allclose(a[0]["scores"],b[0]["scores"],atol=1e-5)

    def test_discovered_constraint(self):
        x,z,r,q=[a[0]for a in self.data]
        mask=feasible(x,z,q)
        np.testing.assert_array_equal(mask.sum(1),np.ones(len(q)))
        np.testing.assert_array_equal(STATES[mask.argmax(1)],q[:,:8])
        self.assertTrue(conserved(x,z,q)[1])
        self.assertFalse(conserved(x,-z,q)[1])

    def test_uncertainty(self):
        score,_=forecast(np.zeros((2,8)),np.ones((2,256),bool),(STATES[:,:2]>0).all(1))
        np.testing.assert_allclose(score,[.25,.25])

    def test_invalid_input(self):
        x,z,r,q=self.data
        with self.assertRaises(ValueError):self.m.predict(x,z,r,q*0)

if __name__=="__main__":unittest.main()
