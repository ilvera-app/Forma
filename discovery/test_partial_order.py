import unittest
from .inductive_revision import PartialMind,torch,np
from .partial_order import partial_fit,apply,infer
from .diverse_training import practice

class PartialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.m=PartialMind()
    def test_erased_channels(self):
        rng=np.random.default_rng(744)
        x=rng.choice([-1,1],(80,8))
        c=rng.choice([-1,1],(80,3))
        y=x[:,rng.permutation(8)]
        for col in rng.permutation(3):
            y=np.where(c[:,[col]]>0,y[:,rng.permutation(8)],y)
        visible=y.copy()
        visible[rng.random(y.shape)<.2]=0
        paths=partial_fit(x,visible,c)
        self.assertTrue(len(paths))
        for path,end in paths:
            proposed=apply(x,c,path,end)
            np.testing.assert_array_equal(proposed[visible!=0],visible[visible!=0])
    def test_inconsistent_rows(self):
        rng=np.random.default_rng(725)
        x=rng.choice([-1,1],(32,8))
        x[0]=x[1]
        z=x.copy()
        z[0,0]*=-1
        self.assertEqual(partial_fit(x,z,np.ones((32,1))),[])
    def test_query_permutation(self):
        x,z,r=practice("projection",40620)
        a=self.m.choose(x[:32],z[:32],r[:32],x[32:40])
        b=self.m.choose(x[:32],z[:32],r[:32],x[32:40][::-1])
        np.testing.assert_allclose(a["scores"],b["scores"][::-1],atol=2e-6)
    def test_no_answer_lookup(self):
        x,z,r=practice("equations",877)
        batch=self.m.batch(x[None,:32],z[None,:32],r[None,:32],x[None,32:40])
        self.assertEqual(batch[0][1][2],0)
        self.assertTrue(np.isfinite(batch[0][0]["decision"][2]).all())
if __name__=="__main__":unittest.main()
