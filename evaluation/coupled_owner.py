"""Independent event simulators. Hidden labels are never passed into inference."""
import numpy as np
from collections import deque
WORLDS=("warehouse","building","inbox","commute","buffer","circuit","rotation","dispatch","storage")
def transition(name,state,event):
    a,b,c,d,e,f=state.T
    u,v,w,t=event.T
    if name=="warehouse":
        # Pipeline of orders. Each stage can advance, stall or clear.
        dst=[u,np.where(v,a,b),b&~w,np.where(t,c,d),d,e]
    elif name=="building":
        # Occupancy, daylight, cooling request, open window, lights and cooling.
        dst=[np.where(u,v,a),w,t,v,a&~b,c&~d]
    elif name=="inbox":
        dst=[u,a&~v,b|w,np.where(t,c,d),e|d,np.where(v,False,e)]
    elif name=="commute":
        dst=[u&~v,np.where(w,a,b),b,c&~t,c&t,d|e]
    elif name=="buffer":
        def advance(z,act):
            queue=deque(z,maxlen=6)
            if act[0]:queue.appendleft(act[1])
            elif act[2]:queue.rotate(-1)
            else:queue[-1]=act[3]
            return list(queue)
        return np.array([advance(z,ev)for z,ev in zip(state,event)])
    elif name=="circuit":
        dst=[u^a,v^b,w^c,t^d,a^c,b^d]
    elif name=="rotation":
        # Move the active slot or reverse the conveyor direction.
        return np.where(u[:,None],np.roll(state,1,1),np.where(v[:,None],state[:,::-1],np.roll(state,-1,1)))
    elif name=="dispatch":
        # Two lanes. Arrival chooses one lane, a service event can shift both.
        return np.where(u[:,None],np.stack([b,c,w,e,f,t],1),
                np.where(v[:,None],np.stack([a,b,w,d,e,f],1),np.stack([a,b,c,d,e,t],1)))
    elif name=="storage":
        # Conditional write at one address, flags depend on previous contents.
        dest=u.astype(int)*2+v.astype(int)
        dst=[np.where((dest==j)&t,w,state[:,j])for j in range(4)]+[a&b&c&d,a|b|c|d]
    else:raise KeyError(name)
    return np.stack(dst,1)

def make(name,seed):
    rng=np.random.default_rng(seed)
    perm=rng.permutation(6)
    flip=rng.integers(2,size=6).astype(bool)
    order=rng.permutation(4)
    reverse=rng.integers(2,size=4).astype(bool)
    def state(z):return 2.*(z[...,perm]^flip)-1
    def act(a):return 2.*(a[...,order]^reverse)-1
    # User preference selected independently of the state dynamics.
    purpose=rng.choice(6,3,replace=False)
    signs=rng.integers(2,size=3).astype(bool)
    def judge(z):return 2.*((z[...,purpose]^signs).sum(-1)>=2)-1
    def sample(n,d):return rng.integers(2,size=(n,d)).astype(bool)
    support=sample(64,6)
    e=sample(64,4)
    following=transition(name,support,e)
    reviewed=sample(32,6)
    z=sample(16,6)
    a=sample(16*12,4).reshape(16,12,4)
    pair=a.copy()
    pair[np.arange(16),0,rng.integers(4,size=16)]^=True
    a=np.concatenate([a,pair])
    z=np.concatenate([z,z])
    start=z.copy()
    future=[]
    device=[]
    faulty=z.copy()
    defect=rng.integers(6)
    for event in a.transpose(1,0,2):
        z=transition(name,z,event)
        future.append(z)
        faulty=transition(name,faulty,event)
        faulty[:,defect]=~faulty[:,defect]
        device.append(faulty.copy())
    future=np.stack(future,1)
    device=np.stack(device,1)
    return (state(support),act(e),state(following),state(reviewed),judge(reviewed),state(start),act(a)),(
        state(future),judge(future),state(device))
