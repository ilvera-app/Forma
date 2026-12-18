"""A fresh illustration of representation learning. No benchmark answers included."""
from pathlib import Path
import argparse,json
import numpy as np
from .dimension_engine import learn,execute

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed",type=int,default=0)
    parser.add_argument("--dense",action="store_true",help="remove the sparse-change mode")
    parser.add_argument("--save",type=Path,help="write a new JSON predictor")
    args=parser.parse_args()
    rng=np.random.default_rng(args.seed)
    matrix=rng.normal(size=(3,8))*.5
    offset=rng.normal(0,.35,8)
    def observe(x):
        z=x@matrix
        return z+.09*z**3+offset
    modes=rng.permutation(4)
    paid=np.zeros(4,dtype=int)
    def ask(i,n):
        paid[i]+=n
        assert paid.sum()<=120
        a=rng.uniform(-1,1,(n,3))
        b=rng.uniform(-1,1,(n,3))
        if modes[i]==0 and not args.dense:
            index=rng.integers(0,3,n)
            b=np.where(index[:,None]==np.arange(3)[None],b,a)
        return observe(a),observe(b)
    def response(x):
        return x[:,0]*x[:,1]+np.sin(x[:,2])
    net=json.loads((Path(__file__).resolve().parents[1]/"state/dimensions/selector.json").read_bytes())
    x=rng.uniform(-1,1,(80,3))
    plan,info,variants=learn(net,observe(x),response(x),ask)
    stored=json.dumps(plan,allow_nan=False,separators=(",",":"))
    if args.save:
        with args.save.open("x",encoding="utf-8")as f:f.write(stored)
    q=rng.uniform(-1,1,(256,3))
    readings=observe(q)
    predicted=execute(json.loads(stored),readings)
    actual=response(q)
    print("Pairs per mode",paid.tolist())
    print("Evidence supported",info["supported"],"Selected predictor",info["choice"])
    print("Encoded dimensions",len(variants["mapped"]["code"]["decoder"][0]))
    print("Saved predictor bytes",len(stored))
    print("Normalized test error",round(np.sqrt(np.mean((predicted-actual)**2))/actual.std(),6))
if __name__=="__main__":main()
