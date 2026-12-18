"""Use the conservative order-search variant on signed examples."""
from .recurrent_candidate import Verified
import json,sys,torch,numpy as np
from pathlib import Path
if __name__=="__main__":
    torch.set_num_threads(1)
    data=json.loads(Path(sys.argv[1]).read_bytes())
    rows=Verified().predict(*(np.asarray(data[k],dtype=float)[None] for k in ["x","z","r","q"]))
    arms,flag=rows[0]
    scores,states=arms["verified"]
    j=int(scores.argmax())
    print(json.dumps(dict(index=j,scores=scores.tolist(),effect=states[j].astype(int).tolist(),
        path_accepted=bool(flag)),indent=2))
