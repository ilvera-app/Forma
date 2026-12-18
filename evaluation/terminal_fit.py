from .terminal_owner import WORLDS,draw
from discovery.terminal import fit,Terminal,torch
from forma.paths import *
import numpy as np,secrets,io,time
D=HOME/"results/terminal"
P=STATE/"terminal"
MODES=["hidden","plain","product"]
def design():
    path=D/"design.json"
    files=[sha(p)for p in [__file__,HOME/"evaluation/terminal_owner.py",HOME/"evaluation/coupled_owner.py",HOME/"discovery/terminal.py"]]
    if not path.exists():
        seal(path,dict(files=files,systems=[[name,secrets.randbits(52)]for name in WORLDS for _ in range(4)],
            training=[3,4,5,6],examples=1024,steps=2000,test=[1,2,8,12,24],modes=MODES,
            goal="Product vs hidden and plain. Exact 12-step outcomes and paired changes with no intermediate labels or one-step examples."))
    s=read(path)
    require(s["files"]==files,"version")
    return s
def tensors(rows):return tuple(torch.tensor(np.stack(t),dtype=torch.float32)for t in zip(*rows))
def train(s):
    torch.set_num_threads(3)
    data={}
    for length in s["training"]:
        data[length]=tensors([(*x,y)for name,identity in s["systems"]for x,y in [draw(name,identity,identity+length,s["examples"],length)]])
    for mode in MODES:
        start=time.monotonic()
        def checkpoint(j,m):
            f=P/f"{mode}-{j}.pt"
            buf=io.BytesIO()
            torch.save(m.state_dict(),buf)
            atomic(f,buf.getvalue())
            seal(D/f"{mode}-{j}.json",dict(digest=sha(f),protocol=key(s)))
            print(mode,j,round(time.monotonic()-start,1),flush=True)
        fit(data,mode,s["steps"],23962,checkpoint)
if __name__=="__main__":train(design())
