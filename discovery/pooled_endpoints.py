"""Use each observation for all compatible neural dynamics. No simulator names or query results."""
from .adaptive_endpoint_process import AdaptiveProcess,ParallelWorlds,Lifted,torch,require
from .continuity import Continuity,direct,fit_bridge,train_phase

def pool(rule,short,long,random):
    train=[tuple(t[:,:-32] for t in row) for row in random]
    validation=[tuple(t[:,-32:] for t in row) for row in random]
    both=list(train)
    for i,extra in enumerate((short,long)):
        require(train[i][1].shape[2:]==extra[1].shape[2:],"duration")
        both[i]=tuple(torch.cat([l,r],1) for l,r in zip(train[i],extra,strict=True))
    with torch.random.fork_rng(devices=[]):
        m=Continuity(len(short[0]),short[0].size(2),short[1].size(3))
        m.direct=direct(rule,train)
        m.bridge=fit_bridge(short,long,steps=400)
        m.phase=train_phase(both,steps=1100)
        m.calibrate(validation)
        return m.eval()

def fit_process(n,random_sensor,matched_sensor):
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
    hard=ids[rates<.125]
    stable=ids[rates>=.125]
    if len(stable):
        append(stable,join(subset(probe,stable),random_sensor(stable,768,2048)))
    experts=None
    if len(hard):
        short,long=matched_sensor(hard)
        require(short[0].shape==(len(hard),512,6)and long[0].shape==(len(hard),768,6),"budget")
        experts=pool(m.shared.update,short,long,subset(join(data,probe),hard))
    return AdaptiveProcess(net(),hard,experts),rates
