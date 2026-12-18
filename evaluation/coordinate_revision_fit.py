from evaluation.reconstruct_practice import torch,NeuralMemory
from evaluation.coordinate_repair import replay_rows
from discovery.coordinate_revision import RevisingEvidence as Revisable
from discovery.orthogonal_evidence import store
from forma.paths import *
D=HOME/"results/coordinate-v1/revision"
P=STATE/"coordinate-v1/revision"

def run():
    torch.set_num_threads(2)
    src=P.parent/"continuation/step-15.pt"
    require(sha(src)==read(D.parent/"continuation/log.json")[-1]["sha"],"base")
    seal(D/"plan.json",dict(files=[sha(__file__),sha(HOME/"discovery/coordinate_revision.py"),sha(D.parent/"correction/replay.json"),sha(src)],
         goal="Fix verified contradictory updates. No losses of previous wins on the full replay. Independent transfer measured separately."))
    net=Revisable()
    net.load_state_dict(NeuralMemory(src).memory.state_dict(),strict=False)
    score=net.revise(*replay_rows())
    file=P/"updated.pt"
    store(net,file)
    print(score)
    seal(D/"scores.json",dict(sha=sha(file),replay=score))
if __name__=="__main__":run()
