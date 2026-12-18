"""Input adapter for noncontiguous user arrays. Frozen scorer stays hash-identical."""
import numpy as np
from .inductive_runtime import Mind,torch

class Predictor(Mind):
    def batch(self,x,z,r,q):
        return super().batch(*(np.array(a,copy=True,order="C") for a in (x,z,r,q)))

if __name__=="__main__":
    from pathlib import Path
    import sys,json
    torch.set_num_threads(1)
    data=json.loads(Path(sys.argv[1]).read_bytes())
    print(json.dumps(Predictor().choose(**data),indent=2))
