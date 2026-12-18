from pathlib import Path
import tempfile,unittest
import torch
from .continuing import Continuing,learning_packet
from .exact_phase import PhaseCode
from .active_continuity import Memory
from forma.paths import read,HOME,STATE

class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(2)
    def test_persistent_shared_and_local(self):
        from evaluation.active_continuity_trial import episode,matched,tensors,queries
        def sensors(seed):
            def sensor(ids,l,h):
                return [tensors([episode("mixer",seed+int(i),r,l,h)for i in ids])for r in range(3,7)]
            def links(ids,extra):
                return tuple(map(tensors,zip(*(matched("mixer",seed+int(i),extra)for i in ids))))
            return sensor,links
        x,a=tuple(2.*v-1 for v in tensors([queries(873+j,6,12)for j in range(4)]))
        with tempfile.TemporaryDirectory()as d:
            m=Continuing(d)
            initial=m.shared.seen
            r=m.study("one",4,*sensors(783181))
            self.assertIsNotNone(r["shared_update"])
            old=m.recall("one").forecast(x,a)
            m=Continuing(d)
            self.assertEqual(m.shared.seen,initial+3)
            m.study("two",4,*sensors(824782))
            m=Continuing(d)
            self.assertEqual(m.shared.seen,initial+6)
            self.assertTrue(torch.equal(m.recall("one").forecast(x,a),old))
            with self.assertRaises(ValueError):m.study("one",4,*sensors(783181))
            with self.assertRaises(ValueError):m.observe([],m.shared.anchors[-1])
            self.assertEqual(Continuing(d).meta,m.meta)
            p=Path(d)/m.meta["worlds"]["two"]["file"]
            p.write_bytes(b"invalid")
            with self.assertRaises(ValueError):m.recall("two")
    def test_no_hidden_or_inconsistent_labels(self):
        s=torch.ones(2,64,6)
        a=torch.ones(2,64,3,4)
        self.assertIsNone(learning_packet([(s,a,s)]))
        rng=torch.Generator().manual_seed(483)
        a=torch.randint(2,a.shape,generator=rng)*2.-1
        a[:,0]=a[:,1]
        z=s.clone()
        z[:,1]*=-1
        with self.assertRaises(ValueError):learning_packet([(s,a,z)])
    def test_integer_phase_composition(self):
        m=Memory.load(STATE/"continuity-v2/active/world-0.pt")
        self.assertTrue(m.temporal)
        ids,layer=m.temporal[0]
        code=PhaseCode(layer)
        x=torch.ones(len(ids),10,6)
        a=torch.randint(2,(len(ids),10,127,4))*2.-1
        z=code.encode(x)
        left=code.advance(z,a)
        right=code.advance(code.advance(z,a[:,:,:37]),a[:,:,37:])
        self.assertTrue(torch.equal(left,right))
        self.assertTrue(torch.equal(layer(x,a)>0,code.forecast(x,a)>0))
    def test_disjoint_transition_audits(self):
        base=HOME/"results/continuity-v2"
        systems=[]
        for tag in ("active","novel"):
            data=read(base/tag/"design.json")
            systems.extend(j for name,j in data["systems"])
            details=read(base/tag/"audit/scores.json")["details"]
            self.assertEqual(len(details),len(data["systems"]))
            for row in details:
                if row["verified"]:self.assertEqual(row["correct"],1024)
        self.assertEqual(len(systems),len(set(systems)))
if __name__=="__main__":unittest.main()
