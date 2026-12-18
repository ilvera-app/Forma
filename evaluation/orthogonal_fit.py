"""Chronological replay from the same raw actions. The check stream never updates this model."""
from discovery.orthogonal_evidence import Evidence,store,restore,torch
from discovery.coordinate_stream import Stream
from forma.paths import *
D=HOME/"results/coordinate-v1/orthogonal"
P=STATE/"coordinate-v1/orthogonal"

def load(j=7):
    file=P/f"step-{j}.pt"
    require(sha(file)==read(D/"log.json")[j]["sha"],"checkpoint")
    return restore(file)

def train():
    torch.set_num_threads(2)
    src=D.parent/"stream"
    seal(D/"protocol.json",dict(files=[sha(__file__),sha(HOME/"discovery/orthogonal_evidence.py"),
        sha(HOME/"discovery/coordinate_stream.py"),sha(src/"log.json")],goal="For each update require no revoked promotions. Report all wins and losses on every check and new V1 panels."))
    net=Evidence()
    log=[]
    rows=read(src/"log.json")
    latest=P.parent/"stream/step-7.pt"
    require(sha(latest)==rows[-1]["sha"],"source")
    stream=Stream.load(latest)
    require(len(stream.bank)==len(rows),"full replay")
    h,old,new,changed=stream.combine(stream.guards)
    for j,row in enumerate(stream.bank):
        earlier=net.accept(h)
        previous=torch.where(earlier,new,old)
        before=net.votes.clone()
        r=net.update(row)
        f=P/f"step-{j}.pt"
        store(net,f)
        net=restore(f)
        current=net.accept(h)
        hit=torch.where(current,new,old)
        require(not (earlier&~current).any()and torch.linalg.eigvalsh(net.votes-before).min()>-1e-8,"not monotone")
        log.append(dict(sha=sha(f),wins=int((hit&~previous).sum()),losses=int((~hit&previous).sum()),total=int(hit.sum()),
                        checks=len(hit),base=int(old.sum()),**r))
        print(j,r["free"],log[-1]["wins"],log[-1]["losses"],log[-1]["total"],flush=True)
    seal(D/"log.json",log)
if __name__=="__main__":train()
