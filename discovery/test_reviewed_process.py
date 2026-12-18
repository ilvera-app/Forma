import unittest
from .reviewed_process import ReviewedProcess,torch
from .consequence_gate import Forecast

class Check(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(2)
        cls.agent=ReviewedProcess()
    def setUp(self):
        torch.manual_seed(47)
        self.x=torch.randint(2,(64,6))*2.-1
        self.e=torch.randint(2,(64,4))*2.-1
        self.z=self.x.roll(1,1)
        self.mask=torch.arange(64)%2
        self.q=self.x[:7].clone()
        self.t=self.e[:28].reshape(7,4,4)
    def call(self,**changes):
        args=dict(before=self.x,events=self.e,after=self.z,approve=self.mask,start=self.q,future=self.t)
        return self.agent.predict(**(args|changes))
    def test_without_evidence(self):
        self.assertIsNone(self.call(approve=self.mask*0)["states"])
        with self.assertRaises(ValueError):self.call(approve=self.mask+1)
        with self.assertRaises(ValueError):self.call(start=self.q*0)
    def test_rejected_device_isolation(self):
        y=self.z.clone()
        y[self.mask==0]*=-1
        self.assertTrue(torch.equal(self.call()["states"],self.call(after=y)["states"]))
    def test_temporal(self):
        a=self.call()
        self.assertIsNone(a["approval_logits"])
        self.assertTrue(torch.equal(a["states"][:,:2],self.call(future=self.t[:,:2])["states"]))
    def test_preference_separation(self):
        a=self.call(preferences=(self.x,self.z[:,0]))
        b=self.call(preferences=(self.x,-self.z[:,0]))
        self.assertTrue(torch.equal(a["states"],b["states"]))
        self.assertFalse(torch.equal(a["approval_logits"],b["approval_logits"]))
    def test_permutation(self):
        perm=torch.randperm(6)
        a=self.call()["states"]
        b=self.call(before=self.x[:,perm],after=self.z[:,perm],start=self.q[:,perm])["states"]
        self.assertTrue(torch.equal(a[:,:,perm],b))
if __name__=="__main__":unittest.main()
