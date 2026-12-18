from discovery.fast_experience import train,torch
from forma.paths import *
import io
if __name__=="__main__":
    data=io.BytesIO()
    torch.save(train().state_dict(),data)
    f=STATE/"experience/nearby.pt"
    atomic(f,data.getvalue())
    seal(HOME/"results/experience/nearby.json",dict(files=[sha(__file__),sha(HOME/"discovery/fast_experience.py")],sha=sha(f),examples=48000))
