"""Replay the three locked forecast panels through the integer accumulator after reload."""
from forma.paths import *
from discovery.continuing import compile_phases,Memory,Continuing
from evaluation.bridge_data import queries
from evaluation.terminal_fit import tensors
import torch,tempfile

def run():
    torch.set_num_threads(3)
    d=HOME/"results/continuity-v2"
    p=STATE/"continuity-v2"
    result={}
    with tempfile.TemporaryDirectory()as tmp:
        shared=Continuing(tmp)
        initial=torch.load(STATE/"experience/2400.pt",map_location="cpu",weights_only=True)["net"]
        require(all(torch.equal(t,initial[k])for k,t in shared.shared.net.base.update.state_dict().items()),"runtime prior")
    for tag,size in [("active",18),("novel",12)]:
        s=read(d/tag/"design.json")
        file=p/tag/"answers.json"
        require(read(d/tag/"lock.json")==dict(version=key(s),answers=sha(file)),"lock")
        totals=dict(n=0,changed=0)
        for j,row in enumerate(read(file)):
            f=p/tag/f"world-{size*j}.pt"
            require(sha(f)==row["model"],"snapshot")
            m=compile_phases(Memory.load(f))
            for t in s["horizons"]:
                x,a=tuple(2.*v-1 for v in tensors([queries(i,s["n"],t)for k,i in s["systems"][j*size:(j+1)*size]]))
                code=(m.forecast(x,a)>0).long()@(1<<torch.arange(6))
                totals["n"]+=code.numel()
                totals["changed"]+=int((code!=torch.tensor(row["pred"][str(t)])).sum())
        result[tag]=totals
    print(result)
    seal(d/"restart.json",dict(files=[sha(__file__),sha(HOME/"discovery/continuing.py")],scores=result))
if __name__=="__main__":run()
