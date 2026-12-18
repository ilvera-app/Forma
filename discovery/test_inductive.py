import unittest
from .inductive_demo import Predictor as Mind,torch,np
from .conditional_laws import distribution
from .latent_factors import word_law
from .recode import projection
from .diverse_training import practice

class TestInduction(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.m=Mind()

    def test_unknown_digits(self):
        rng=np.random.default_rng(445)
        x=rng.choice([-1,1],(96,12))
        a,b,c=np.split(x>0,[3,8],axis=1)
        y=(a@[1,2,4]-7)*(b@[1,2,4,8,16]+29)+c@[1,2,4,8]-53
        z=2*((y[:,None]>>rng.permutation(8))&1)-1
        x=x[:,rng.permutation(12)]
        pred=word_law(x[:32],z[:32],x[32:])
        self.assertIsNotNone(pred)
        np.testing.assert_array_equal(pred[0],z[32:])

    def test_contradiction(self):
        x,z,r=practice("equations",13145)
        self.assertIsNone(word_law(np.vstack([x[:32],x[0]]),np.vstack([z[:32],-z[0]]),x[32:]))

    def test_candidate_order(self):
        x,z,r=practice("coupled",4037)
        a=self.m.choose(x[:32],z[:32],r[:32],x[32:40])
        b=self.m.choose(x[:32],z[:32],r[:32],x[32:40][::-1])
        np.testing.assert_allclose(a["scores"],b["scores"][::-1],atol=2e-6)

    def test_batch_isolation(self):
        jobs=[practice(k,9047)for k in ["sparse","routing","projection"]]
        x,z,r=map(np.stack,zip(*jobs))
        batch=self.m.batch(x[:,:32],z[:,:32],r[:,:32],x[:,32:40])
        for i,(a,b,c) in enumerate(jobs):
            v=self.m.choose(a[:32],b[:32],c[:32],a[32:40])
            np.testing.assert_allclose(batch[i][0]["decision"][2],v["scores"],atol=2e-6)
    def test_no_self_link(self):
        # If every value is constant or never changes, the numerical result
        # must still be finite even when ties leave dependencies ambiguous.
        x,z,r=practice("sparse",4197)
        y=np.ones_like(z[:32])
        for a in distribution(x[:32],y,x[32:40]):self.assertTrue(np.isfinite(a).all())
    def test_invalid(self):
        x,z,r=practice("sparse",115)
        with self.assertRaises(ValueError):self.m.choose(x[:32],z[:32],r[:32],x[32:40]*0)
    def test_induced_count(self):
        rng=np.random.default_rng(233)
        x=rng.choice([-1.,1.],size=(128,8))
        y=x.copy()
        y[:,[1,2,5]]=np.sort(y[:,[1,2,5]],1)
        pred=projection(x[:64],y[:64],x[64:])
        self.assertIsNotNone(pred)
        np.testing.assert_array_equal(pred[0],y[64:])

if __name__=="__main__":unittest.main()
