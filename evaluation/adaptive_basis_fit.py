"""Paired adaptation test on the original sequence of practice observations."""
from evaluation.basis_stream import *
from discovery.adaptive_basis import AdaptiveBasis

def fit():
    torch.set_num_threads(2)
    torch.manual_seed(SEED)
    m=AdaptiveBasis(max_depth=5)
    seal(D/"adaptive/protocol.json",dict(files=[sha(q)for q in (__file__,HOME/"discovery/adaptive_basis.py",
        HOME/"discovery/online_basis.py",D/"grow/log.json")],settings=m.settings,steps=STEPS,seed=SEED,
        goal="Final checkpoint only. Equal chronological exposure and capacity ceiling. Test independently."))
    start=time.monotonic()
    log=[]
    digest=hashlib.sha256()
    for i in range(STEPS+1):
        if i in MARKS:
            path=P/"adaptive"/f"{i}.pt"
            m.save(path)
            m=AdaptiveBasis.load(path)
            require(digest.hexdigest()==read(D/"grow"/f"{i}.json")["data"],"practice drift")
            row=dict(sha=sha(path),depth=len(m.net.layers),worlds=m.worlds,loss=list(m.history),
                     births=list(m.born),step=i,data=digest.hexdigest())
            seal(D/"adaptive"/f"{i}.json",row)
            log.append(row)
            print(i,row["depth"],m.history[-1:],round(time.monotonic()-start,1),flush=True)
        if i==STEPS:break
        x,z=incoming(i)
        for t in (x,z):digest.update(t.numpy().tobytes())
        m.update(x,z)
    seal(D/"adaptive/log.json",log)
if __name__=="__main__":fit()
