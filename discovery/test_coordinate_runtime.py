from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import torch

from .coordinate_runtime import CoordinateMemory, NeuralMemory, snapshot
from .coordinate_practice import draw
from .latent_judge import random_targets
from .latent_coordinates import discover, interval
from .orthogonal_evidence import Evidence
from .implicit_coordinates import Implicit
from forma.paths import read, sha, HOME, STATE


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(2)

    def setUp(self):
        torch.manual_seed(873921)

    def examples(self, name="exchange"):
        x,z,q,y = draw(name,12)
        keep = ~(x[:,:,None]==q[:,None]).all(3).any((1,2))
        x,z,q,y = [a[keep][:5] for a in (x,z,q,y)]
        r = random_targets(torch.cat([z,y],1))
        return x,z,r[:,:32],q,r[:,32:]

    def test_representation_recovers_original_constraints(self):
        for kind in ("sensor","differential","exchange","mix","logical","grouped","aggregate"):
            x,z,q,_ = draw(kind,24)
            code = discover(x,z,x)
            gap = (z@code.project-code.values).abs().amax()
            self.assertLess(float(gap), 1.e-3, kind)
            bit = interval(code,z)
            self.assertFalse((bit*z<0).any(),kind)

    def test_order_and_channel_neutrality(self):
        x,z,q,y = draw("exchange",12)
        a,b = torch.randperm(12),torch.randperm(8)
        row = torch.randperm(32)
        first = discover(x,z,q)
        second = discover(x[:,row][:,:,a],z[:,row][:,:,b],q[:,:,a])
        self.assertTrue(torch.allclose(first.values[:,:,b],second.values,atol=1.e-4))
        self.assertTrue(torch.allclose(first.project[:,b][:,:,b],second.project,atol=1.e-4))

    def test_teacher_forcing_not_used_at_inference(self):
        x,z,r,q,_ = self.examples()
        m = CoordinateMemory()
        observed = []
        hook = m.model.core.reader.register_forward_pre_hook(lambda module,args: observed.append(len(args)))
        a = m.choose(x,z,r,q)
        hook.remove()
        self.assertEqual(observed,[3])
        self.assertEqual(int(a[0]), int(m.choose(x[0],z[0],r[0],q[0])[0]))
        perm = torch.randperm(8)
        self.assertTrue(torch.equal(perm[m.choose(x,z,r,q[:,perm])],a))

    def test_no_analytic_decoder_on_implicit_path(self):
        m = CoordinateMemory().model
        decoder = Implicit(m.core,m.field)
        with patch("discovery.coordinate_policy.interval",side_effect=AssertionError), \
             patch("discovery.latent_coordinates.interval",side_effect=AssertionError):
            a = decoder.choose(*self.examples()[:4])
        self.assertTrue(bool(((a>=0)&(a<8)).all()))

    def test_restart_replay_safety_and_corruption(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d)/"stream.pt"
            m = CoordinateMemory(f)
            x,z,r,q,t = self.examples("sensor")
            m.observe(x,z,r,q,t)
            current = m.choose(x,z,r,q)
            other = CoordinateMemory(f)
            self.assertTrue(torch.equal(current,other.choose(x,z,r,q)))
            before = sha(f)
            with self.assertRaises(ValueError):
                other.observe(x.flip(1),z.flip(1),r.flip(1),q.flip(1),t.flip(1))
            with self.assertRaises(ValueError):
                other.observe(x,z,r,q,torch.zeros_like(t))
            with self.assertRaises(ValueError):
                other.choose(x,z,r,x[:,:8])
            self.assertEqual(sha(f),before)
            p = torch.load(f,weights_only=True)
            p["weights"]["votes"][0,0] = -100.
            torch.save(p,f)
            with self.assertRaises(ValueError):CoordinateMemory(f)

    def test_positive_semidefinite_updates(self):
        old = Evidence()
        h = torch.randn(256,38)
        h[:,6] = 1.
        for j in range(8):
            current = snapshot(j)
            delta = current.votes-old.votes
            self.assertGreaterEqual(float(torch.linalg.eigvalsh(delta).min()),-1.e-8)
            self.assertTrue(bool((current(h)>=old(h)-1.e-8).all()))
            self.assertFalse((old.accept(h)&~current.accept(h)).any())
            old = current

    def test_conflict_projection(self):
        m = Evidence()
        h = torch.randn(4,38)
        h[:,6] = 1
        v = torch.tensor([True,False,False,False])
        m.update((h,v,~v,torch.ones_like(v)))
        self.assertAlmostEqual(float(m(h)[0]),0.,places=9)
        self.assertGreater(float(m(h)[1]),0.)

    def test_neural_reload_and_feedback(self):
        with tempfile.TemporaryDirectory()as d:
            f=Path(d)/"neural.pt"
            m=NeuralMemory(f)
            batch=self.examples("differential")
            with patch("discovery.coordinate_policy.interval",side_effect=AssertionError), \
                 patch("discovery.latent_coordinates.interval",side_effect=AssertionError):
                first=m.choose(*batch[:4])
                m.observe(*batch)
                updated=NeuralMemory(f)
                self.assertTrue(torch.equal(m.choose(*batch[:4]),updated.choose(*batch[:4])))
                self.assertEqual(int(updated.memory.counts[0]),8448+len(first))
                with self.assertRaises(ValueError):updated.observe(*batch)

    def test_neural_feedback_failure_atomic(self):
        with tempfile.TemporaryDirectory()as d:
            f=Path(d)/"neural.pt"
            m=NeuralMemory(f)
            batch=self.examples("sensor")
            state=m.memory.votes.clone()
            with patch("discovery.coordinate_runtime.atomic",side_effect=OSError):
                with self.assertRaises(OSError):m.observe(*batch)
            self.assertTrue(torch.equal(state,m.memory.votes))
            self.assertFalse(f.exists())
            self.assertFalse(m.seen)

    def test_protected_correction(self):
        from .coordinate_revision import RevisingEvidence
        candidate=RevisingEvidence()
        path=STATE/"coordinate-v1/revision/updated.pt"
        self.assertEqual(sha(path),read(HOME/"results/coordinate-v1/revision/scores.json")["sha"])
        candidate.load_state_dict(torch.load(path,weights_only=True))
        before=NeuralMemory(STATE/"coordinate-v1/continuation/step-15.pt")
        rows=[torch.load(STATE/f"coordinate-v1/correction/verified-{i}.pt",weights_only=True)
              for i in range(16)]
        h,t=(torch.cat(v)for v in zip(*rows))
        left=before.memory.accept(h)
        right=candidate.accept(h)
        self.assertFalse(bool(((left==t)&(right!=t)).any()))
        self.assertFalse(bool((right&~t).any()))
        self.assertEqual(int((left!=right).sum()),2)

    def test_release(self):
        from .continual_policy import ContinualPolicy
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/"policy.pt"
            m=ContinualPolicy(f)
            batch=self.examples("sensor")
            h,y=m._training_constraints()
            protected=(m.evidence.accept(h)==y)
            with patch.object(m,"_training_constraints",side_effect=AssertionError), \
                 patch("discovery.coordinate_policy.interval",side_effect=AssertionError), \
                 patch("discovery.latent_coordinates.interval",side_effect=AssertionError):
                answer=m.choose(*batch[:4])
                self.assertEqual(len(answer),len(batch[0]))
            m.observe(*batch)
            other=ContinualPolicy(f)
            self.assertTrue(torch.equal(m.choose(*batch[:4]),other.choose(*batch[:4])))
            self.assertFalse(bool((protected&(other.evidence.accept(h)!=y)).any()))
            old=sha(f)
            with self.assertRaises(ValueError):
                other.observe(*batch)
            self.assertEqual(old,sha(f))

    def test_locked_panels_are_distinct(self):
        seen = set()
        for name in ("general","confirmation","progression","orthogonal-trial","controls","implicit/general","continuation/general","correction/general","revision/general","release"):
            d = HOME/"results/coordinate-v1"/name
            p = STATE/"coordinate-v1"/name
            spec = read(d/("design.json"if name=="controls"else "protocol.json"))
            ids = [seed for tag,jobs in spec["jobs"].items() if tag!="original" for _,seed in jobs]
            self.assertTrue(seen.isdisjoint(ids))
            self.assertEqual(len(ids),len(set(ids)))
            seen.update(ids)
            self.assertEqual(sha(p/"answers.json"),read(d/"lock.json")["answers"])


if __name__=="__main__":unittest.main()
