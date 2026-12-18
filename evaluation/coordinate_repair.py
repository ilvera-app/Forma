from evaluation.reconstruct_practice import D,P,torch,NeuralMemory
from discovery.revisable_coordinates import Revisable
from discovery.orthogonal_evidence import store
from forma.paths import *

def replay_rows():
    rows=[]
    for i,rec in enumerate(read(D/"replay.json")["stages"]):
        file=P/f"verified-{i}.pt"
        require(sha(file)==rec["sha"],"training evidence")
        rows.append(torch.load(file,map_location="cpu",weights_only=True))
    return tuple(torch.cat(t) for t in zip(*rows))

def run():
    torch.set_num_threads(2)
    src=P.parent/"continuation/step-15.pt"
    require(sha(src)==read(D.parent/"continuation/log.json")[-1]["sha"],"base")
    seal(D/"plan.json",dict(files=[sha(__file__),sha(HOME/"discovery/revisable_coordinates.py"),sha(D/"replay.json"),sha(src)],
         goal="Fix verified contradictory updates. No losses of previous wins on the full replay. Independent transfer measured separately."))
    net=Revisable()
    net.load_state_dict(NeuralMemory(src).memory.state_dict(),strict=False)
    score=net.repair(*replay_rows())
    file=P/"updated.pt"
    store(net,file)
    print(score)
    seal(D/"scores.json",dict(sha=sha(file),replay=score))
if __name__=="__main__":run()
