import unittest
from .experience_mind import ExperienceMind,fit,predict,particles,torch,np
from .order_search import discover,solve
from .recurrent_verify import reduce_rule
from .recurrent_runtime import restored

def example(seed=733):
    rng=np.random.default_rng(seed)
    x=rng.choice([-1,1],(40,12))
    z=x[:,:8].copy()
    for col in rng.permutation(4):
        z=np.where(x[:,[8+col]]>0,z[:,rng.permutation(8)],z)
    r=np.c_[z[:,0]*z[:,3],z[:,6]]
    return x[:32],z[:32],r[:32],x[32:],z[32:]

class TestExperience(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.agent=ExperienceMind()

    def test_inference_without_labels(self):
        x,z,r,q,t=example()
        before=self.agent.choose(x,z,r,q)
        after=self.agent.choose(x,z,r,q[::-1])
        np.testing.assert_allclose(before["scores"],after["scores"][::-1],atol=2e-6)
        self.assertTrue(before["path_accepted"])
        np.testing.assert_array_equal(t[before["index"]],before["effect"])

    def test_batch_isolation(self):
        rows=[example(),example(100)]
        batch=[np.stack(col)for col in list(zip(*rows))[:4]]
        outputs,flags=self.agent.decide(*batch)
        one=self.agent.choose(*rows[0][:4])
        np.testing.assert_allclose(outputs[0]["adaptive"][0],one["scores"],atol=2e-6)

    def test_replay(self):
        rng=np.random.default_rng(42)
        x=rng.choice([-1,1],(64,12))
        z=x[:,rng.permutation(8)]
        z=np.where(x[:,[10]]>0,z[:,rng.permutation(8)],z)
        v,s=discover(x,z,x[:3])
        self.assertTrue((s==1).all())
        np.testing.assert_array_equal(v,z[:3])

    def test_missing_branch(self):
        x,z,r,q,_=example()
        y=z.copy()
        flag=x[:,8]>0
        y[flag,:3]=np.sort(z[flag,:3],axis=1)
        query=q.copy()
        query[:,8]=-1
        values,support=discover(x,y,query)
        self.assertTrue(np.isfinite(values).all())

    def test_contradiction(self):
        x,z,_,q,_=example()
        self.assertIsNone(solve(np.vstack([x[:,:8],x[0,:8]]),np.vstack([z,-z[0]]),
           np.vstack([x[:,8:],x[0,8:]]),q[:,:8],q[:,8:]))

    def test_particles(self):
        x,_,_,q,_=example()
        v,mass,m,failed=particles(x,x[:,:8],q,np.zeros((8,8)),32)
        self.assertFalse(failed.any())
        self.assertLessEqual(v.shape[1],32)
        np.testing.assert_allclose(mass.sum(1),1)
        np.testing.assert_array_equal(m,q[:,:8])
        x,z,r,q,t=example()
        out=self.agent.choose(x,z,r,q,small=True)
        self.assertTrue(np.isfinite(out["scores"]).all())

    def test_memory(self):
        x,z,r,q,t=example()
        v1=predict(fit(x,z),q)[0]
        v2=predict(fit(x[::-1],z[::-1]),q)[0]
        np.testing.assert_allclose(v1,v2,atol=1e-6)

    def test_bad_input(self):
        x,z,r,q,t=example()
        with self.assertRaises(ValueError):self.agent.choose(x,z,r,q*0)

if __name__=="__main__":unittest.main()
