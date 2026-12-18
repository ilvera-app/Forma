import unittest,tempfile
from .growth_rank import Relative
from .consequence_space import WIDTH,np
from .growth_repairs import rank,search
from unittest.mock import patch

class TestGrowth(unittest.TestCase):
    def test_pair_update(self):
        x=np.random.default_rng(1).normal(size=(6,WIDTH))
        y=np.array([[1.,0.,1.]]+[[0.,1.,0.]]*5)
        m=Relative()
        m.observe(x,y)
        m.consolidate()
        self.assertEqual(int(m.rank(x).argmax()),0)
        m.protect(x,y)
        for _ in range(3):
            m.observe(x,1-y)
            m.consolidate()
            self.assertEqual(int(m.rank(x).argmax()),0)
    def test_no_outcome(self):
        entries=[dict(edit=["a.py",0,1,"1"],op="op")]
        data=dict(source={},test={},controls=[])
        with patch("discovery.growth_repairs.outcomes",return_value=[None]):
            got=search(data,(entries,None),[0],{})
            self.assertIsNone(got["edit"])
    def test_active_guard(self):
        e=dict(edit=["a.py",0,1,"1"],op="op")
        data=dict(source={},test={},controls=[dict(test={},observed=["value","int","1"])])
        with patch("discovery.growth_repairs.outcomes",side_effect=[[[{}]],[[{},None]]]),patch("discovery.growth_repairs.judge",return_value="pass"):
            self.assertIsNone(search(data,([e],None),[0],{})["edit"])
if __name__=="__main__":unittest.main()
