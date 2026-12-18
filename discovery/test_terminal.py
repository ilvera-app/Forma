import unittest
from .terminal_runtime import ProcessModel,torch
from .terminal import Terminal
from .endpoint_net import Endpoints,random_episode

class Tests(unittest.TestCase):
    def setUp(self):
        torch.set_num_threads(2)
        torch.manual_seed(138)
        self.x=torch.randint(2,(24,4))*2.-1
        self.a=torch.randint(2,(24,3,2))*2.-1
    def test_api(self):
        m=ProcessModel(4,2)
        with self.assertRaises(ValueError):m.predict(self.x,self.a)
        with self.assertRaises(ValueError):m.train([(self.x,self.a,self.x[:,None,:])],2)
        with self.assertRaises(ValueError):m.train([(self.x,self.a[:,:1],self.x)],2)
        before=torch.random.get_rng_state()
        m.train([(self.x,self.a,self.x)],4)
        self.assertTrue(torch.equal(before,torch.random.get_rng_state()))
        c=ProcessModel.restore(m.export())
        self.assertTrue(torch.equal(m.predict(self.x,self.a),c.predict(self.x,self.a)))
    def test_no_session_sharing(self):
        for mode in ("plain","hidden","product"):
            m=Terminal(2,4,2,mode)
            a=self.a.repeat(2,1,1,1)
            x=self.x.repeat(2,1,1)
            first=m(x,a)[0]
            x[1]*=-1
            self.assertTrue(torch.equal(first,m(x,a)[0]))
    def test_endpoint_invariance(self):
        m=Endpoints().eval()
        x,y,q,_=random_episode(5)
        idx=torch.randperm(x.size(1))
        first=m(x,y,q)
        torch.testing.assert_close(first,m(x[:,idx],y[:,idx],q))
        torch.testing.assert_close(first[:,:1],m(x,y,q[:,:1]))
        x[1:]*=-1
        torch.testing.assert_close(first[0],m(x,y,q)[0])
if __name__=="__main__":unittest.main()
