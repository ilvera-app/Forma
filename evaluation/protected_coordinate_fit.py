"""Replay the identical incoming experience stream with and without function-space protection."""
from discovery.continuous_coordinates import Protected,torch
from discovery.coordinate_stream import Stream
from forma.paths import *
D=HOME/"results/coordinate-v1/protected"
P=STATE/"coordinate-v1/protected"

def model(i=7):
    file=P/f"step-{i}.pt"
    require(sha(file)==read(D/f"step-{i}.json")["sha"],"updated neural weights")
    return Protected.load(file)
def run():
    torch.set_num_threads(3)
    torch.manual_seed(9310)
    previous=D.parent/"stream"
    seal(D/"protocol-3threads.json",dict(files=[sha(__file__),sha(HOME/"discovery/continuous_coordinates.py"),
        sha(HOME/"discovery/coordinate_stream.py"),sha(previous/"log.json")],
        goal="Same teacher inputs and student updates. Correct previous successful decisions using shared second moments. Require each promoted stage to gain and lose no retained wins."))
    m=Protected()
    log=[]
    for i,rec in enumerate(read(previous/"log.json")):
        path=P.parent/"stream"/f"step-{i}.pt"
        require(sha(path)==rec["sha"],"earlier checkpoint")
        earlier=Stream.load(path)
        v=m.update(earlier.bank[-1],earlier.guards[-1])
        require(all(torch.equal(old,new)for old,new in zip(earlier.student.parameters(),m.student.parameters())),"unequal student")
        target=P/f"step-{i}.pt"
        m.save(target)
        m=Protected.load(target)
        log.append(dict(sha=sha(target),**v))
        seal(D/f"step-{i}.json",log[-1])
        print(i,v,flush=True)
    seal(D/"log.json",log)
if __name__=="__main__":run()
