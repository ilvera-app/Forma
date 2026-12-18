"""Replay the archived independent practice RNG and verify each weight matrix byte for byte."""
from evaluation.implicit_fit import episode,make,gate,random_targets,torch,record,Evidence
from discovery.coordinate_runtime import NeuralMemory
from forma.paths import *
import io
D=HOME/"results/coordinate-v1/correction"
P=STATE/"coordinate-v1/correction"
def run():
    torch.set_num_threads(3)
    torch.manual_seed(897471)
    m=make()
    for j in range(264):episode(j)
    for _ in range(1800):torch.randint(264*32*8,(256,))
    f=P.parent/"implicit/trust.pt"
    m.trust.load_state_dict(torch.load(f,map_location="cpu",weights_only=True))
    m.eval()
    evidence=Evidence()
    log=[]
    for i in range(16):
        if i==8:
            torch.manual_seed(2743642)
            runtime=NeuralMemory()
        observed=[]
        for j in range(33):
            x,z,q,y=episode(j)
            r=random_targets(torch.cat([z,y],1))
            _,info,_=m.proposals(x,z,r[:,:32],q)
            item=record(info,r[:,32:])
            observed.append(item)
            if i>=8:evidence.update(item)
        combined=tuple(torch.cat(t)for t in zip(*observed))
        if i<8:
            evidence.update(combined)
            archived=gate(i)
        else:
            runtime=NeuralMemory(P.parent/"continuation"/f"step-{i}.pt")
            archived=runtime.memory
        require(all(torch.equal(t,archived.state_dict()[k])for k,t in evidence.state_dict().items()),"replay mismatch")
        h,old,new,changed=combined
        relevant=changed&(h[:,6]>.5)&(old!=new)
        path=P/f"verified-{i}.pt"
        buf=io.BytesIO()
        torch.save((h[relevant],new[relevant]),buf)
        atomic(path,buf.getvalue())
        log.append(dict(step=i,eligible=int(relevant.sum()),sha=sha(path)))
        print(i,log[-1]["eligible"],flush=True)
    seal(D/"replay.json",dict(files=[sha(__file__),sha(f)],stages=log))
if __name__=="__main__":run()
