import json
import unittest
import numpy as np
from .dimensions import candidates,predict
from .dimension_engine import kernel,execute
from .inquiry_map import investigate,Code
from .dimension_mind import inquire

def example(seed=0):
    rng=np.random.default_rng(seed)
    mixing=rng.normal(size=(3,8))
    def sensor(x):
        z=x@mixing
        return z+.06*z**3
    logs=[]
    for mode in rng.permutation(4):
        x=rng.uniform(-1,1,(120,3))
        y=rng.uniform(-1,1,(120,3))
        if mode==0:
            keep=rng.integers(0,3,len(x))
            y=np.where(np.arange(3)[None,:]==keep[:,None],y,x)
        logs.append((sensor(x),sensor(y)))
    used=np.zeros(4,dtype=int)
    def ask(i,n):
        j=used[i]
        used[i]+=n
        assert used.sum()<=120
        return tuple(v[j:j+n]for v in logs[i])
    x=rng.uniform(-1,1,(250,3))
    return ask,used,x,sensor(x)

class Checks(unittest.TestCase):
    def test_composition(self):
        x=np.random.default_rng(42).uniform(1,4,(120,3))
        y=np.sqrt(x[:,0]+x[:,1]*x[:,2])
        r,c,s=candidates(x[:80],y[:80])
        np.testing.assert_allclose(predict(r[0][2],x[80:],c,s),y[80:],atol=1e-10)

    def test_basis_replay_and_budget(self):
        ask,budget,x,z=example()
        c,info=investigate(ask)
        self.assertEqual(sorted(budget),[12,12,12,84])
        reloaded=Code.load(json.loads(json.dumps(c.export())))
        np.testing.assert_allclose(c(z),reloaded(z))
        self.assertTrue(info["supported"])
        r=abs(np.corrcoef(c(z).T,x.T)[:3,3:])
        self.assertEqual(len(set(r.argmax(0))),3)
        self.assertGreater(r.max(0).min(),.995)

    def test_kernel_export(self):
        from sklearn.kernel_ridge import KernelRidge
        from sklearn.preprocessing import StandardScaler
        from sklearn.model_selection import GridSearchCV
        _,_,x,z=example()
        y=x[:80,0]
        record=json.loads(json.dumps(dict(kernel=kernel(z[:80],y))))
        mapped=StandardScaler().fit(z[:80]).transform(z)
        fit=GridSearchCV(KernelRidge(kernel="rbf"),dict(alpha=[1e-7,.001,.1],gamma=[.002,.02,.2]),cv=3,n_jobs=1)
        fit.fit(mapped[:80],(y-y.mean())/y.std())
        np.testing.assert_allclose(execute(record,z[80:]),y.mean()+y.std()*fit.predict(mapped[80:]),atol=1e-6)

    def test_missing_evidence(self):
        from .inquiry_map import evidence
        x=np.ones((80,4))
        c=Code(np.zeros(4),np.ones(4),np.zeros((4,8)),np.eye(4))
        self.assertEqual(evidence(c,(x,x)),0.)

if __name__=="__main__":
    unittest.main()
