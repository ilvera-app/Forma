from pathlib import Path
import time,torch
from data import generate
from model import train
D=Path(__file__).resolve().parent
if __name__=='__main__':
    for n in (1250,12500):
        start=time.perf_counter()
        model,vocab=train(list(generate(n,4041)))
        torch.save(dict(state=model.state_dict(),vocab=vocab),D/f'net{n}.pt')
        print('training seconds',round(time.perf_counter()-start,2),flush=True)
