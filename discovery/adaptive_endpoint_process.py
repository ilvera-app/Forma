from .continuity import torch,learn,Continuity,Lifted
from .parallel_worlds import ParallelWorlds
from forma.paths import require
class AdaptiveProcess:
    def __init__(self,ordinary,indices,extra):
        self.ordinary=ordinary
        self.indices=indices
        self.extra=extra
    @torch.no_grad()
    def forecast(self,x,a):
        out=torch.where(self.ordinary(x,a)>0,1.,-1.)
        if self.extra is not None:out[self.indices]=self.extra(x[self.indices],a[self.indices])
        return out
    def state(self):
        return dict(normal=self.ordinary.state_dict(),hard=self.indices,extra=None if self.extra is None else self.extra.state_dict())
    @classmethod
    def restore(cls,data):
        n=len(data["normal"]["memory"])
        ordinary=Lifted(n,6,4)
        ordinary.load_state_dict(data["normal"])
        indices=data["hard"]
        extra=None
        if data["extra"]is not None:
            extra=Continuity(len(indices),6,4)
            extra.load_state_dict(data["extra"])
        return cls(ordinary.eval(),indices,extra)

def adaptive_fit(n,random_sensor,matched_sensor):
    m=ParallelWorlds()
    def append(ids,rows):
        m.update_many({str(int(i)):[tuple(t[j]for t in group)for group in rows]for j,i in enumerate(ids)})
    def net():
        result=Lifted(n,6,4)
        result.load_state_dict({k:torch.cat([m.worlds[str(i)]["state"][k]for i in range(n)])if k!="pair"else v for k,v in result.state_dict().items()})
        return result.eval()
    def subset(rows,ids):return [tuple(t[ids]for t in row)for row in rows]
    def join(left,right):return [tuple(torch.cat([l,r],1)for l,r in zip(a,b))for a,b in zip(left,right)]
    ids=torch.arange(n)
    data=[]
    for lo,hi in [(0,32),(32,128),(128,512)]:
        row=random_sensor(ids,lo,hi)
        append(ids,row)
        data=join(data,row)if data else row
    probe=random_sensor(ids,512,768)
    with torch.no_grad():
        f=net()
        rates=torch.stack([((f(x,a)>0)==(y>0)).all(-1).float().mean(1)for x,a,y in probe]).mean(0)
    # Choose the measurement protocol once using only past observations.
    hard=ids[rates<.6]
    stable=ids[rates>=.6]
    if len(stable):
        append(stable,join(subset(probe,stable),random_sensor(stable,768,2048)))
    experts=None
    if len(hard):
        short,long=matched_sensor(hard)
        require(short[0].shape==(len(hard),512,6)and long[0].shape==(len(hard),768,6),"budget")
        experts=learn(m.shared.update,short,long,subset(join(data,probe),hard))
    return AdaptiveProcess(net(),hard,experts),rates
