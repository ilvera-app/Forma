from evaluation.tensor_fit import draw,torch,TensorProcess
from discovery.steady_tensor import Steady
from forma.paths import *
D=HOME/"results/continuity-v2/steady"
P=STATE/"continuity-v2/steady"

def train():
    torch.set_num_threads(2)
    torch.manual_seed(201421)
    seal(D/"protocol.json",dict(files=[sha(__file__),sha(HOME/'discovery/steady_tensor.py'),sha(HOME/"evaluation/tensor_fit.py"),sha(HOME/"discovery/rehearsed_tensor.py"),
        sha(HOME/"discovery/tensor_process.py")],seed=201421,stages=12,batches=80,goal="Compare against reset-on-veto for stages 1-8. Continue for 4 more stages."))
    # Advance the generator once to align with the earlier practice sequence exactly.
    initial=TensorProcess()
    guard=[draw(32,d=d,b=8) for d in (7,8,9)]
    m=Steady(guard)
    m.student.load_state_dict(initial.state_dict())
    m.teacher.load_state_dict(initial.state_dict())
    m.save(P/"0.pt")
    log=[]
    for j in range(1,13):
        batches=(draw((16,24,32,40)[i%4],d=7+(j+i)%3)for i in range(80))
        r=m.update(batches)
        path=P/f"{j}.pt"
        m.save(path)
        m=Steady.load(path)
        print(j,r,flush=True)
        log.append(dict(sha=sha(path),**r))
        seal(D/f"{j}.json",log[-1])
    seal(D/"log.json",log)
if __name__=="__main__":train()
