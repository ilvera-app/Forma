"""Learn from observed state transitions and preferences in separate channels.
No program, reference state, family or query result is provided to prediction."""
import torch

class Process:
    def __init__(self,dynamics,judge):
        self.dynamics=dynamics
        self.judge=judge
    @torch.no_grad()
    def infer(self,states,events,next_states,reviewed,approved,initial,actions):
        x=torch.cat([states,events],-1)
        result=[]
        z=initial
        for event in actions.unbind(2):
            q=torch.cat([z,event],-1)
            p=self.dynamics.predict(x,next_states,next_states,q)
            z=torch.where(p>0,1.,-1.)
            result.append(z)
        imagined=torch.stack(result,2)
        utility=self.judge(reviewed,torch.zeros_like(approved),approved,imagined.flatten(1,2))
        return imagined,utility.reshape(initial.size(0),initial.size(1),-1)
