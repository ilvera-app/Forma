from pathlib import Path
import tempfile,unittest,copy
import torch
from .endpoint_bridge import fit_bridge
from .tensor_process import TensorProcess
from .harmonic_memory import train
from .verified_memory import VerifiedMemory
from .continual_core import accuracy
from .adaptive_endpoint_process import AdaptiveProcess
from .fast_continuity import FastContinuity
from forma.paths import read,STATE,HOME,sha

class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
    def setUp(self):
        torch.manual_seed(19723)
    def rand(self,*dims):
        return torch.randint(2,dims)*2.-1
    def data(self):
        x=self.rand(2,40,12)
        z=self.rand(2,40,8)
        return x[:,:32],z[:,:32],x[:,32:],z[:,32:]
    def test_bad_suffix(self):
        x,a,y=self.rand(1,8,6),self.rand(1,1,3,4).expand(1,8,-1,-1),self.rand(1,8,6)
        b=torch.cat([self.rand(1,8,1,4),a],2)
        b[:,0,2]*=-1
        for learner in (fit_bridge,TensorProcess().compile):
            with self.assertRaises(ValueError):learner((x,a,y),(x,b,y))
    def test_batch_isolation(self):
        x,z,q,y=self.data()
        m=TensorProcess()
        a=m(x,z,q)
        z[1]*=-1
        b=m(x,z,q)
        self.assertTrue(torch.equal(a[0],b[0]))
    def test_harmonic_has_no_state_table(self):
        # Increasing the state width increases the parameter count linearly.
        x,a,y=self.rand(2,12,10),self.rand(2,12,4,3),self.rand(2,12,10)
        model=train([(x,a,y)],steps=3,width=8)
        self.assertEqual(model.phase.shape,(2,14,8))
        self.assertTrue(torch.isfinite(model(x,a)).all())
    def test_invalid_is_atomic(self):
        m=VerifiedMemory()
        x,z,q,y=self.data()
        snapshot=copy.deepcopy(m.net.delta.state_dict())
        with self.assertRaises(ValueError):
            m.advance([(x,z,q,y),(x,z,q,torch.zeros_like(y))],self.data())
        self.assertEqual((m.seen,m.log,m.anchors,m.bank),(0,[],[],[]))
        for k,v in m.net.delta.state_dict().items():self.assertTrue(torch.equal(v,snapshot[k]))
    def test_resume_and_reject(self):
        m=VerifiedMemory()
        source=[self.data()for _ in range(3)]
        with tempfile.TemporaryDirectory()as d:
            f=Path(d)/"backup.pt"
            m.observe(source,self.data(),f)
            b=VerifiedMemory.load(f)
            self.assertEqual(b.seen,m.seen)
            check=self.data()
            old=[m.net(x,z,q).detach()for x,z,q,y in m.anchors+[check]]
            a=m.advance(source,check)
            self.assertEqual(a,b.advance(source,check))
            for (x,z,q,y),prior in zip(m.anchors,old):
                v=m.net(x,z,q)
                self.assertTrue(torch.equal(v,b.net(x,z,q)))
                self.assertFalse(bool((accuracy(prior,y)&~accuracy(v,y)).any()))
                if not a["accepted"]:self.assertTrue(torch.equal(v,prior))
    def test_overlapping_evidence_refused(self):
        x,z,q,y=self.data()
        with self.assertRaises(ValueError):VerifiedMemory().choose(x,z,self.rand(2,32,2),x[:,:8])
    def test_previous_action_at_initialization(self):
        x,z,q,y=self.data()
        r=self.rand(2,32,2)
        m=VerifiedMemory()
        a=m.net.base.decide(x,z,r,q)[0].argmax(1)
        self.assertTrue(torch.equal(a,m.choose(x,z,r,q)))
    def test_saved_process(self):
        f=STATE/"continuity-v2/pooled/revision.pt"
        self.assertEqual(sha(f),read(HOME/"results/continuity-v2/pooled/lock.json")["model"])
        m=AdaptiveProcess.restore(torch.load(f,weights_only=True,map_location="cpu"))
        x,a=self.rand(120,4,6),self.rand(120,4,12,4)
        v=m.forecast(x,a)
        x[0]*=-1
        self.assertTrue(torch.equal(v[1:],m.forecast(x,a)[1:]))
    def test_distinct_panels(self):
        base=HOME/"results/continuity-v2"
        seen=set()
        jobs=read(HOME/"results/experience/confirm/protocol.json")["jobs"]
        for key in ("foundation","plastic","interactions","living","projected","transport"):
            run=base/key/"general"
            p=read(run/"protocol.json")["jobs"]
            self.assertEqual(p["original"],jobs["original"])
            fresh=[j for panel in ("fresh_a","fresh_b")for _,j in p[panel]]
            self.assertEqual(len(fresh),2560)
            self.assertEqual(len(set(fresh)),2560)
            self.assertTrue(seen.isdisjoint(fresh))
            seen.update(fresh)
            self.assertEqual(read(run/"lock.json")["answers"],sha(STATE/"continuity-v2"/key/"general/answers.json"))
if __name__=="__main__":unittest.main()
