from .experience_store import ExperienceStore,torch,np
from .neighbor_runtime import gather
from .experience import practice
import unittest,tempfile
from pathlib import Path
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
        cls.agent=ExperienceStore()
    def setUp(self):
        torch.manual_seed(19723)
        self.agent.worlds.clear()
        epi,_=practice(1,True)
        self.examples=[tuple(z[0]for z in row)for row in epi]
        self.q,self.a,_=self.examples[0]
        rng=np.random.default_rng(7441)
        ids=np.r_[rng.choice(np.arange(16,4096),32,replace=False),np.arange(8)]
        v=((ids[:,None]>>np.arange(12))&1)*2-1
        self.packet=v[:32],rng.choice([-1,1],(32,8)),rng.choice([-1,1],(32,2)),v[32:]
    def test_isolation(self):
        b=self.agent
        self.assertEqual(b.update("w",self.examples,steps=4),32)
        y=b.forecast("w",self.q,self.a)
        b.update("other",self.examples,steps=5)
        self.assertTrue(torch.equal(y,b.forecast("w",self.q,self.a)))
        with tempfile.TemporaryDirectory()as d:
            f=Path(d)/"store.pt"
            b.save(f)
            other=ExperienceStore.load(f)
            self.assertTrue(torch.equal(y,other.forecast("w",self.q,self.a)))
            self.assertEqual(other.update("w",self.examples,steps=2),64)
            self.assertEqual(b.worlds["w"]["count"],32)
    def test_invalid_update(self):
        b=self.agent
        b.update("w",self.examples,steps=2)
        with self.assertRaises(ValueError):b.update("w",[(self.q,self.a[:,:1],self.q)])
        with self.assertRaises(ValueError):b.update("w",[(self.q,self.a,self.q[:,None])])
        self.assertEqual(b.worlds["w"]["count"],32)
    def test_parallel(self):
        from .parallel_worlds import ParallelWorlds
        a=ParallelWorlds()
        b=ParallelWorlds()
        other=[(x,-u,-y)for x,u,y in self.examples]
        a.update_many({"x":self.examples,"y":other},steps=4)
        b.update_many({"y":self.examples,"x":self.examples},steps=4)
        self.assertTrue(torch.equal(a.forecast("x",self.q,self.a),b.forecast("x",self.q,self.a)))
        before=a.forecast("x",self.q,self.a)
        with self.assertRaises(ValueError):a.update_many({"x":self.examples,"z":other},steps=2)
        self.assertTrue(torch.equal(before,a.forecast("x",self.q,self.a)))
        self.assertEqual(a.update_many({"x":self.examples,"y":other},steps=3),{"x":64,"y":64})
    def test_no_probes(self):
        a=self.agent.choose(*self.packet,observe=self.fail)
        self.assertEqual(a["extra"],0)
        self.assertEqual(a,self.agent.choose(*self.packet))
        with self.assertRaises(ValueError):self.agent.choose(*self.packet,budget=512)
    def test_omitted_neighbors(self):
        x,z,r,q=self.packet
        for n in (96,512):
            def obs(rows):
                self.assertEqual(len(set(map(tuple,rows))),n)
                self.assertFalse(set(map(tuple,rows))&set(map(tuple,np.concatenate([x,q]))))
                return rows[:,:8]
            out=self.agent.choose(*self.packet,observe=obs,budget=n)
            self.assertEqual(out["extra"],n)
            self.assertTrue(np.isfinite(out["scores"]).all())
        with self.assertRaises(ValueError):gather(q[None],q[None],q[None])
    def test_context_labels(self):
        x,z,r,q=map(lambda a:torch.tensor(a[None],dtype=torch.float32),self.packet)
        shared=self.agent.shared
        a,_=shared.predict(shared.encode(x,z,r),q)
        b,_=shared.predict(shared.encode(x,z,-r),q)
        torch.testing.assert_close(a,b)
        perm=torch.randperm(32)
        c,_=shared.predict(shared.encode(x[:,perm],z[:,perm],r[:,perm]),q)
        torch.testing.assert_close(a,c,rtol=.002,atol=.002)
    def test_flat_transfer(self):
        x,z,_,q=map(lambda a:torch.tensor(a[None],dtype=torch.float32),self.packet)
        shared=self.agent.shared
        one=shared.flat_update(x,z,q)
        two=shared.flat_update(torch.cat([x,-x]),torch.cat([z,z]),torch.cat([q,q]))
        torch.testing.assert_close(one,two[:1])
if __name__=="__main__":unittest.main()
