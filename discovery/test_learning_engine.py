import copy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import torch

from .adaptive_basis import AdaptiveBasis
from .autonomous_learning import Learner
from .basis_runtime import GraphLearner, generated, practice
from .learning_engine import _identity
from .raw_graph import GraphStream
from .relation_kernel import MetricStream
from .self_practice import Practice, lesson


class LearningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)

    def test_exact_extension_and_new_gradient(self):
        x,z,_=practice(52,3)
        for cls in (AdaptiveBasis,GraphStream,MetricStream):
            m=cls()
            m.update(x,z)
            before=m.predict(x[:,:32],z[:,:32],x[:,32:])
            old=next(m.net.parameters())
            moment=m.optimizer.state[old]["exp_avg"].clone()
            m._expand()
            self.assertTrue(torch.equal(before,m.predict(x[:,:32],z[:,:32],x[:,32:])))
            self.assertTrue(torch.equal(moment,m.optimizer.state[old]["exp_avg"]))
            m.update(x,z)
            self.assertGreater(float(m.net.layers[-1].readout[-1].weight.detach().abs().sum()),0.)
            self.assertFalse(torch.equal(moment,m.optimizer.state[old]["exp_avg"]))

    def test_adaptive_nonlinearity_receives_gradients(self):
        m=AdaptiveBasis(initial=2)
        x,z,_=practice(53,5)
        before=[v.warp[-1].weight.detach().clone() for v in m.net.layers]
        m.update(x,z)
        for layer,w in zip(m.net.layers,before):
            self.assertFalse(torch.equal(w,layer.warp[-1].weight))

    def test_no_query_communication_or_context_leakage(self):
        x,z,_=practice(54,4)
        ix=torch.randperm(32)
        for cls in (AdaptiveBasis,GraphStream,MetricStream):
            m=cls()
            m.update(x,z)
            baseline=m.predict(x[:,:32],z[:,:32],x[:,32:])
            part=m.predict(x[0,ix],z[0,ix],x[0,32:33])
            self.assertTrue(torch.allclose(baseline[:1,:1],part,atol=2.e-5))

    def test_graph_anonymous_input_and_outcome_channels(self):
        x,z,_=practice(56,2)
        m=GraphStream()
        m.update(x,z)
        i,j=torch.randperm(12),torch.randperm(8)
        a=m.predict(x[:,:32],z[:,:32],x[:,32:])
        b=m.predict(x[:,:32,i],z[:,:32,j],x[:,32:,i])
        self.assertTrue(torch.allclose(a[:,:,j],b,atol=1.e-5))

    def test_metric_width_and_checkpoint(self):
        x,z,_=practice(71,3)
        m=MetricStream()
        m.update(x[:,:,:11],z[:,:,:5])
        m._expand()
        m.update(x,z)
        with tempfile.TemporaryDirectory() as work:
            f=Path(work)/"stream.pt"
            m.save(f)
            other=MetricStream.load(f)
            for net in (m,other):
                net.update(*practice(72,3)[:2])
            args=x[:,:32],z[:,:32],x[:,32:]
            self.assertTrue(torch.equal(m.predict(*args),other.predict(*args)))

    def test_exact_restart_after_growth_and_review(self):
        for cls in (Learner,GraphLearner):
            with tempfile.TemporaryDirectory() as work:
                f=Path(work)/"state.pt"
                m=cls(f,interval=10)
                m.observe(*practice(57,4),check=False,persist=False)
                m.student._expand()
                x,z,r=practice(58,2)
                m.observe(x,z,r,check=True,persist=False)
                m.teacher=copy.deepcopy(m.student.net).eval()
                m.action_model=copy.deepcopy(m.teacher)
                m.review()
                m.save()
                other=cls(f)
                self.assertEqual(other.log,m.log)
                self.assertEqual(other.seen,m.seen)
                self.assertEqual(other.interval,m.interval)
                args=x[:,:32],z[:,:32],r[:,:32],x[:,32:]
                self.assertTrue(torch.equal(other.choose(*args),m.choose(*args)))
                self.assertTrue(torch.equal(other.predict(args[0],args[1],args[3]),
                                            m.predict(args[0],args[1],args[3])))
                for v in (m,other):
                    v.observe(*practice(59,4),check=False,persist=False)
                for a,b in zip(m.student.net.parameters(),other.student.net.parameters(),strict=True):
                    self.assertTrue(torch.equal(a,b))

    def test_input_set_deduplication_across_restart(self):
        with tempfile.TemporaryDirectory() as work:
            f=Path(work)/"state.pt"
            m=Learner(f)
            x,z,r=practice(60,2)
            m.observe(x,z,r,check=True)
            self.assertEqual(m.student.step,0)
            m=Learner(f)
            with self.assertRaisesRegex(ValueError,"duplicate"):
                m.observe(x.flip(1),-z.flip(1),check=False)
            self.assertEqual(m.student.step,0)
            self.assertFalse(m.student.replay)

    def test_effect_only_training_holds_out_whole_contexts(self):
        x,z,_=practice(64,48)
        m=Learner(interval=1)
        result=m.observe(x,z)
        self.assertGreater(result["checks"],0)
        self.assertEqual(result["checks"]+result["train"],len(x))
        self.assertEqual(m.student.worlds,result["train"])
        self.assertIsNotNone(result["review"])
        self.assertIsNone(m.action_model)
        held={_identity(row) for a,b in m.effect_checks for row in a}
        trained={_identity(row) for a,b in m.student.replay for row in a}
        self.assertFalse(held&trained)
        self.assertEqual(len(held|trained),len(x))

    def test_different_sizes_and_invalid_packets(self):
        x,z,r=practice(65,2)
        m=Learner()
        m.observe(x[:,:24,:10],z[:,:24,:5],r[:,:24],check=False)
        self.assertEqual(m.student.worlds,2)
        with self.assertRaises(ValueError):m.observe(x,z*0)
        with self.assertRaises(ValueError):m.observe(x[:,:5],z[:,:5])
        with self.assertRaises(ValueError):m.observe(x,z,r*0)
        x[:,-1]=x[:,0]
        z[:,-1]=-z[:,0]
        with self.assertRaisesRegex(ValueError,"contradictory"):
            m.observe(x,z,r,check=True)
        with self.assertRaisesRegex(ValueError,"distinct"):
            m.observe(x,z,check=True)
        self.assertEqual(m.student.worlds,2)

    def test_action_veto_is_independent_of_effects(self):
        m=Learner()
        m.hold=[None]
        yes=torch.tensor([True,True,True])
        one=torch.tensor([True,False,False])
        bad=torch.tensor([False,True,True])
        with patch.object(m,"_outcomes",side_effect=[(one,.8),(yes,.3)]), \
             patch.object(m,"_decisions",side_effect=[one,bad]):
            row=m.review()
        self.assertTrue(row["accepted"])
        self.assertFalse(row["actions_accepted"])
        self.assertIsNone(m.action_model)
        with patch.object(m,"_outcomes",side_effect=[(yes,.3),(one,.8)]), \
             patch.object(m,"_decisions",side_effect=[one,yes]):
            row=m.review()
        self.assertFalse(row["accepted"])
        self.assertTrue(row["actions_accepted"])
        self.assertIsNot(m.action_model,m.student.net)

    def test_automatic_practice_across_restarts(self):
        with tempfile.TemporaryDirectory() as work:
            f=Path(work)/"state.pt"
            m=GraphLearner(f)
            self.assertEqual(len(list(m.run(generated(m,2),save_every=2))),2)
            other=GraphLearner(f)
            self.assertEqual(len(other.seen),24)
            self.assertEqual(other.student.step,2)
            list(other.run(generated(other,2)))
            self.assertEqual(len(GraphLearner(f).seen),48)

    def test_practice_privacy_and_resume(self):
        with tempfile.TemporaryDirectory() as work:
            file=Path(work)/"practice.pt"
            m=Practice(file,cold=True)
            x,z,r,noise=lesson(0,m.location)
            m.advance()
            self.assertTrue(all(v.size(1)==40 for v,_ in m.model.student.replay))
            held=[row[0]for row in m.model.hold]
            used=held+[v for batch,_ in m.model.student.replay for v in batch]
            self.assertEqual({_identity(v)for v in used},{_identity(v[:40]) for v in x})
            self.assertEqual(len(used),12)
            m.save()
            other=Practice(file)
            m.advance()
            other.advance()
            self.assertEqual(other.trace,m.trace)
            self.assertTrue(torch.equal(m.location,other.location))
            self.assertEqual(m.model.seen,other.model.seen)
            for a,b in zip(m.model.student.net.parameters(),other.model.student.net.parameters(),strict=True):
                self.assertTrue(torch.equal(a,b))

    def test_fixed_curriculum_control(self):
        with tempfile.TemporaryDirectory() as work:
            m=Practice(Path(work)/"state.pt",adaptive=False,cold=True)
            list(m.run(4))
            self.assertFalse(m.location.any())
            self.assertEqual(m.model.updates,4)
            self.assertFalse(Practice(m.file).adaptive)

    def test_failed_write_preserves_previous_snapshot(self):
        with tempfile.TemporaryDirectory() as work:
            f=Path(work)/"state.pt"
            m=Learner(f)
            m.observe(*practice(67,2),check=False)
            with patch("discovery.autonomous_learning.atomic",side_effect=OSError("interrupted")):
                with self.assertRaises(OSError):
                    m.observe(*practice(68,2),check=False)
            self.assertEqual(Learner(f).student.worlds,2)


if __name__=="__main__":unittest.main()
