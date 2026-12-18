"""Persistent neural transfer. Changes require self-prediction on withheld demonstrations."""
from .verified_memory import VerifiedMemory,torch,require
from .transport_field import Transport,F

class Transfer(VerifiedMemory):
    def __init__(self,seed=8237):
        super().__init__(seed)
        with torch.random.fork_rng(devices=[]):
            self.transport=Transport()
        self.version=None
    def connect(self,path,expected):
        from forma.paths import sha
        require(sha(path)==expected,"transfer weights")
        self.transport.load_state_dict(torch.load(path,weights_only=True,map_location="cpu")["net"])
        self.transport.eval()
        self.version=expected
        return self

    @torch.no_grad()
    def policy(self,x,z,r,q):
        require(self.version is not None,"load the trusted network first")
        require(x.shape[1:]==(32,12) and z.shape[1:]==(32,8) and r.shape[1:]==(32,2)
                and q.shape[1:]==(8,12) and len(x)==len(z)==len(r)==len(q),"input dimensions")
        require(all(bool((v.abs()==1).all())for v in (x,z,r,q)),"signed observations")
        require(not (x[:,:,None]==q[:,None]).all(3).any(),"overlap")
        net=self.net.base
        info,values,p=net.measures(x,z,r,q)
        gate=net.select(info)
        original=(p*gate[:,None]).sum(2)
        old=values[:,:,:,1]
        # Predict eight withheld records with the same two neural encoders.
        prefix=x[:,:24],z[:,:24],x[:,24:]
        left=net.encoder(*prefix)
        right=self.transport(*prefix)
        cost=lambda v:F.softplus(-v*z[:,24:]).mean((1,2))
        trust=(20*(cost(left)-cost(right))).sigmoid()
        new=self.transport(x,z,q)
        mixed=old+(new-old)*trust[:,None,None]
        # Integrate only through the learned effect reader.
        def score(v):return original+(net.rate(z,r,v)-p[:,:,1])*gate[:,1,None]
        rolled=self.effects(x,z,q)
        use=rolled[-1]
        active=torch.where(use[:,None,None],rolled[2],mixed)
        pred={"previous":(original,old),"transport":(score(new),new),
              "blend":(score(mixed),mixed),"live":(score(active),active)}
        return pred,use,trust

    @torch.no_grad()
    def choose(self,x,z,r,q):
        return self.policy(x,z,r,q)[0]["live"][0].argmax(1)
