import unittest,tempfile
from .process_runtime import Persistent
from .path_value import P,D,torch,read,np
from evaluation.journeys import cases
from forma.paths import save
from .frontier import explore,memory

class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        torch.set_num_threads(1)
    def test_stale(self):
        for limit in [0,1,2,20]:
            t=np.array([[2],[1],[1]])
            b=dict(edges=[[0,0,1]],chunks=[])
            out,after=explore(0,1,1,[],b,lambda s,a:t[s,a],limit,np.zeros((3,1)),[0]*8)
            self.assertEqual(out["path"],None if limit<2 else [[0,0,2],[2,0,1]])
            self.assertEqual(out["mismatch"],int(limit>0))
            self.assertLessEqual(len(out["calls"]),limit)
    def test_replay(self):
        jobs=read(D/"transfer/spec.json")["jobs"]
        with tempfile.TemporaryDirectory()as root:
            for i in [0,24,48,72]:
                world="w"+str(i)
                for j,(cmd,obs,start,goal,table,_)in enumerate(cases(*jobs[i])):
                    obj=Persistent(root,world,cmd)
                    self.assertEqual(obj.version,j)
                    actual=obj.solve(start,goal,obs,lambda s,a:int(table[s,a]))
                    ref=read(P/f"transfer/{i}-{j//5}.json")["records"][j%5]["agent"]
                    self.assertEqual(actual,ref)
                again=Persistent(root,world,cmd)
                np.testing.assert_array_equal(again.forecast(),obj.forecast())
                f=again.home/"episode-00000000.json"
                bad=read(f)
                bad["body"]["goal"]=-1
                save(f,bad)
                with self.assertRaises(ValueError):Persistent(root,world,cmd)
    def test_bad_probe(self):
        with tempfile.TemporaryDirectory()as root:
            obj=Persistent(root,"x",[0,1,2,3])
            with self.assertRaises(ValueError):
                obj.solve(0,1,[[i,0,i]for i in range(2,34)],lambda s,a:-1)
            self.assertEqual(obj.version,0)
            self.assertFalse(obj.file().exists())
if __name__=="__main__":unittest.main()
